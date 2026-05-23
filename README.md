## Financial Control API

API REST em Flask para controle financeiro pessoal, organizada em camadas DDD e preparada para rodar somente via Docker.

## Stack

- Python 3.12
- Flask
- SQLAlchemy
- Alembic
- PostgreSQL 16
- Flask-JWT-Extended
- bcrypt
- pytest + pytest-mock
- Flasgger
- Docker + docker-compose

## Estrutura

O projeto esta organizado em modulos separados para auth, categories e transactions dentro de `src/`, com camadas `domain`, `application`, `infrastructure` e `routes`.

## Subir a aplicacao

1. Copie `.env.example` para `.env` se quiser customizar variaveis.
2. Suba os containers:

```bash
docker compose up --build
```

3. A API fica disponivel em `http://localhost:5000`.
4. A documentacao Swagger fica em `http://localhost:5000/apidocs`.

## Rodar migracoes

```bash
docker compose run --rm api alembic -c migrations/alembic.ini upgrade head
```

## Rodar testes

Testes unitarios:

```bash
docker compose run --rm -e FLASK_ENV=testing api pytest tests/unit -q
```

Testes de integracao:

```bash
docker compose up -d db
docker compose run --rm -e FLASK_ENV=testing api pytest tests/integration -q
```

Suite completa:

```bash
docker compose up -d db
docker compose run --rm -e FLASK_ENV=testing api pytest -q
```

## Endpoints

- `POST /auth/register`
- `POST /auth/login`
- `POST /auth/refresh`
- `GET /categories/`
- `POST /categories/`
- `PUT /categories/<id>`
- `DELETE /categories/<id>`
- `GET /transactions/`
- `POST /transactions/`
- `GET /transactions/<id>`
- `PUT /transactions/<id>`
- `DELETE /transactions/<id>`

## Payload de transactions

- `POST /transactions/` agora exige `date` no formato ISO `YYYY-MM-DD`.
- `PUT /transactions/<id>` aceita `date` para alterar a data da transacao; quando omitido, a data atual e mantida.

Exemplo de criacao:

```json
{
	"description": "Rent",
	"amount": "850.00",
	"date": "2026-05-22",
	"category_id": 3,
	"type": "D"
}
```

Exemplo de atualizacao:

```json
{
	"description": "Updated rent",
	"amount": "900.00",
	"date": "2026-05-23",
	"type": "D"
}
```

## Observacoes

- O `user_id` sempre vem do JWT.
- O compose cria um banco `financial_db` para a API e um `financial_db_test` para testes.
- Os testes de integracao recriam as tabelas a cada execucao.
