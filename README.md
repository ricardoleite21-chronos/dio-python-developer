<div align="center">

# RetailOps — Python Developer Lab

**DataOps · Engenharia de Dados · Backend Python**

Projeto de portfólio alinhado à Formação Python Developer da Digital Innovation One (DIO).

[![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Pandas](https://img.shields.io/badge/Pandas-ETL-150458?style=flat-square&logo=pandas)](https://pandas.pydata.org/)
[![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-SQLite-D71F00?style=flat-square)](https://www.sqlalchemy.org/)
[![MongoDB](https://img.shields.io/badge/MongoDB-PyMongo-47A248?style=flat-square&logo=mongodb&logoColor=white)](https://www.mongodb.com/)
[![Flask](https://img.shields.io/badge/Flask-REST-000000?style=flat-square&logo=flask)](https://flask.palletsprojects.com/)
[![Django](https://img.shields.io/badge/Django-Dashboard-092E20?style=flat-square&logo=django)](https://www.djangoproject.com/)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?style=flat-square&logo=docker&logoColor=white)](compose.yaml)
[![Ruff](https://img.shields.io/badge/Ruff-Lint-D7FF64?style=flat-square&logo=ruff)](pyproject.toml)
[![Quality](https://img.shields.io/badge/Quality-Relatório-0D9488?style=flat-square)](docs/quality.md)
[![Certificado](https://img.shields.io/badge/DIO-52%20horas-5B2C91?style=flat-square)](docs/certificates/certificate-dio.pdf)
[![License](https://img.shields.io/badge/License-MIT-2EA44F?style=flat-square)](LICENSE)

</div>

## Visão geral

O RetailOps é um **laboratório educacional de operações de varejo**, criado para demonstrar a evolução dos fundamentos de Python até um backend integrado à engenharia de dados. Reúne uma carteira simulada, ingestão de eventos de vendas e devoluções, persistência transacional, APIs e painel analítico. Todos os eventos são sintéticos; não há dados financeiros reais, clientes reais ou código de empregadores.

O projeto é uma reconstrução de portfólio preparada em dezembro de 2026, alinhada aos conteúdos da formação concluída em 2022, e não uma cópia dos exercícios oficiais ou uma alegação de que estas implementações foram entregues naquela época.

## Certificação

| Campo | Informação |
|---|---|
| Titular | Ricardo Oliveira Junqueira Leite |
| Instituição | Digital Innovation One (DIO) |
| Formação | Formação Python Developer |
| Conclusão | 26/09/2022 |
| Carga horária certificada | 52 horas |
| Credencial | C2F63C63 |

[Consultar certificado (PDF)](docs/certificates/certificate-dio.pdf)

A extensão técnica de integração com SQLAlchemy, MongoDB e frameworks foi acrescentada ao laboratório como aprofundamento. Não altera as 52 horas do certificado. A [matriz de alinhamento](docs/course-alignment.md) distingue conteúdo histórico reconstruído de complementos.

## Evolução e arquitetura

| Módulo | Competências evidenciadas | Implementação |
|---|---|---|
| 1 | Fundamentos, operadores, condições e laços, carteira procedural | [fundamentals.py](dataops_lab/fundamentals.py) |
| 2 | Listas, dicionários, conjuntos, tuplas e funções | [structures.py](dataops_lab/structures.py) |
| 3 | Classes, abstração, encapsulamento, herança e polimorfismo | [domain.py](dataops_lab/domain.py) |
| 4 | ETL, Pandas, integridade, empacotamento e processamento de imagens | [etl.py](dataops_lab/etl.py), [security.py](dataops_lab/security.py), [imageops](imageops/) |
| 5 | APIs REST, Flask, Django e clientes HTTP | [flask_api.py](dataops_lab/flask_api.py), [retail_dashboard](retail_dashboard/), [external.py](dataops_lab/external.py) |
| Complementar | SQLAlchemy/SQLite transacional, projeção MongoDB, ambiente Colab | [storage.py](dataops_lab/storage.py), [mongo_sync.py](dataops_lab/mongo_sync.py), [notebook](notebooks/retailops_colab.ipynb) |

```mermaid
flowchart LR
    A[CSV sintético] --> B[Pandas ETL]
    B --> C[Quarentena]
    B --> D[(SQLite: eventos + auditoria)]
    D --> E[PyMongo: projeção opcional]
    E --> F[(MongoDB)]
    D --> G[Django ORM / painel]
    D --> H[Flask REST]
    I[Carteira simulada] --> J[Regras de negócio e SQLAlchemy]
    J --> D
    B --> K[Resumo e processamento de imagens]
```

## Resultados da demonstração

![Perfil diário de vendas sintéticas](evidence/demo/daily-performance.png)

| Indicador | Resultado |
|---|---:|
| Registros de entrada | 210 |
| Eventos aprovados | 200 |
| Registros rejeitados (inclui 1 conflito) | 5 |
| Duplicatas idênticas no arquivo | 5 |
| Novas inserções na segunda execução | 0 |
| Eventos preservados na segunda execução | 200 |
| Documentos gravados em MongoDB nativo | 200 |
| Documentos MongoDB preservados após reinício | 200 |
| Upserts/alterações na segunda projeção MongoDB | 0 / 0 |
| Vendas brutas | R$ 41.634,10 |
| Devoluções | R$ 5.192,98 |
| Receita líquida | R$ 36.441,12 |

Evidências geradas por execução local: [resultado JSON](evidence/demo/demo.json), [CSV sintético](evidence/demo/retail_events.csv), [primeira carga](evidence/demo/first_run/etl_run.json), [segunda carga](evidence/demo/second_run/etl_run.json), [quarentena](evidence/demo/first_run/quarantine.csv), [relatório de testes](docs/quality.md).

## Executar localmente

Requisitos: Python 3.12; Git opcional. Abra um terminal na raiz do repositório.

```bash
python -m venv .venv
# Linux / macOS:
source .venv/bin/activate
# Windows PowerShell (em vez do comando acima):
# .venv\Scripts\Activate.ps1

python -m pip install -r requirements-dev.txt
python -m dataops_lab.cli demo
python -m pytest -q
```

A demonstração usa SQLite local (cria `outputs/retailops.sqlite`), gera um CSV sintético e preserva os eventos se executada novamente. Para uma demonstração limpa, forneça um novo caminho com `--db outputs/nova.sqlite`.

### API e dashboard

Em um terminal separado, com a mesma virtualenv:

```bash
# Linux/macOS: defina uma chave local aleatória
export RETAILOPS_API_KEY="$(python -c 'import secrets; print(secrets.token_hex(32))')"
python -m dataops_lab.flask_api
```

Windows PowerShell: `$env:RETAILOPS_API_KEY = python -c "import secrets; print(secrets.token_hex(32))"`.

Em outro terminal com a virtualenv:

```bash
python manage.py runserver 127.0.0.1:8000
```

- Painel Django: http://127.0.0.1:8000
- Resumo JSON Django: http://127.0.0.1:8000/api/summary
- Health Flask: http://127.0.0.1:5000/health
- Para chamar os demais endpoints Flask, envie a chave definida no servidor no cabeçalho `X-API-Key`. Confira o [contrato REST](docs/api.md).

### Docker e MongoDB (opcional)

Copie `.env.example` para `.env` e substitua os valores de exemplo por valores fortes e aleatórios. Use letras e números nas credenciais para evitar a necessidade de escaping da URI.

```bash
docker compose up -d mongo
docker compose run --rm lab
docker compose up -d api dashboard
docker compose logs -f api dashboard
# Finalizar sem apagar os volumes:
docker compose down
```

A execução nativa do MongoDB exige um servidor acessível. Para um servidor local próprio, informe `MONGO_URI` no ambiente e execute a demo. Para o teste de integração, informe `MONGO_TEST_URI` e rode `python -m pytest -m mongo -q`. O teste cria e remove somente um banco temporário exclusivo. O fluxo CI também inclui esse teste.

### Pacote distribuível de imagens

```bash
python -m pip install -e .
python -m build --wheel
dio-imageops evidence/demo/daily-performance.png outputs/thumbnail.png --size 320 --grayscale
```

### Integração externa

`dataops_lab.external` expõe cliente de metadados públicos GitHub e um cliente X API v2 para buscas recentes, com timeout e tratamento de erros HTTP. O acesso ao X depende de credencial e plano compatível; nenhum token é armazenado. Consulte [segurança e limitações](docs/governance.md).

## Qualidade e evidências

- **20 testes aprovados, 98,93% de cobertura de instruções**: testes unitários, integrações SQLite, MongoDB nativo, Flask e Django, concorrência/idempotência e contrato API externo.
- Projeção MongoDB validada em servidor **MongoDB Community 7.0.16 nativo (WiredTiger)**: 200 documentos, igualdade exata com SQLite, nenhuma gravação repetida e persistência após reinício. Consulte a [evidência nativa](evidence/native-mongo.json).
- Lint Ruff, formatação, build de wheel, configuração de CI via GitHub Actions.
- Docker Compose com MongoDB e dois serviços web expostos apenas em loopback do host.
- [Avaliação de qualidade e limites da execução](docs/quality.md).

## Estrutura

```text
.
├── dataops_lab/             # regras, persistência, ETL, API, clientes
├── imageops/                # biblioteca e CLI de imagem
├── retail_dashboard/        # aplicação Django e template
├── notebooks/               # roteiro Colab/Jupyter
├── docs/                    # certificado, matriz, API e governança
├── evidence/                # demonstração e testes
├── tests/                   # testes automatizados
├── .github/workflows/ci.yml  # pipeline de qualidade
├── compose.yaml
├── Dockerfile
├── manage.py
├── pyproject.toml
└── requirements*.txt
```

## Sobre

Portfólio de Ricardo Oliveira Junqueira Leite. Laboratório de aprendizagem e demonstração de competências, com código desenvolvido com assistência de IA para revisão e execução pelo titular antes da publicação.

Licença [MIT](LICENSE) para o código do laboratório; certificado e marcas de terceiros não estão cobertos por ela. Referências e contexto em [docs/course-alignment.md](docs/course-alignment.md).
