from django.contrib import admin
from .models import (
    ProgramaPosGraduacao, Docente, ProducaoCientifica,
    Projeto, Egresso, ProducaoEgresso,
)


@admin.register(ProgramaPosGraduacao)
class ProgramaAdmin(admin.ModelAdmin):
    list_display = ['sigla', 'nome', 'coordenador']
    search_fields = ['sigla', 'nome']


class ProducaoInline(admin.TabularInline):
    model = ProducaoCientifica
    extra = 0
    fields = ['tipo', 'titulo', 'ano_publicacao', 'qualis']


class ProjetoInline(admin.TabularInline):
    model = Projeto
    extra = 0
    fields = ['titulo', 'status', 'data_inicio', 'financiador']


@admin.register(Docente)
class DocenteAdmin(admin.ModelAdmin):
    list_display = ['nome', 'programa', 'ativo', 'ultima_sincronizacao']
    list_filter = ['programa', 'ativo']
    search_fields = ['nome', 'email', 'lattes_id']
    inlines = [ProducaoInline, ProjetoInline]


@admin.register(ProducaoCientifica)
class ProducaoAdmin(admin.ModelAdmin):
    list_display = ['titulo', 'tipo', 'ano_publicacao', 'qualis', 'docente']
    list_filter = ['tipo', 'qualis', 'ano_publicacao']
    search_fields = ['titulo', 'autores']


@admin.register(Projeto)
class ProjetoAdmin(admin.ModelAdmin):
    list_display = ['titulo', 'status', 'financiador', 'valor_financiado', 'docente']
    list_filter = ['status', 'financiador']
    search_fields = ['titulo']


class ProducaoEgressoInline(admin.TabularInline):
    model = ProducaoEgresso
    extra = 0


@admin.register(Egresso)
class EgressoAdmin(admin.ModelAdmin):
    list_display = ['nome', 'ano_conclusao', 'atuacao_profissional', 'docente_orientador']
    list_filter = ['ano_conclusao']
    search_fields = ['nome', 'titulo_dissertacao']
    inlines = [ProducaoEgressoInline]