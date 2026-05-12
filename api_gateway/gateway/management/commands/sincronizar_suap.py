"""
Management command: sincronizar_suap

Busca dados da api_suap (mock do Lattes) e persiste no banco PostgreSQL local.
Pode ser agendado via cron ou chamado manualmente:

    python manage.py sincronizar_suap
    python manage.py sincronizar_suap --loop  # roda em loop a cada 1h
"""

import time
import requests
from django.conf import settings
from django.core.management.base import BaseCommand
from django.utils import timezone
from gateway.models import (
    ProgramaPosGraduacao, Docente, ProducaoCientifica,
    Projeto, Egresso, ProducaoEgresso,
)


class Command(BaseCommand):
    help = 'Sincroniza dados da api_suap com o banco de dados local'

    def add_arguments(self, parser):
        parser.add_argument(
            '--loop',
            action='store_true',
            help='Executa em loop contínuo (a cada 3600 segundos)',
        )
        parser.add_argument(
            '--intervalo',
            type=int,
            default=3600,
            help='Intervalo em segundos entre sincronizações (padrão: 3600)',
        )

    def handle(self, *args, **options):
        if options['loop']:
            self.stdout.write('Modo loop ativado. Pressione Ctrl+C para parar.')
            while True:
                self._sincronizar()
                self.stdout.write(
                    f"Próxima sincronização em {options['intervalo']}s..."
                )
                time.sleep(options['intervalo'])
        else:
            self._sincronizar()

    def _sincronizar(self):
        base = settings.SUAP_BASE_URL
        self.stdout.write(
            self.style.NOTICE(
                f'[{timezone.now():%d/%m/%Y %H:%M}] Iniciando sincronização '
                f'(origem: {base})...'
            )
        )

        try:
            response = requests.get(f'{base}/docentes/', timeout=10)
            response.raise_for_status()
        except requests.RequestException as e:
            self.stderr.write(self.style.ERROR(f'Erro ao acessar api_suap: {e}'))
            return

        docentes_data = response.json().get('results', [])
        self.stdout.write(f'  {len(docentes_data)} docentes encontrados.')

        for d in docentes_data:
            lattes_id = d['lattes_id']

            # Garante que o programa existe
            programa, _ = ProgramaPosGraduacao.objects.get_or_create(
                sigla=d.get('programa', 'SEM_PROGRAMA'),
                defaults={'nome': d.get('programa', 'Sem Programa')},
            )

            # Cria ou atualiza o docente
            docente, criado = Docente.objects.update_or_create(
                lattes_id=lattes_id,
                defaults={
                    'nome': d['nome'],
                    'email': d['email'],
                    'formacao': d.get('formacao', ''),
                    'programa': programa,
                    'ultima_sincronizacao': timezone.now(),
                },
            )
            acao = 'criado' if criado else 'atualizado'
            self.stdout.write(f'    Docente {docente.nome} — {acao}.')

            # Busca detalhes completos (produções, projetos, egressos)
            try:
                det = requests.get(
                    f'{base}/docentes/{lattes_id}/', timeout=10
                )
                det.raise_for_status()
                dados = det.json()
            except requests.RequestException as e:
                self.stderr.write(
                    self.style.WARNING(f'    Erro ao buscar detalhes de {lattes_id}: {e}')
                )
                continue

            # Sincroniza produções (recria tudo para evitar duplicatas)
            docente.producoes.all().delete()
            for p in dados.get('producoes', []):
                ProducaoCientifica.objects.create(
                    docente=docente,
                    tipo=p.get('tipo', 'OUTRO'),
                    titulo=p['titulo'],
                    autores=p.get('autores', ''),
                    ano_publicacao=p['ano_publicacao'],
                    veiculo_publicacao=p.get('veiculo_publicacao', ''),
                    issn_isbn=p.get('issn_isbn', ''),
                    doi=p.get('doi', ''),
                    qualis=p.get('qualis', ''),
                    link=p.get('link', ''),
                )

            # Sincroniza projetos
            docente.projetos.all().delete()
            for proj in dados.get('projetos', []):
                Projeto.objects.create(
                    docente=docente,
                    titulo=proj['titulo'],
                    descricao=proj.get('descricao', ''),
                    data_inicio=proj['data_inicio'],
                    data_fim=proj.get('data_fim'),
                    status=proj.get('status', 'ATIVO'),
                    financiador=proj.get('financiador', ''),
                    valor_financiado=proj.get('valor_financiado'),
                )

            # Sincroniza egressos
            docente.egressos.all().delete()
            for eg in dados.get('egressos', []):
                egresso = Egresso.objects.create(
                    docente_orientador=docente,
                    nome=eg['nome'],
                    email=eg.get('email', ''),
                    ano_conclusao=eg['ano_conclusao'],
                    titulo_dissertacao=eg.get('titulo_dissertacao', ''),
                    atuacao_profissional=eg.get('atuacao_profissional', ''),
                )
                for prod in eg.get('producoes_pos_egresso', []):
                    ProducaoEgresso.objects.create(
                        egresso=egresso,
                        tipo=prod.get('tipo', 'OUTRO'),
                        titulo=prod['titulo'],
                        ano_publicacao=prod['ano_publicacao'],
                        veiculo_publicacao=prod.get('veiculo_publicacao', ''),
                        qualis=prod.get('qualis', ''),
                    )

        self.stdout.write(self.style.SUCCESS('Sincronização concluída!'))