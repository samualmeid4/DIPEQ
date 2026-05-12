from rest_framework import serializers

from .hateoas import abs_reverse
from .models import (
    ProgramaPosGraduacao, Docente, ProducaoCientifica,
    Projeto, Egresso, ProducaoEgresso,
)


class ProgramaSerializer(serializers.ModelSerializer):
    total_docentes = serializers.SerializerMethodField()

    class Meta:
        model = ProgramaPosGraduacao
        fields = ['id', 'sigla', 'nome', 'total_docentes']

    def get_total_docentes(self, obj):
        return obj.docentes.filter(ativo=True).count()

    def to_representation(self, instance):
        data = super().to_representation(instance)
        request = self.context.get('request')
        if request:
            data['_links'] = {
                'self': abs_reverse(
                    request, 'programas-detail', kwargs={'pk': instance.pk}
                ),
                'docentes': abs_reverse(request, 'docentes-list'),
            }
        return data


class ProducaoSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProducaoCientifica
        fields = [
            'id', 'tipo', 'titulo', 'autores', 'ano_publicacao',
            'veiculo_publicacao', 'issn_isbn', 'doi', 'qualis', 'link',
        ]

    def to_representation(self, instance):
        data = super().to_representation(instance)
        request = self.context.get('request')
        if request and instance.docente_id:
            data['_links'] = {
                'docente': abs_reverse(
                    request, 'docentes-detail', kwargs={'pk': instance.docente_id}
                ),
                'producoes': abs_reverse(
                    request, 'docentes-producoes', kwargs={'pk': instance.docente_id}
                ),
            }
        return data


class ProjetoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Projeto
        fields = [
            'id', 'titulo', 'descricao', 'data_inicio', 'data_fim',
            'status', 'financiador', 'valor_financiado',
        ]

    def to_representation(self, instance):
        data = super().to_representation(instance)
        request = self.context.get('request')
        if request and instance.docente_id:
            data['_links'] = {
                'docente': abs_reverse(
                    request, 'docentes-detail', kwargs={'pk': instance.docente_id}
                ),
                'projetos': abs_reverse(
                    request, 'docentes-projetos', kwargs={'pk': instance.docente_id}
                ),
            }
        return data


class ProducaoEgressoSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProducaoEgresso
        fields = ['id', 'tipo', 'titulo', 'ano_publicacao', 'veiculo_publicacao', 'qualis']

    def to_representation(self, instance):
        data = super().to_representation(instance)
        request = self.context.get('request')
        if request and instance.egresso_id:
            egresso = instance.egresso
            doc_id = egresso.docente_orientador_id
            if doc_id:
                data['_links'] = {
                    'orientador': abs_reverse(
                        request, 'docentes-detail', kwargs={'pk': doc_id}
                    ),
                    'egressos': abs_reverse(
                        request, 'docentes-egressos', kwargs={'pk': doc_id}
                    ),
                }
        return data


class EgressoSerializer(serializers.ModelSerializer):
    producoes = ProducaoEgressoSerializer(many=True, read_only=True)

    class Meta:
        model = Egresso
        fields = [
            'id', 'nome', 'email', 'ano_conclusao',
            'titulo_dissertacao', 'atuacao_profissional', 'producoes',
        ]

    def to_representation(self, instance):
        data = super().to_representation(instance)
        request = self.context.get('request')
        doc_id = instance.docente_orientador_id
        if request and doc_id:
            data['_links'] = {
                'orientador': abs_reverse(
                    request, 'docentes-detail', kwargs={'pk': doc_id}
                ),
                'egressos': abs_reverse(
                    request, 'docentes-egressos', kwargs={'pk': doc_id}
                ),
            }
        return data


class DocenteSerializer(serializers.ModelSerializer):
    programa = ProgramaSerializer(read_only=True)
    total_producoes = serializers.SerializerMethodField()
    total_projetos = serializers.SerializerMethodField()

    class Meta:
        model = Docente
        fields = [
            'id', 'lattes_id', 'nome', 'email', 'formacao',
            'programa', 'ativo', 'ultima_sincronizacao',
            'total_producoes', 'total_projetos',
        ]

    def get_total_producoes(self, obj):
        return obj.producoes.count()

    def get_total_projetos(self, obj):
        return obj.projetos.count()

    def to_representation(self, instance):
        data = super().to_representation(instance)
        request = self.context.get('request')
        if request:
            pk = instance.pk
            links = {
                'self': abs_reverse(request, 'docentes-detail', kwargs={'pk': pk}),
                'producoes': abs_reverse(
                    request, 'docentes-producoes', kwargs={'pk': pk}
                ),
                'projetos': abs_reverse(
                    request, 'docentes-projetos', kwargs={'pk': pk}
                ),
                'egressos': abs_reverse(
                    request, 'docentes-egressos', kwargs={'pk': pk}
                ),
            }
            if instance.programa_id:
                links['programa'] = abs_reverse(
                    request, 'programas-detail', kwargs={'pk': instance.programa_id}
                )
            data['_links'] = links
        return data
