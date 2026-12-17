# Segurança e fronteiras do laboratório

- Dados fabricados deterministicamente com seed 52. O objetivo é evidenciar engenharia e não inferir comportamento real do consumidor.
- Montantes em centavos inteiros; sem uso de float nos cálculos de saldo.
- A carteira em memória representa um único dia. O serviço persistente calcula o limite diário de três saques por dia UTC, limite de R$ 500 por saque, saldo suficiente e chave única.
- SQLite possui transações explícitas, foreign keys e constraints. `BEGIN IMMEDIATE` serializa escritores antes de ler o saldo. O modelo é educacional, não um sistema financeiro.
- O CSV tem cabeçalho fixo; datas ISO, categorias e valores são validados. O primeiro valor válido por ID é preservado; divergências não atualizam o cadastro canônico. Registros persistidos são priorizados.
- Quarentena com linha, campos de entrada e código de rejeição. Nunca use dados sensíveis no laboratório. A auditoria SQLite é transacional; CSV/JSON são publicados depois do commit e podem precisar ser regenerados em caso de falha de disco.
- MongoDB é uma projeção opcional por chave, não uma transação distribuída. Não exclui documentos extras e não é um espelho com remoção. Reexecutar após falha parcial.
- Comparação HMAC em tempo constante e segredos por variável de ambiente. SHA-256 do arquivo identifica conteúdo, não é prova de autoria nem substitui a assinatura HMAC.
- X API: somente leitura; token via `X_BEARER_TOKEN`, não imprimir credenciais nem versionar `.env`. O acesso depende do plano e autorização do usuário.
- O endpoint de resumo e o painel não devem ser expostos publicamente sem autorização, TLS, proteção de segredos, rate limiting, paginação, servidor WSGI/ASGI adequado, migrações e monitoramento. Os servidores de desenvolvimento dos frameworks são apenas para demonstração.
- O certificado pertence ao titular; confirme se deseja publicá-lo antes de enviar ao GitHub. Não inclui dados do empregador nem de clientes.
