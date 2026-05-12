from django.db import models
from django.contrib.auth.models import User
from django.core.validators import URLValidator
from datetime import datetime

class Programa(models.Model):
    """Representação de um Programa de Pós-Graduação (PPG)"""
    NIVEL_CHOICES = [
        ('MESTRADO', 'Mestrado'),
        ('DOUTORADO', 'Doutorado'),
        ('MESTRADO_DOUTORADO', 'Mestrado e Doutorado'),
    ]
    
    nome = models.CharField(max_length=255, unique=True)
    sigla = models.CharField(max_length=20, unique=True)
    descricao = models.TextField(blank=True)
    nivel = models.CharField(max_length=20, choices=NIVEL_CHOICES)
    coordenador = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='programas_coordenados')
    data_criacao = models.DateTimeField(auto_now_add=True)
    ativo = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['nome']
        verbose_name_plural = 'Programas'
    
    def __str__(self):
        return f"{self.sigla} - {self.nome}"


class Docente(models.Model):
    """Representação de um Docente vinculado a um Programa"""
    programa = models.ForeignKey(Programa, on_delete=models.CASCADE, related_name='docentes')
    nome = models.CharField(max_length=255)
    email = models.EmailField(unique=True)
    lattes_id = models.CharField(max_length=50, unique=True)  # ID do currículo Lattes
    formacao = models.CharField(max_length=255, blank=True)  # Ex: Doutorado em Engenharia
    ativo = models.BooleanField(default=True)
    data_vinculacao = models.DateField(auto_now_add=True)
    ultima_atualizacao_lattes = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['nome']
        unique_together = ('programa', 'lattes_id')
    
    def __str__(self):
        return f"{self.nome} ({self.programa.sigla})"


class ProducaoCientifica(models.Model):
    """Artigos científicos, capítulos de livros, livros publicados"""
    TIPO_CHOICES = [
        ('ARTIGO_PERIODICO', 'Artigo em Periódico'),
        ('LIVRO', 'Livro'),
        ('CAPITULO_LIVRO', 'Capítulo de Livro'),
        ('TRABALHO_CONFERENCIA', 'Trabalho em Conferência'),
    ]
    
    docente = models.ForeignKey(Docente, on_delete=models.CASCADE, related_name='producoes_cientificas')
    tipo = models.CharField(max_length=30, choices=TIPO_CHOICES)
    titulo = models.TextField()
    autores = models.TextField()  # Armazenar como string separada por virgula
    ano_publicacao = models.IntegerField()
    veicul_publicacao = models.CharField(max_length=255)  # Revista, editora, etc
    issn_isbn = models.CharField(max_length=50, blank=True)
    doi = models.CharField(max_length=100, blank=True)
    qualis = models.CharField(max_length=20, blank=True)  # A1, A2, B1, etc (quando aplicável)
    link = models.URLField(blank=True)
    data_registro = models.DateTimeField(auto_now_add=True)
    data_atualizacao = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-ano_publicacao', '-data_registro']
        indexes = [
            models.Index(fields=['docente', 'ano_publicacao']),
            models.Index(fields=['tipo', 'ano_publicacao']),
        ]
    
    def __str__(self):
        return f"{self.titulo[:80]}... ({self.ano_publicacao})"


class Projeto(models.Model):
    """Projetos de pesquisa e extensão"""
    STATUS_CHOICES = [
        ('ATIVO', 'Ativo'),
        ('CONCLUIDO', 'Concluído'),
        ('SUSPENSO', 'Suspenso'),
    ]
    
    docente = models.ForeignKey(Docente, on_delete=models.CASCADE, related_name='projetos')
    programa = models.ForeignKey(Programa, on_delete=models.CASCADE, related_name='projetos')
    titulo = models.CharField(max_length=255)
    descricao = models.TextField()
    data_inicio = models.DateField()
    data_fim = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='ATIVO')
    financiador = models.CharField(max_length=255, blank=True)  # CNPq, FAPESP, etc
    valor_financiado = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    
    class Meta:
        ordering = ['-data_inicio']
        indexes = [
            models.Index(fields=['docente', 'status']),
            models.Index(fields=['programa', 'status']),
        ]
    
    def __str__(self):
        return f"{self.titulo} ({self.status})"


class SincronizacaoLog(models.Model):
    """Log das sincronizações com a API SUAP/Lattes"""
    programa = models.ForeignKey(Programa, on_delete=models.CASCADE, related_name='sincronizacoes')
    data_sincronizacao = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=[
        ('SUCESSO', 'Sucesso'),
        ('ERRO', 'Erro'),
        ('PARCIAL', 'Parcial'),
    ])
    docentes_processados = models.IntegerField(default=0)
    producoes_atualizadas = models.IntegerField(default=0)
    projetos_atualizados = models.IntegerField(default=0)
    mensagem_erro = models.TextField(blank=True)
    tempo_execucao_segundos = models.FloatField(default=0)
    
    class Meta:
        ordering = ['-data_sincronizacao']
        verbose_name_plural = 'Sincronizações'
    
    def __str__(self):
        return f"{self.programa.sigla} - {self.data_sincronizacao} - {self.status}"


class IndicadorProducao(models.Model):
    """Cache de indicadores agregados para performance"""
    programa = models.OneToOneField(Programa, on_delete=models.CASCADE, related_name='indicadores')
    total_docentes = models.IntegerField(default=0)
    total_docentes_ativos = models.IntegerField(default=0)
    total_artigos = models.IntegerField(default=0)
    total_livros = models.IntegerField(default=0)
    total_capitulos = models.IntegerField(default=0)
    total_projetos_ativos = models.IntegerField(default=0)
    total_valor_financiado = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    artigos_ultimos_12_meses = models.IntegerField(default=0)
    data_atualizacao = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name_plural = 'Indicadores de Produção'
    
    def __str__(self):
        return f"Indicadores - {self.programa.sigla}"