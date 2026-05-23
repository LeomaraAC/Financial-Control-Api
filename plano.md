# Plano de Projeto — Financial Control API

## Visão geral

API REST em Python com Flask para controle financeiro pessoal.
Banco de dados PostgreSQL, arquitetura DDD, autenticação JWT, testes unitários e infraestrutura Docker.

---

## Stack

- **Linguagem:** Python 3.12
- **Framework:** Flask
- **ORM:** SQLAlchemy
- **Migrations:** Alembic
- **Banco de dados:** PostgreSQL 16
- **Autenticação:** Flask-JWT-Extended (JWT + refresh token)
- **Hash de senha:** bcrypt
- **Testes:** pytest + pytest-mock
- **Documentação:** Flasgger (Swagger UI)
- **Infra:** Docker + docker-compose

---

## Banco de dados

### Tabela `users`
| Campo    | Tipo         | Constraints                  |
|----------|--------------|------------------------------|
| id       | int          | PK, auto increment, NOT NULL |
| name     | varchar      | NOT NULL                     |
| email    | varchar      | NOT NULL, UNIQUE             |
| password | varchar      | NOT NULL                     |

### Tabela `categories`
| Campo       | Tipo    | Constraints                  |
|-------------|---------|------------------------------|
| id          | int     | PK, auto increment, NOT NULL |
| description | varchar | NOT NULL                     |
| user_id     | int     | FK → users.id, NOT NULL      |

### Tabela `transactions`
| Campo        | Tipo           | Constraints                       |
|--------------|----------------|-----------------------------------|
| id           | int            | PK, auto increment, NOT NULL      |
| description  | varchar        | NOT NULL                          |
| amount       | decimal        | NOT NULL                          |
| date         | date           | NOT NULL                          |
| category_id  | int            | FK → categories.id, NOT NULL      |
| type         | enum('R', 'D') | NOT NULL (R = Receita, D = Despesa)|
| user_id      | int            | FK → users.id, NOT NULL           |

---

## Estrutura de pastas (DDD)

```
financial_api/
├── src/
│   ├── auth/
│   │   ├── domain/
│   │   │   ├── user.py                  # Entidade User (dataclass pura, sem ORM)
│   │   │   └── user_repository.py       # Interface abstrata do repositório
│   │   ├── application/
│   │   │   ├── register_user.py         # Use case: cadastro de usuário
│   │   │   └── login_user.py            # Use case: login e geração de JWT
│   │   ├── infrastructure/
│   │   │   └── user_repository_impl.py  # Repositório concreto com SQLAlchemy
│   │   └── routes.py                    # Blueprints Flask para /auth
│   │
│   ├── categories/
│   │   ├── domain/
│   │   │   ├── category.py
│   │   │   └── category_repository.py
│   │   ├── application/
│   │   │   ├── create_category.py
│   │   │   ├── update_category.py
│   │   │   ├── delete_category.py
│   │   │   └── list_categories.py
│   │   ├── infrastructure/
│   │   │   └── category_repository_impl.py
│   │   └── routes.py                    # Blueprints Flask para /categories
│   │
│   ├── transactions/
│   │   ├── domain/
│   │   │   ├── transaction.py
│   │   │   └── transaction_repository.py
│   │   ├── application/
│   │   │   ├── create_transaction.py
│   │   │   ├── update_transaction.py
│   │   │   ├── delete_transaction.py
│   │   │   ├── get_transaction.py
│   │   │   └── list_transactions.py
│   │   ├── infrastructure/
│   │   │   └── transaction_repository_impl.py
│   │   └── routes.py                    # Blueprints Flask para /transactions
│   │
│   └── shared/
│       ├── database.py                  # Configuração SQLAlchemy (engine, session)
│       ├── exceptions.py                # Exceções customizadas do domínio
│       ├── jwt_service.py               # Helpers JWT (geração, validação)
│       └── models.py                    # Models ORM base (declarative_base)
│
├── tests/
│   ├── unit/
│   │   ├── auth/
│   │   │   ├── test_register_user.py
│   │   │   └── test_login_user.py
│   │   ├── categories/
│   │   │   └── test_category_use_cases.py
│   │   └── transactions/
│   │       └── test_transaction_use_cases.py
│   └── integration/
│       ├── test_auth_routes.py
│       ├── test_category_routes.py
│       └── test_transaction_routes.py
│
├── migrations/                          # Alembic migrations
│   ├── versions/
│   ├── env.py
│   └── alembic.ini
│
├── app.py                               # Factory function create_app()
├── config.py                            # Configurações por ambiente (dev, test, prod)
├── .env.example
├── Dockerfile
├── docker-compose.yml
└── requirements.txt
```

---

## Arquitetura DDD — camadas

### Domain
- Entidades puras (dataclasses), sem dependência de ORM ou framework.
- Interfaces de repositório como classes abstratas (`ABC`).
- Regras de negócio internas à entidade (ex: validar se `amount > 0`).

### Application (Use Cases)
- Orquestra entidades de domínio e repositórios.
- Recebe e retorna DTOs simples (dicts ou dataclasses).
- Lança exceções de domínio customizadas (`CategoryNotFound`, `Unauthorized`, etc).
- Não conhece Flask, SQLAlchemy nem HTTP.

### Infrastructure
- Implementação concreta dos repositórios usando SQLAlchemy.
- Models ORM separados das entidades de domínio.
- Conversão entre Model ORM ↔ Entidade de domínio.

### Routes (Interface/Presentation)
- Flask Blueprints por módulo.
- Recebe request HTTP, chama use case, retorna JSON.
- Responsável por serialização/deserialização.
- Aplica decorator `@jwt_required()` nas rotas protegidas.

---

## Endpoints

### Auth — `/auth`
| Método | Rota       | Descrição                  | Auth |
|--------|------------|----------------------------|------|
| POST   | /register  | Cadastro de novo usuário   | ❌   |
| POST   | /login     | Login, retorna JWT         | ❌   |
| POST   | /refresh   | Renova o access token      | ✅ (refresh token) |

### Categories — `/categories`
| Método | Rota    | Descrição                        | Auth |
|--------|---------|----------------------------------|------|
| GET    | /       | Lista categorias do usuário      | ✅   |
| POST   | /       | Cria nova categoria              | ✅   |
| PUT    | /:id    | Atualiza categoria               | ✅   |
| DELETE | /:id    | Remove categoria                 | ✅   |

### Transactions — `/transactions`
| Método | Rota    | Descrição                             | Auth |
|--------|---------|---------------------------------------|------|
| GET    | /       | Lista transações (suporta filtros)    | ✅   |
| POST   | /       | Cria nova transação                   | ✅   |
| GET    | /:id    | Detalhe de uma transação              | ✅   |
| PUT    | /:id    | Atualiza transação                    | ✅   |
| DELETE | /:id    | Remove transação                      | ✅   |

> Filtros sugeridos em `GET /transactions`: `?type=R`, `?type=D`, `?categorie_id=1`

---

## Regras de negócio

- Todo recurso (category, transaction) pertence a um `user_id` extraído do JWT — nunca do body da request.
- Um usuário só pode acessar/modificar seus próprios dados.
- `amount` deve ser maior que zero.
- `date` deve estar no formato ISO `YYYY-MM-DD`.
- `type` aceita apenas `R` (Receita) ou `D` (Despesa).
- Ao deletar uma categoria, verificar se há transactions vinculadas antes de permitir.
- Email deve ser único no cadastro.

---

## Estratégia de testes

### Testes unitários (`tests/unit/`)
- Testam use cases isolados.
- Repositórios substituídos por mocks (`pytest-mock`).
- Sem banco de dados, sem Flask.
- Cobrem: caminho feliz, erros esperados (not found, unauthorized, validação).

### Testes de integração (`tests/integration/`)
- Sobem a aplicação Flask com banco PostgreSQL de teste (via `docker-compose`).
- Testam o fluxo HTTP completo (request → response).
- Fixture que cria e destroi o banco a cada sessão de teste.

---

## Dockerfile

```dockerfile
FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 5000

CMD ["flask", "run", "--host=0.0.0.0", "--port=5000"]
```

---

## docker-compose.yml

```yaml
version: "3.9"

services:
  api:
    build: .
    ports:
      - "5000:5000"
    environment:
      - FLASK_ENV=development
      - DATABASE_URL=postgresql://postgres:postgres@db:5432/financial_db
      - JWT_SECRET_KEY=changeme
    depends_on:
      db:
        condition: service_healthy
    volumes:
      - .:/app

  db:
    image: postgres:16-alpine
    environment:
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: postgres
      POSTGRES_DB: financial_db
    ports:
      - "5432:5432"
    volumes:
      - pgdata:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres"]
      interval: 5s
      timeout: 5s
      retries: 5

volumes:
  pgdata:
```

---

## Variáveis de ambiente (`.env.example`)

```env
FLASK_ENV=development
FLASK_APP=app.py
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/financial_db
JWT_SECRET_KEY=sua_chave_secreta_aqui
JWT_ACCESS_TOKEN_EXPIRES=3600
JWT_REFRESH_TOKEN_EXPIRES=604800
```

---

## Ordem de implementação sugerida

1. Setup do projeto (Flask factory, config, .env)
2. Configuração do SQLAlchemy e Alembic
3. Models ORM das três tabelas
4. Módulo `auth`: entidade → repositório → use cases → routes
5. Módulo `categories`: entidade → repositório → use cases → routes
6. Módulo `transactions`: entidade → repositório → use cases → routes
7. Testes unitários de cada use case
8. Testes de integração das rotas
9. Dockerfile + docker-compose
10. Documentação Swagger (Flasgger)