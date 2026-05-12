"""
API SUAP Mock — Simula endpoints da API real do SUAP com dados Lattes mockados.

Endpoints disponíveis:
  GET /api/suap/docentes/
  GET /api/suap/docentes/{lattes_id}/
  GET /api/suap/docentes/{lattes_id}/producoes/
  GET /api/suap/docentes/{lattes_id}/projetos/
  GET /api/suap/docentes/{lattes_id}/egressos/
  GET /api/suap/egressos/  (lista plana; filtro opcional ?lattes_id=)
"""

from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema, OpenApiParameter
from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.permissions import AllowAny

from .hateoas import abs_reverse, links_docente, links_self


# ---------------------------------------------------------------------------
# Base de dados mockada
# ---------------------------------------------------------------------------

DOCENTES_MOCK = {
    '1234567890123456': {
        'nome': 'Dr. João Silva Santos',
        'email': 'joao.silva@ifrn.edu.br',
        'lattes_id': '1234567890123456',
        'formacao': 'Doutorado em Engenharia de Computação',
        'programa': 'PPGEC',
    },
    '9876543210987654': {
        'nome': 'Dra. Maria Oliveira Costa',
        'email': 'maria.oliveira@ifrn.edu.br',
        'lattes_id': '9876543210987654',
        'formacao': 'Doutorado em Educação',
        'programa': 'PPGECME',
    },
    '1111111111111111': {
        'nome': 'Dr. Carlos Souza Alves',
        'email': 'carlos.souza@ifrn.edu.br',
        'lattes_id': '1111111111111111',
        'formacao': 'Doutorado em Administração',
        'programa': 'PPGPM',
    },
}

PRODUCOES_MOCK = {
    '1234567890123456': [
        {
            'tipo': 'ARTIGO_PERIODICO',
            'titulo': 'Machine Learning aplicado à Gestão Pública: Uma Revisão Sistemática',
            'autores': 'João Silva Santos; Maria Oliveira Costa; Carlos Souza Alves',
            'ano_publicacao': 2024,
            'veiculo_publicacao': 'Journal of Computer Science',
            'issn_isbn': '2358-4351',
            'doi': '10.1234/jcs.2024.001',
            'qualis': 'A2',
            'link': 'https://example.com/artigo1',
        },
        {
            'tipo': 'ARTIGO_PERIODICO',
            'titulo': 'Aplicações de IoT em Instituições Públicas Federais',
            'autores': 'João Silva Santos; Pedro Mendes',
            'ano_publicacao': 2023,
            'veiculo_publicacao': 'Revista Brasileira de Computação',
            'issn_isbn': '1980-2331',
            'doi': '10.5555/rbc.2023.042',
            'qualis': 'B1',
            'link': 'https://example.com/artigo2',
        },
        {
            'tipo': 'LIVRO',
            'titulo': 'Transformação Digital no Setor Público Brasileiro',
            'autores': 'João Silva Santos',
            'ano_publicacao': 2023,
            'veiculo_publicacao': 'Editora Técnica',
            'issn_isbn': '978-8599699621',
            'qualis': '',
            'link': '',
        },
        {
            'tipo': 'CAPITULO_LIVRO',
            'titulo': 'Desafios da Implementação de Sistemas Integrados em Órgãos Públicos',
            'autores': 'João Silva Santos; Ana Silva',
            'ano_publicacao': 2024,
            'veiculo_publicacao': 'Livro: Governança em TI',
            'doi': '',
            'qualis': '',
            'link': '',
        },
    ],
    '9876543210987654': [
        {
            'tipo': 'ARTIGO_PERIODICO',
            'titulo': 'Educação Tecnológica e Inclusão Digital: Perspectivas Futuras',
            'autores': 'Maria Oliveira Costa; João Silva Santos',
            'ano_publicacao': 2024,
            'veiculo_publicacao': 'Revista Brasileira de Educação',
            'issn_isbn': '1413-2478',
            'doi': '10.1590/S1413-24782024000100001',
            'qualis': 'A1',
            'link': 'https://example.com/artigo3',
        },
        {
            'tipo': 'LIVRO',
            'titulo': 'Metodologia do Ensino de Computação em Escolas Públicas',
            'autores': 'Maria Oliveira Costa',
            'ano_publicacao': 2022,
            'veiculo_publicacao': 'Editora Pedagógica',
            'issn_isbn': '978-8544001234',
            'qualis': '',
            'link': '',
        },
    ],
    '1111111111111111': [
        {
            'tipo': 'ARTIGO_PERIODICO',
            'titulo': 'Gestão de Projetos em Instituições Públicas Federais',
            'autores': 'Carlos Souza Alves; João Silva Santos',
            'ano_publicacao': 2023,
            'veiculo_publicacao': 'Revista de Administração Pública',
            'issn_isbn': '0034-7612',
            'doi': '10.1590/000047122023v50e20220001',
            'qualis': 'A2',
            'link': 'https://example.com/artigo4',
        },
    ],
}

PROJETOS_MOCK = {
    '1234567890123456': [
        {
            'titulo': 'Plataforma de Monitoramento de Produção Científica em Instituições Públicas',
            'descricao': 'Desenvolvimento de sistema para acompanhamento de pesquisa acadêmica utilizando APIs públicas',
            'data_inicio': '2023-03-15',
            'data_fim': None,
            'status': 'ATIVO',
            'financiador': 'CNPq',
            'valor_financiado': 150000.00,
        },
        {
            'titulo': 'Análise de Dados Educacionais com Machine Learning',
            'descricao': 'Aplicação de técnicas de ML para análise de dados de desempenho estudantil',
            'data_inicio': '2022-06-01',
            'data_fim': '2024-05-31',
            'status': 'CONCLUIDO',
            'financiador': 'FAPERN',
            'valor_financiado': 85000.00,
        },
    ],
    '9876543210987654': [
        {
            'titulo': 'Inclusão Digital em Comunidades Rurais do RN',
            'descricao': 'Projeto de capacitação tecnológica para escolas de zonas rurais',
            'data_inicio': '2023-08-10',
            'data_fim': None,
            'status': 'ATIVO',
            'financiador': 'Governo do RN',
            'valor_financiado': 120000.00,
        },
    ],
    '1111111111111111': [
        {
            'titulo': 'Sistema de Gestão de Projetos para IFRN',
            'descricao': 'Desenvolvimento de plataforma para rastreamento de projetos em toda instituição',
            'data_inicio': '2024-01-01',
            'data_fim': None,
            'status': 'ATIVO',
            'financiador': 'Interno',
            'valor_financiado': 50000.00,
        },
    ],
}

EGRESSOS_MOCK = {
    '1234567890123456': [
        {
            'nome': 'Ana Paula Ferreira',
            'email': 'ana.ferreira@empresa.com',
            'ano_conclusao': 2022,
            'titulo_dissertacao': 'Análise de Algoritmos de Recomendação para E-commerce Público',
            'atuacao_profissional': 'Analista de TI - Tribunal de Justiça do RN',
            'producoes_pos_egresso': [
                {
                    'tipo': 'ARTIGO_PERIODICO',
                    'titulo': 'Sistemas de Recomendação no Setor Público',
                    'ano_publicacao': 2023,
                    'veiculo_publicacao': 'Revista de Informática Aplicada',
                    'qualis': 'B2',
                }
            ],
        },
    ],
    '9876543210987654': [
        {
            'nome': 'Roberto Lima Neto',
            'email': 'roberto.lima@escola.edu.br',
            'ano_conclusao': 2021,
            'titulo_dissertacao': 'Gamificação no Ensino de Matemática para Ensino Médio',
            'atuacao_profissional': 'Professor - IFRN Campus Mossoró',
            'producoes_pos_egresso': [],
        },
    ],
    '1111111111111111': [],
}


# ---------------------------------------------------------------------------
# ViewSets
# ---------------------------------------------------------------------------

class DocenteViewSet(viewsets.ViewSet):
    """Mock da API SUAP — dados de docentes com produção Lattes."""

    @extend_schema(
        operation_id='suap_docentes_list',
        summary='Lista docentes',
        tags=['SUAP — Docentes'],
        responses={200: OpenApiTypes.OBJECT},
    )
    def list(self, request):
        """GET /api/suap/docentes/ — lista todos os docentes."""
        docentes = []
        for lattes_id, dados in DOCENTES_MOCK.items():
            docente = {**dados}
            docente['total_producoes'] = len(PRODUCOES_MOCK.get(lattes_id, []))
            docente['total_projetos'] = len(PROJETOS_MOCK.get(lattes_id, []))
            docente['_links'] = links_docente(request, lattes_id)
            docentes.append(docente)

        return Response({
            '_links': {
                'self': links_self(request),
                'egressos_planos': abs_reverse(request, 'suap-egressos-list'),
            },
            'count': len(docentes),
            'results': docentes,
        })

    @extend_schema(
        operation_id='suap_docentes_retrieve',
        summary='Detalhe do docente (Lattes completo)',
        description=(
            'O parâmetro **id** na URL é o **ID Lattes** (16 dígitos), '
            'igual ao retornado em `GET /docentes/`. Ex.: `1234567890123456`.'
        ),
        tags=['SUAP — Docentes'],
        responses={
            200: OpenApiTypes.OBJECT,
            404: OpenApiTypes.OBJECT,
        },
    )
    def retrieve(self, request, pk=None):
        """GET /api/suap/docentes/{lattes_id}/ — dados completos de um docente."""
        if pk not in DOCENTES_MOCK:
            return Response(
                {'error': 'Docente não encontrado'},
                status=status.HTTP_404_NOT_FOUND,
            )

        docente = DOCENTES_MOCK[pk].copy()
        docente['producoes'] = [dict(p) for p in PRODUCOES_MOCK.get(pk, [])]
        docente['projetos'] = [dict(p) for p in PROJETOS_MOCK.get(pk, [])]
        docente['egressos'] = [dict(e) for e in EGRESSOS_MOCK.get(pk, [])]
        docente['_links'] = {
            **links_docente(request, pk),
            'docentes': abs_reverse(request, 'suap-docentes-list'),
            'egressos_planos': abs_reverse(request, 'suap-egressos-list'),
        }
        return Response(docente)

    @extend_schema(
        operation_id='suap_docentes_producoes',
        summary='Produções científicas do docente',
        description=(
            '**id** na URL = ID Lattes do orientador (16 dígitos). '
            'Consulte `GET /docentes/` para os valores válidos.'
        ),
        tags=['SUAP — Docentes'],
        parameters=[
            OpenApiParameter(
                name='tipo',
                type=str,
                location=OpenApiParameter.QUERY,
                required=False,
                description='Filtra por tipo de produção (ex.: ARTIGO_PERIODICO)',
            ),
            OpenApiParameter(
                name='ano',
                type=int,
                location=OpenApiParameter.QUERY,
                required=False,
                description='Filtra por ano de publicação',
            ),
        ],
        responses={
            200: OpenApiTypes.OBJECT,
            404: OpenApiTypes.OBJECT,
        },
    )
    @action(detail=True, methods=['get'])
    def producoes(self, request, pk=None):
        """GET /api/suap/docentes/{lattes_id}/producoes/"""
        if pk not in DOCENTES_MOCK:
            return Response(
                {'error': 'Docente não encontrado'},
                status=status.HTTP_404_NOT_FOUND,
            )

        producoes = PRODUCOES_MOCK.get(pk, [])

        tipo = request.query_params.get('tipo')
        if tipo:
            producoes = [p for p in producoes if p['tipo'] == tipo]

        ano = request.query_params.get('ano')
        if ano:
            producoes = [p for p in producoes if p['ano_publicacao'] == int(ano)]

        return Response({
            '_links': {
                'self': links_self(request),
                'docente': abs_reverse(
                    request, 'suap-docentes-detail', kwargs={'pk': pk}
                ),
                'docentes': abs_reverse(request, 'suap-docentes-list'),
            },
            'docente': DOCENTES_MOCK[pk],
            'total': len(producoes),
            'producoes': producoes,
        })

    @extend_schema(
        operation_id='suap_docentes_projetos',
        summary='Projetos de pesquisa do docente',
        description=(
            '**id** na URL = ID Lattes do orientador (16 dígitos). '
            'Consulte `GET /docentes/`.'
        ),
        tags=['SUAP — Docentes'],
        parameters=[
            OpenApiParameter(
                name='status',
                type=str,
                location=OpenApiParameter.QUERY,
                required=False,
                description='Filtra por status (ATIVO, CONCLUIDO, SUSPENSO)',
            ),
        ],
        responses={
            200: OpenApiTypes.OBJECT,
            404: OpenApiTypes.OBJECT,
        },
    )
    @action(detail=True, methods=['get'])
    def projetos(self, request, pk=None):
        """GET /api/suap/docentes/{lattes_id}/projetos/"""
        if pk not in DOCENTES_MOCK:
            return Response(
                {'error': 'Docente não encontrado'},
                status=status.HTTP_404_NOT_FOUND,
            )

        projetos = PROJETOS_MOCK.get(pk, [])

        status_filtro = request.query_params.get('status')
        if status_filtro:
            projetos = [p for p in projetos if p['status'] == status_filtro]

        return Response({
            '_links': {
                'self': links_self(request),
                'docente': abs_reverse(
                    request, 'suap-docentes-detail', kwargs={'pk': pk}
                ),
                'docentes': abs_reverse(request, 'suap-docentes-list'),
            },
            'docente': DOCENTES_MOCK[pk],
            'total': len(projetos),
            'projetos': projetos,
        })

    @extend_schema(
        operation_id='suap_docentes_egressos',
        summary='Egressos orientados pelo docente',
        description=(
            '**id** na URL = ID Lattes do **orientador** (16 dígitos), não um '
            'número interno. Ex.: `1234567890123456`. Para listar todos os '
            'egressos de uma vez, use `GET /api/suap/egressos/`.'
        ),
        tags=['SUAP — Docentes'],
        responses={
            200: OpenApiTypes.OBJECT,
            404: OpenApiTypes.OBJECT,
        },
    )
    @action(detail=True, methods=['get'])
    def egressos(self, request, pk=None):
        """GET /api/suap/docentes/{lattes_id}/egressos/"""
        if pk not in DOCENTES_MOCK:
            return Response(
                {'error': 'Docente não encontrado'},
                status=status.HTTP_404_NOT_FOUND,
            )

        egressos = [dict(e) for e in EGRESSOS_MOCK.get(pk, [])]
        for eg in egressos:
            eg['_links'] = {
                'orientador': abs_reverse(
                    request, 'suap-docentes-detail', kwargs={'pk': pk}
                ),
                'egressos_collection': abs_reverse(
                    request, 'suap-docentes-egressos', kwargs={'pk': pk}
                ),
                'egressos_planos': abs_reverse(request, 'suap-egressos-list'),
            }

        return Response({
            '_links': {
                'self': links_self(request),
                'docente': abs_reverse(
                    request, 'suap-docentes-detail', kwargs={'pk': pk}
                ),
                'docentes': abs_reverse(request, 'suap-docentes-list'),
                'egressos_planos': abs_reverse(request, 'suap-egressos-list'),
            },
            'docente': DOCENTES_MOCK[pk],
            'total': len(egressos),
            'egressos': egressos,
        })


@extend_schema(
    operation_id='suap_egressos_list',
    summary='Lista todos os egressos (visão plana)',
    description=(
        'Retorna egressos de todos os orientadores. Cada item inclui '
        '`orientador_lattes_id` e `orientador_nome`. '
        'Filtro opcional: `?lattes_id=` com o ID Lattes (16 dígitos) do orientador.'
    ),
    tags=['SUAP — Egressos'],
    parameters=[
        OpenApiParameter(
            name='lattes_id',
            type=str,
            location=OpenApiParameter.QUERY,
            required=False,
            description='ID Lattes do orientador (16 dígitos). Se omitido, lista todos.',
        ),
    ],
    responses={200: OpenApiTypes.OBJECT},
)
@api_view(['GET'])
@permission_classes([AllowAny])
def egressos_agregados(request):
    """GET /api/suap/egressos/ — lista plana; ?lattes_id= filtra por orientador."""
    filtro = request.query_params.get('lattes_id')
    if filtro is not None and filtro != '' and filtro not in DOCENTES_MOCK:
        return Response(
            {'error': 'Orientador (lattes_id) não encontrado'},
            status=status.HTTP_404_NOT_FOUND,
        )

    resultados = []
    for lid, docente in DOCENTES_MOCK.items():
        if filtro and lid != filtro:
            continue
        for eg in EGRESSOS_MOCK.get(lid, []):
            item = {
                **eg,
                'orientador_lattes_id': lid,
                'orientador_nome': docente['nome'],
                '_links': {
                    'orientador': abs_reverse(
                        request, 'suap-docentes-detail', kwargs={'pk': lid}
                    ),
                    'docentes': abs_reverse(request, 'suap-docentes-list'),
                    'egressos_planos': abs_reverse(request, 'suap-egressos-list'),
                },
            }
            resultados.append(item)

    return Response({
        '_links': {
            'self': links_self(request),
            'docentes': abs_reverse(request, 'suap-docentes-list'),
        },
        'count': len(resultados),
        'results': resultados,
    })