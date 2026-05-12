import json
import base64
from io import BytesIO

import matplotlib
matplotlib.use('Agg')  # backend sem interface gráfica
import matplotlib.pyplot as plt
import pandas as pd

from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden, HttpResponse
from django.db.models import Count, Sum, Q

from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated

from .models import (
    ProgramaPosGraduacao, Docente, ProducaoCientifica, Projeto, Egresso
)
from .serializers import (
    ProgramaSerializer, DocenteSerializer,
    ProducaoSerializer, ProjetoSerializer, EgressoSerializer,
)
from .hateoas import abs_reverse


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _is_dipeq(user):
    return user.groups.filter(name='dipeq').exists()


def _grafico_base64(fig):
    buf = BytesIO()
    fig.savefig(buf, format='png', bbox_inches='tight')
    buf.seek(0)
    img_b64 = base64.b64encode(buf.read()).decode('utf-8')
    plt.close(fig)
    return img_b64


# ---------------------------------------------------------------------------
# Dashboard HTML (renderizado no servidor com Pandas + Matplotlib)
# ---------------------------------------------------------------------------

@login_required
def dashboard(request):
    """
    Página principal do dashboard.
    - DIPEQ: visão global de todos os programas.
    - Coordenador: visão do seu programa.
    """
    if _is_dipeq(request.user):
        return _dashboard_dipeq(request)
    else:
        return _dashboard_coordenador(request)


def _dashboard_dipeq(request):
    """Dashboard global para a DIPEQ."""
    programas = ProgramaPosGraduacao.objects.annotate(
        total_docentes=Count('docentes', filter=Q(docentes__ativo=True)),
        total_producoes=Count('docentes__producoes'),
        total_projetos=Count('docentes__projetos'),
    )

    # Indicadores totais
    total_docentes = Docente.objects.filter(ativo=True).count()
    total_producoes = ProducaoCientifica.objects.count()
    total_projetos = Projeto.objects.count()
    projetos_ativos = Projeto.objects.filter(status='ATIVO').count()
    valor_total = Projeto.objects.aggregate(
        total=Sum('valor_financiado')
    )['total'] or 0

    # --- Gráfico 1: Produções por tipo ---
    df_tipos = pd.DataFrame(
        list(
            ProducaoCientifica.objects
            .values('tipo')
            .annotate(total=Count('id'))
        )
    )
    grafico_tipos = ''
    if not df_tipos.empty:
        fig, ax = plt.subplots(figsize=(6, 3))
        ax.bar(df_tipos['tipo'], df_tipos['total'], color='steelblue')
        ax.set_title('Produções por Tipo')
        ax.set_xlabel('Tipo')
        ax.set_ylabel('Quantidade')
        plt.xticks(rotation=20, ha='right')
        grafico_tipos = _grafico_base64(fig)

    # --- Gráfico 2: Produções por Qualis ---
    df_qualis = pd.DataFrame(
        list(
            ProducaoCientifica.objects
            .exclude(qualis='')
            .values('qualis')
            .annotate(total=Count('id'))
            .order_by('qualis')
        )
    )
    grafico_qualis = ''
    if not df_qualis.empty:
        fig2, ax2 = plt.subplots(figsize=(5, 3))
        ax2.pie(
            df_qualis['total'],
            labels=df_qualis['qualis'],
            autopct='%1.0f%%',
            startangle=90,
        )
        ax2.set_title('Distribuição Qualis')
        grafico_qualis = _grafico_base64(fig2)

    # --- Gráfico 3: Produções por ano ---
    df_ano = pd.DataFrame(
        list(
            ProducaoCientifica.objects
            .values('ano_publicacao')
            .annotate(total=Count('id'))
            .order_by('ano_publicacao')
        )
    )
    grafico_ano = ''
    if not df_ano.empty:
        fig3, ax3 = plt.subplots(figsize=(6, 3))
        ax3.plot(
            df_ano['ano_publicacao'].astype(str),
            df_ano['total'],
            marker='o',
            color='darkorange',
        )
        ax3.set_title('Produções por Ano')
        ax3.set_xlabel('Ano')
        ax3.set_ylabel('Quantidade')
        grafico_ano = _grafico_base64(fig3)

    context = {
        'perfil': 'dipeq',
        'programas': programas,
        'total_docentes': total_docentes,
        'total_producoes': total_producoes,
        'total_projetos': total_projetos,
        'projetos_ativos': projetos_ativos,
        'valor_total': valor_total,
        'grafico_tipos': grafico_tipos,
        'grafico_qualis': grafico_qualis,
        'grafico_ano': grafico_ano,
    }
    return render(request, 'dashboard.html', context)


def _dashboard_coordenador(request):
    """Dashboard restrito ao programa do coordenador logado."""
    try:
        programa = request.user.programa_coordenado
    except ProgramaPosGraduacao.DoesNotExist:
        return HttpResponseForbidden(
            'Você não está vinculado a nenhum programa como coordenador.'
        )

    docentes = Docente.objects.filter(programa=programa, ativo=True).annotate(
        total_producoes=Count('producoes'),
        total_projetos=Count('projetos'),
    )

    total_producoes = ProducaoCientifica.objects.filter(
        docente__programa=programa
    ).count()
    total_projetos = Projeto.objects.filter(docente__programa=programa).count()
    projetos_ativos = Projeto.objects.filter(
        docente__programa=programa, status='ATIVO'
    ).count()

    # Gráfico: produções por docente
    df_doc = pd.DataFrame(
        [{'nome': d.nome.split()[-1], 'producoes': d.total_producoes}
         for d in docentes]
    )
    grafico_docentes = ''
    if not df_doc.empty:
        fig, ax = plt.subplots(figsize=(6, 3))
        ax.barh(df_doc['nome'], df_doc['producoes'], color='teal')
        ax.set_title(f'Produções por Docente — {programa.sigla}')
        ax.set_xlabel('Quantidade')
        grafico_docentes = _grafico_base64(fig)

    context = {
        'perfil': 'coordenador',
        'programa': programa,
        'docentes': docentes,
        'total_producoes': total_producoes,
        'total_projetos': total_projetos,
        'projetos_ativos': projetos_ativos,
        'grafico_docentes': grafico_docentes,
    }
    return render(request, 'dashboard.html', context)


# ---------------------------------------------------------------------------
# API REST (consumida pelo frontend ou para integração)
# ---------------------------------------------------------------------------

class ProgramaViewSet(viewsets.ReadOnlyModelViewSet):
    """Endpoint de programas — apenas DIPEQ."""
    serializer_class = ProgramaSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        if _is_dipeq(self.request.user):
            return ProgramaPosGraduacao.objects.all()
        # Coordenador só vê o próprio programa
        try:
            return ProgramaPosGraduacao.objects.filter(
                pk=self.request.user.programa_coordenado.pk
            )
        except ProgramaPosGraduacao.DoesNotExist:
            return ProgramaPosGraduacao.objects.none()

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        serializer = self.get_serializer(queryset, many=True)
        links = {
            'self': request.build_absolute_uri(request.path),
            'docentes': abs_reverse(request, 'docentes-list'),
        }
        if _is_dipeq(request.user):
            links['dashboard_indicadores_totais'] = abs_reverse(
                request, 'dashboard-indicadores-totais'
            )
        return Response({
            '_links': links,
            'count': queryset.count(),
            'results': serializer.data,
        })


class DocenteViewSet(viewsets.ReadOnlyModelViewSet):
    """Endpoint de docentes — filtrado por programa do coordenador."""
    serializer_class = DocenteSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        qs = Docente.objects.filter(ativo=True).select_related('programa')
        if _is_dipeq(self.request.user):
            return qs
        try:
            return qs.filter(programa=self.request.user.programa_coordenado)
        except ProgramaPosGraduacao.DoesNotExist:
            return Docente.objects.none()

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        serializer = self.get_serializer(queryset, many=True)
        return Response({
            '_links': {
                'self': request.build_absolute_uri(request.path),
                'programas': abs_reverse(request, 'programas-list'),
            },
            'count': queryset.count(),
            'results': serializer.data,
        })

    @action(detail=True, methods=['get'])
    def producoes(self, request, pk=None):
        docente = self.get_object()
        qs = docente.producoes.all()
        tipo = request.query_params.get('tipo')
        if tipo:
            qs = qs.filter(tipo=tipo)
        ano = request.query_params.get('ano')
        if ano:
            qs = qs.filter(ano_publicacao=int(ano))
        data = ProducaoSerializer(
            qs, many=True, context={'request': request}
        ).data
        return Response({
            '_links': {
                'self': request.build_absolute_uri(request.path),
                'docente': abs_reverse(
                    request, 'docentes-detail', kwargs={'pk': docente.pk}
                ),
            },
            'count': len(data),
            'results': data,
        })

    @action(detail=True, methods=['get'])
    def projetos(self, request, pk=None):
        docente = self.get_object()
        qs = docente.projetos.all()
        status_filtro = request.query_params.get('status')
        if status_filtro:
            qs = qs.filter(status=status_filtro)
        data = ProjetoSerializer(
            qs, many=True, context={'request': request}
        ).data
        return Response({
            '_links': {
                'self': request.build_absolute_uri(request.path),
                'docente': abs_reverse(
                    request, 'docentes-detail', kwargs={'pk': docente.pk}
                ),
            },
            'count': len(data),
            'results': data,
        })

    @action(detail=True, methods=['get'])
    def egressos(self, request, pk=None):
        docente = self.get_object()
        data = EgressoSerializer(
            docente.egressos.all(),
            many=True,
            context={'request': request},
        ).data
        return Response({
            '_links': {
                'self': request.build_absolute_uri(request.path),
                'docente': abs_reverse(
                    request, 'docentes-detail', kwargs={'pk': docente.pk}
                ),
            },
            'count': len(data),
            'results': data,
        })


class DashboardGlobalViewSet(viewsets.ViewSet):
    """Indicadores globais — apenas DIPEQ."""
    permission_classes = [IsAuthenticated]

    @action(detail=False, methods=['get'])
    def indicadores_totais(self, request):
        if not _is_dipeq(request.user):
            return Response(
                {'error': 'Apenas DIPEQ pode acessar este endpoint'},
                status=status.HTTP_403_FORBIDDEN,
            )

        total_docentes = Docente.objects.filter(ativo=True).count()
        total_producoes = ProducaoCientifica.objects.count()
        total_projetos = Projeto.objects.count()
        valor_total = Projeto.objects.aggregate(
            total=Sum('valor_financiado')
        )['total'] or 0

        producoes_por_tipo = list(
            ProducaoCientifica.objects
            .values('tipo')
            .annotate(total=Count('id'))
        )
        producoes_por_qualis = list(
            ProducaoCientifica.objects
            .exclude(qualis='')
            .values('qualis')
            .annotate(total=Count('id'))
            .order_by('qualis')
        )
        producoes_por_ano = list(
            ProducaoCientifica.objects
            .values('ano_publicacao')
            .annotate(total=Count('id'))
            .order_by('ano_publicacao')
        )
        por_programa = list(
            ProgramaPosGraduacao.objects
            .annotate(
                docentes=Count('docentes', filter=Q(docentes__ativo=True)),
                producoes=Count('docentes__producoes'),
                projetos=Count('docentes__projetos'),
            )
            .values('sigla', 'nome', 'docentes', 'producoes', 'projetos')
        )

        return Response({
            '_links': {
                'self': request.build_absolute_uri(request.path),
                'docentes': abs_reverse(request, 'docentes-list'),
                'programas': abs_reverse(request, 'programas-list'),
            },
            'total_docentes': total_docentes,
            'total_producoes': total_producoes,
            'total_projetos': total_projetos,
            'valor_total_financiado': float(valor_total),
            'producoes_por_tipo': producoes_por_tipo,
            'producoes_por_qualis': producoes_por_qualis,
            'producoes_por_ano': producoes_por_ano,
            'por_programa': por_programa,
        })