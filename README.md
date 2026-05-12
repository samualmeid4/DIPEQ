# Guia de Estrutura — Sistema DIPEQ

## Estrutura Final dos Dois Projetos

```
Estagio DIPEQ/
│
├── requirements.txt              ← instale com: pip install -r requirements.txt
│
├── api_suap/                     ← Projeto 1: Mock da API SUAP/Lattes
│   ├── api_suap/
│   │   ├── __init__.py
│   │   ├── settings.py           
│   │   ├── urls.py               
│   │   ├── asgi.py               
│   │   └── wsgi.py               
│   ├── suap/
│   │   ├── migrations/
│   │   ├── __init__.py
│   │   ├── admin.py              
│   │   ├── apps.py               
│   │   ├── models.py             
│   │   ├── views.py              
│   │   ├── urls.py               
│   │   └── tests.py              
│   └── manage.py
│
└── api_gateway/                  ← Projeto 2: Gateway + Dashboard
    ├── api_gateway/
    │   ├── __init__.py
    │   ├── settings.py           
    │   ├── urls.py               
    │   ├── asgi.py               
    │   └── wsgi.py               
    ├── gateway/
    │   ├── migrations/           
    │   ├── management/           
    │   │   ├── __init__.py       
    │   │   └── commands/         
    │   │       ├── __init__.py   
    │   │       └── sincronizar_suap.py 
    │   ├── template/
    │   │   └── dashboard.html    
    │   ├── __init__.py
    │   ├── admin.py              
    │   ├── apps.py               
    │   ├── models.py             
    │   ├── serializers.py        
    │   ├── views.py              
    │   ├── urls.py               
    │   └── tests.py              
    ├── manage.py
    └── requirements.txt
```

---

## Passo a Passo para Rodar

### 1. Instalar dependências (em ambos os projetos)

```bash
pip install django djangorestframework psycopg2-binary requests pandas matplotlib
    ou
pip install -r requirements.txt
```

### 2. Configurar o PostgreSQL (apenas api_gateway)

No `pgAdmin` ou `psql`, crie o banco:

```sql
CREATE DATABASE dipeq_db;
```

Ajuste `settings.py` do `api_gateway` com seu usuário/senha do PostgreSQL:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'dipeq_db',
        'USER': 'postgres',       # seu usuário
        'PASSWORD': 'postgres',   # sua senha
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

### 3. Aplicar migrações do api_gateway

```bash
cd api_gateway
python manage.py makemigrations
python manage.py migrate
```

### 4. Criar usuários e grupos

```bash
python manage.py createsuperuser
```

No painel admin (`http://localhost:8000/admin`):
- Crie o grupo `dipeq`
- Crie usuários e atribua ao grupo `dipeq` (para DIPEQ) ou vincule como coordenador de um programa

### 5. Rodar a api_suap (porta 8001)

```bash
cd api_suap
python manage.py runserver 8001
```

Teste: `http://localhost:8001/api/suap/docentes/`

### 6. Sincronizar dados com o banco

**IMPORTANTE:** Este comando deve ser executado dentro da pasta `api_gateway`, pois é ele quem possui o banco de dados e a lógica de sincronização.

```bash
cd api_gateway
python manage.py sincronizar_suap
```

Para rodar em loop contínuo (mantém banco sempre atualizado):

```bash
python manage.py sincronizar_suap --loop --intervalo 3600
```

### 7. Rodar o api_gateway (porta 8000)

```bash
cd api_gateway
python manage.py runserver 8000
```

Acesse: `http://localhost:8000/` → faz login → exibe o dashboard

---

## Fluxo do Sistema

```
[Lattes/SUAP real]
        ↓  (simulado por)
[api_suap :8001]  ←── mock com dados JSON fixos
        ↓
[sincronizar_suap]  ←── management command (roda em loop)
        ↓
[PostgreSQL: dipeq_db]  ←── banco local com todos os dados
        ↓
[api_gateway :8000]  ←── lê do banco, gera dashboard com Pandas/Matplotlib
        ↓
[Navegador]  ←── dashboard HTML com gráficos embutidos em base64
```

---

## Perfis de Acesso

| Perfil       | Como configurar                              | O que vê                          |
|--------------|----------------------------------------------|-----------------------------------|
| DIPEQ        | Usuário no grupo `dipeq`                     | Dashboard global + todos programas |
| Coordenador  | Usuário vinculado como `coordenador` do PPG  | Apenas docentes do seu programa   |

---

## Endpoints da api_suap (mock)

| Método | URL                                          | Descrição                    |
|--------|----------------------------------------------|------------------------------|
| GET    | `/api/suap/docentes/`                        | Lista todos os docentes      |
| GET    | `/api/suap/docentes/{lattes_id}/`            | Detalhes de um docente       |
| GET    | `/api/suap/docentes/{lattes_id}/producoes/`  | Produções científicas        |
| GET    | `/api/suap/docentes/{lattes_id}/projetos/`   | Projetos de pesquisa         |
| GET    | `/api/suap/docentes/{lattes_id}/egressos/`   | Egressos orientados          |
| GET    | `/api/suap/egressos/`                        | Lista plana de egressos (`?lattes_id=` opcional) |

**IDs disponíveis no mock:**
- `1234567890123456` — Dr. João Silva Santos (PPGEC)
- `9876543210987654` — Dra. Maria Oliveira Costa (PPGECME)
- `1111111111111111` — Dr. Carlos Souza Alves (PPGPM)

---

## Endpoints da api_gateway (REST)

| Método | URL                                     | Acesso        |
|--------|-----------------------------------------|---------------|
| GET    | `/`                                     | Dashboard HTML |
| GET    | `/api/programas/`                       | Autenticado   |
| GET    | `/api/docentes/`                        | Autenticado   |
| GET    | `/api/docentes/{id}/producoes/`         | Autenticado   |
| GET    | `/api/docentes/{id}/projetos/`          | Autenticado   |
| GET    | `/api/docentes/{id}/egressos/`          | Autenticado   |
| GET    | `/api/dashboard/indicadores_totais/`    | Apenas DIPEQ  |
