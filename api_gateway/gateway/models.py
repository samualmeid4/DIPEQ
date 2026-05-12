from django.db import models
from django.contrib.auth.models import User


class ProgramaPosGraduacao(models.Model):
    """Representa um Programa de Pós-Graduação (PPG)."""
    sigla = models.CharField(max_length=20, unique=True)
    nome = models.CharField(max_length=200)
    coordenador = models.OneToOneField(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='programa_coordenado',
    )
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Programa de Pós-Graduação'
        verbose_name_plural = 'Programas de Pós-Graduação'
        ordering = ['sigla']

    def __str__(self):
        return f'{self.sigla} — {self.nome}'


class Docente(models.Model):
    """Docente vinculado a um único PPG."""
    lattes_id = models.CharField(max_length=16, unique=True)
    nome = models.CharField(max_length=200)
    email = models.EmailField()
    formacao = models.CharField(max_length=300, blank=True)
    programa = models.ForeignKey(
        ProgramaPosGraduacao,
        on_delete=models.SET_NULL,
        null=True,
        related_name='docentes',
    )
    ativo = models.BooleanField(default=True)
    ultima_sincronizacao = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = 'Docente'
        verbose_name_plural = 'Docentes'
        ordering = ['nome']

    def __str__(self):
        return self.nome


class ProducaoCientifica(models.Model):
    """Produção científica de um docente."""

    TIPOS = [
        ('ARTIGO_PERIODICO', 'Artigo em Periódico'),
        ('LIVRO', 'Livro'),
        ('CAPITULO_LIVRO', 'Capítulo de Livro'),
        ('TRABALHO_EVENTO', 'Trabalho em Evento'),
        ('OUTRO', 'Outro'),
    ]

    QUALIS_CHOICES = [
        ('A1', 'A1'), ('A2', 'A2'), ('A3', 'A3'), ('A4', 'A4'),
        ('B1', 'B1'), ('B2', 'B2'), ('B3', 'B3'), ('B4', 'B4'),
        ('C', 'C'), ('', 'Sem Qualis'),
    ]

    docente = models.ForeignKey(
        Docente,
        on_delete=models.CASCADE,
        related_name='producoes',
    )
    tipo = models.CharField(max_length=30, choices=TIPOS)
    titulo = models.CharField(max_length=500)
    autores = models.TextField()
    ano_publicacao = models.IntegerField()
    veiculo_publicacao = models.CharField(max_length=300, blank=True)
    issn_isbn = models.CharField(max_length=20, blank=True)
    doi = models.CharField(max_length=200, blank=True)
    qualis = models.CharField(max_length=2, choices=QUALIS_CHOICES, blank=True)
    link = models.URLField(blank=True)

    class Meta:
        verbose_name = 'Produção Científica'
        verbose_name_plural = 'Produções Científicas'
        ordering = ['-ano_publicacao']

    def __str__(self):
        return f'{self.titulo} ({self.ano_publicacao})'


class Projeto(models.Model):
    """Projeto de pesquisa de um docente."""

    STATUS_CHOICES = [
        ('ATIVO', 'Ativo'),
        ('CONCLUIDO', 'Concluído'),
        ('SUSPENSO', 'Suspenso'),
    ]

    docente = models.ForeignKey(
        Docente,
        on_delete=models.CASCADE,
        related_name='projetos',
    )
    titulo = models.CharField(max_length=500)
    descricao = models.TextField(blank=True)
    data_inicio = models.DateField()
    data_fim = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='ATIVO')
    financiador = models.CharField(max_length=200, blank=True)
    valor_financiado = models.DecimalField(
        max_digits=12, decimal_places=2, null=True, blank=True
    )

    class Meta:
        verbose_name = 'Projeto'
        verbose_name_plural = 'Projetos'
        ordering = ['-data_inicio']

    def __str__(self):
        return self.titulo


class Egresso(models.Model):
    """Egresso de um PPG orientado por um docente."""
    docente_orientador = models.ForeignKey(
        Docente,
        on_delete=models.SET_NULL,
        null=True,
        related_name='egressos',
    )
    nome = models.CharField(max_length=200)
    email = models.EmailField(blank=True)
    ano_conclusao = models.IntegerField()
    titulo_dissertacao = models.CharField(max_length=500, blank=True)
    atuacao_profissional = models.CharField(max_length=300, blank=True)

    class Meta:
        verbose_name = 'Egresso'
        verbose_name_plural = 'Egressos'
        ordering = ['-ano_conclusao']

    def __str__(self):
        return f'{self.nome} ({self.ano_conclusao})'


class ProducaoEgresso(models.Model):
    """Produção científica de um egresso após conclusão do curso."""
    egresso = models.ForeignKey(
        Egresso,
        on_delete=models.CASCADE,
        related_name='producoes',
    )
    tipo = models.CharField(max_length=30)
    titulo = models.CharField(max_length=500)
    ano_publicacao = models.IntegerField()
    veiculo_publicacao = models.CharField(max_length=300, blank=True)
    qualis = models.CharField(max_length=2, blank=True)

    class Meta:
        verbose_name = 'Produção do Egresso'
        verbose_name_plural = 'Produções dos Egressos'

    def __str__(self):
        return f'{self.titulo} — {self.egresso.nome}'