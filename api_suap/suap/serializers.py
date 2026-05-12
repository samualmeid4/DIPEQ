from rest_framework import serializers
from django.contrib.auth.models import User
from .models import (
    Programa, Docente, ProducaoCientifica, 
    Projeto, IndicadorProducao, SincronizacaoLog
)


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name']


class ProducaoCientificaSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProducaoCientifica
        fields = [
            'id', 'tipo', 'titulo', 'autores', 'ano_publicacao',
            'veicul_publicacao', 'issn_isbn', 'doi', 'qualis', 'link'
        ]


class ProjetoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Projeto
        fields = [
            'id', 'titulo', 'descricao', 'data_inicio', 'data_fim',
            'status', 'financiador', 'valor_financiado'
        ]


class DocenteSerializer(serializers.ModelSerializer):
    producoes_cientificas = ProducaoCientificaSerializer(many=True, read_only=True)
    projetos = ProjetoSerializer(many=True, read_only=True)
    total_producoes = serializers.SerializerMethodField()
    total_projetos = serializers.SerializerMethodField()
    
    class Meta:
        model = Docente
        fields = [
            'id', 'nome', 'email', 'lattes_id', 'formacao', 'ativo',
            'data_vinculacao', 'ultima_atualizacao_lattes',
            'producoes_cientificas', 'projetos',
            'total_producoes', 'total_projetos'
        ]
    
    def get_total_producoes(self, obj):
        return obj.producoes_cientificas.count()
    
    def get_total_projetos(self, obj):
        return obj.projetos.count()


class DocenteResumoSerializer(serializers.ModelSerializer):
    """Serializer simplificado para listas"""
    total_producoes = serializers.SerializerMethodField()
    total_projetos = serializers.SerializerMethodField()
    
    class Meta:
        model = Docente
        fields = [
            'id', 'nome', 'email', 'ativo',
            'total_producoes', 'total_projetos'
        ]
    
    def get_total_producoes(self, obj):
        return obj.producoes_cientificas.count()
    
    def get_total_projetos(self, obj):
        return obj.projetos.count()


class IndicadorProducaoSerializer(serializers.ModelSerializer):
    class Meta:
        model = IndicadorProducao
        fields = [
            'total_docentes', 'total_docentes_ativos',
            'total_artigos', 'total_livros', 'total_capitulos',
            'total_projetos_ativos', 'total_valor_financiado',
            'artigos_ultimos_12_meses', 'data_atualizacao'
        ]


class ProgramaSerializer(serializers.ModelSerializer):
    docentes = DocenteResumoSerializer(many=True, read_only=True)
    coordenador = UserSerializer(read_only=True)
    indicadores = IndicadorProducaoSerializer(read_only=True)
    total_docentes = serializers.SerializerMethodField()
    
    class Meta:
        model = Programa
        fields = [
            'id', 'nome', 'sigla', 'descricao', 'nivel',
            'coordenador', 'ativo', 'data_criacao',
            'docentes', 'indicadores', 'total_docentes'
        ]
    
    def get_total_docentes(self, obj):
        return obj.docentes.filter(ativo=True).count()


class ProgramaResumoSerializer(serializers.ModelSerializer):
    """Serializer para listagem simples de programas"""
    total_docentes = serializers.SerializerMethodField()
    
    class Meta:
        model = Programa
        fields = ['id', 'nome', 'sigla', 'nivel', 'ativo', 'total_docentes']
    
    def get_total_docentes(self, obj):
        return obj.docentes.filter(ativo=True).count()


class SincronizacaoLogSerializer(serializers.ModelSerializer):
    programa_nome = serializers.CharField(source='programa.nome', read_only=True)
    
    class Meta:
        model = SincronizacaoLog
        fields = [
            'id', 'programa', 'programa_nome', 'data_sincronizacao',
            'status', 'docentes_processados', 'producoes_atualizadas',
            'projetos_atualizados', 'mensagem_erro', 'tempo_execucao_segundos'
        ]