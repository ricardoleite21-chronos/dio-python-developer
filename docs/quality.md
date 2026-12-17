# Avaliação de qualidade — execução de 17/12/2026

O escopo é um laboratório educacional, não uma aplicação pronta para produção. Os resultados a seguir foram obtidos durante a preparação desta versão, usando Python 3.12.16 e as versões registradas em [environment.json](../evidence/environment.json).

| Controle | Resultado | Evidência |
|---|---|---|
| Pytest | 20 aprovados; nenhum ignorado | [Log](../evidence/test-report.txt) |
| Cobertura de instruções | 98,93% (554 de 560); gate ≥80% | [Log de cobertura](../evidence/test-report.txt) |
| Ruff e formatação | Aprovados | [Log](../evidence/lint-report.txt) |
| Carteira procedural, coleções, POO | Aprovados | [Testes](../tests/test_core.py) |
| SQLite / SQLAlchemy | Aprovado; escrita transacional e 6 requisições concorrentes com uma chave | [Testes](../tests/test_core.py) |
| ETL/Pandas e idempotência | 210 lidos, 200 aceitos, 5 rejeitados, 5 duplicados; reexecução sem inserções | [Evidência](../evidence/demo/demo.json) |
| Flask REST | Aprovado com cliente de teste: autenticação, validação, idempotência e códigos de retorno | [Testes](../tests/test_web_and_image.py) |
| Django ORM, HTML e JSON | Aprovado com cliente de teste; totais iguais ao ETL | [Check](../evidence/django-check.txt) e [testes](../tests/test_web_and_image.py) |
| Processamento de imagens | Aprovado; imagem e miniatura em escala de cinza | [Imagens](../evidence/demo/) |
| Build e instalação wheel | Aprovado, verificado fora do diretório fonte | [Build](../evidence/build-report.txt) |
| MongoDB (emulação de API) | Aprovado; 200 projeções, segunda execução sem alterações | [Testes](../tests/test_etl.py) |
| MongoDB nativo | **Aprovado**; Community 7.0.16 / WiredTiger, 200 documentos consistentes com SQLite, zero alterações na reexecução e persistência integral após reinício | [Evidência nativa](../evidence/native-mongo.json) |
| GitHub/X HTTP | Contratos simulados aprovados; GitHub real retornou erro HTTP neste ambiente; X sem credencial | [Testes](../tests/test_web_and_image.py) |
| Docker Compose | Arquivos preparados; execução de contêineres não efetuada (runtime indisponível) | [Compose](../compose.yaml) |
| GitHub Actions | Configuração pronta, sem execução remota nesta entrega | [Workflow](../.github/workflows/ci.yml) |
| Notebook Colab | Roteiro incluído; não executado na plataforma Colab | [Notebook](../notebooks/retailops_colab.ipynb) |

A cobertura é dos módulos Python indicados no log, não uma medida de ausência de falhas nem de segurança. Inclui testes de integração em processo, emulação explicitamente identificada e teste real contra MongoDB Community Server. Não equivale à validação de Docker ou serviços externos. Não foi feita auditoria completa de vulnerabilidades das dependências.

## Reproduzir

```bash
python -m pip install -r requirements-dev.txt
ruff check .
ruff format --check .
python -m pytest --cov=dataops_lab --cov=imageops --cov=retail_dashboard --cov-report=term-missing --cov-fail-under=80
python manage.py check
python -m build --wheel
```

Para MongoDB nativo, configure `MONGO_TEST_URI` em ambiente isolado e execute `python -m pytest -m mongo -q`.

## Validação MongoDB nativa — revisão de evidências

Na segunda tentativa, foi utilizado um diretório local de dados isolado e gravável no workspace, com o socket Unix desabilitado pela opção de configuração documentada `--nounixsocket` e conexão TCP apenas em loopback. O processo MongoDB Community 7.0.16 iniciou e respondeu ao comando `ping`. A execução final manteve a coleta diagnóstica padrão.

Resultados de validação:
- 200 documentos inseridos, correspondência integral de campos com as 200 linhas SQLite.
- Segunda projeção: 0 novos upserts e 0 modificações.
- Agregação MongoDB: 177 vendas (R$ 41.634,10) e 23 devoluções (R$ 5.192,98).
- Após encerramento limpo e reinício do servidor, os mesmos 200 documentos foram relidos e comparados integralmente com SQLite.
- 20 testes aprovados, incluindo o teste de integração nativa previamente ignorado.

O servidor utilizado foi temporário e limitado a 127.0.0.1, sem autenticação, para dados exclusivamente sintéticos. O servidor foi encerrado após a coleta. Isso não equivale a uma configuração de produção. A execução nativa via Docker e serviços externos permanece fora do escopo da validação local.

Referência: [opções do mongod — MongoDB 7.0](https://www.mongodb.com/docs/v7.0/reference/program/mongod/).
