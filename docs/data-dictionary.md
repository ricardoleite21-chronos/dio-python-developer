# Dicionário de dados

| Campo CSV | Tipo canônico | Regra |
|---|---|---|
| event_id | texto até 64 caracteres | chave única ASCII alfanumérica, hífen ou underscore |
| day | data ISO em texto | YYYY-MM-DD válida |
| store | texto | centro, norte, sul |
| kind | texto | sale, refund |
| channel | texto | loja, online |
| amount_cents | inteiro | 1 até 1.000.000.000 |

Tabelas SQLite: `etl_events` (eventos válidos), `etl_runs` (auditoria de cada carga, SHA-256 e indicadores), `accounts` (saldo da carteira simulada), `ledger_entries` (lançamentos e idempotência). A carteira e os eventos do varejo são duas demonstrações independentes, sem vínculo entre seus valores.

Reconciliação: entrada = aceitos + rejeitados + duplicados. Aceitos = inseridos + não alterados. Conflitos são subconjunto dos rejeitados. Receita líquida = soma das vendas menos soma das devoluções. Valores agregados são somas em centavos.
