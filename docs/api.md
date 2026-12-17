# API local (Flask)

URL base: `http://127.0.0.1:5000`. Todos os endpoints, exceto health, requerem `X-API-Key`. Envie valores monetários inteiros em centavos. Não envie dados pessoais reais.

| Método | Caminho | Corpo |
|---|---|---|
| GET | /health | — |
| POST | /api/v1/accounts | `{"id":"a001","label":"Loja Centro"}` |
| GET | /api/v1/accounts/a001 | — |
| POST | /api/v1/accounts/a001/entries | `{"operation":"deposit","amount_cents":20000}` |
| GET | /api/v1/accounts/a001/entries | — |
| GET | /api/v1/summary | — |

O POST de lançamento exige adicionalmente o cabeçalho `Idempotency-Key`. Uma repetição com mesma chave e mesmos parâmetros retorna o lançamento anterior (HTTP 200); um novo lançamento retorna 201. Reuso da chave com parâmetros diferentes retorna 409. A criação idempotente de conta retorna 200; nomes divergentes em ID existente retornam 409. Valores inválidos retornam 400, chave ausente/incorreta 401, conta inexistente 404.

```bash
curl -H "X-API-Key: $RETAILOPS_API_KEY" -H "Content-Type: application/json" \
  -d '{"id":"a001","label":"Loja Centro"}' http://127.0.0.1:5000/api/v1/accounts

curl -H "X-API-Key: $RETAILOPS_API_KEY" -H "Idempotency-Key: d1" \
  -H "Content-Type: application/json" -d '{"operation":"deposit","amount_cents":20000}' \
  http://127.0.0.1:5000/api/v1/accounts/a001/entries
```

Django: GET `/` (HTML) e GET `/api/summary` (JSON agregado). O dashboard é local e agregado, sem autenticação própria.
