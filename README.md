# Pet API

API simples de cadastro de pets e donos, construída com FastAPI, PostgreSQL e arquitetura hexagonal. O projeto usa `uv` para gerenciar dependências e Alembic para migrations.

## Requisitos

- Docker e Docker Compose
- `uv` (opcional para desenvolvimento local)

## Executar com Docker

```bash
docker compose up --build
```

A API ficará disponível em http://localhost:8000. A documentação Swagger fica em http://localhost:8000/docs e o schema OpenAPI em http://localhost:8000/openapi.json.

As migrations são executadas automaticamente quando o container da API inicia.

## Debug no VS Code

Para debugar localmente:

1. Inicie o PostgreSQL com `docker compose up -d db`.
2. Copie `.env.example` para `.env` caso ainda não tenha feito isso.
3. Execute `uv run alembic upgrade head` para aplicar as migrations.
4. Abra o painel **Run and Debug**, selecione `FastAPI: Debug` e pressione `F5`.

A configuração está em `.vscode/launch.json`, inicia o Uvicorn na porta `8000`, carrega o `.env` e permite colocar breakpoints nos arquivos dentro de `src`.

## Collection do Postman

Importe [postman/Pet-API.postman_collection.json](postman/Pet-API.postman_collection.json) no Postman. A collection já possui a variável `base_url`, autenticação Bearer e scripts para salvar automaticamente o token, o ID do dono e o ID do pet.

Para testar o fluxo completo, execute nesta ordem: `Health check`, `Register user`, `Login`, `Create owner`, `Create pet` e depois os demais endpoints.

## Executar localmente com uv

Suba apenas o PostgreSQL:

```bash
docker compose up -d db
cp .env.example .env
uv sync
uv run alembic upgrade head
uv run uvicorn app.main:app --reload --app-dir src
```

## Autenticação

Crie um usuário em `POST /auth/register` e faça login em `POST /auth/login` usando formulário OAuth2 (`username` e `password`). O token JWT retornado contém somente o ID numérico do usuário no claim `sub`, além da expiração padrão.

As rotas de donos e pets exigem `Authorization: Bearer <token>`. No Swagger, clique em **Authorize** para informar o token.

## Endpoints principais

- `POST /auth/register` e `POST /auth/login`
- `POST|GET /owners`, `GET|PUT|DELETE /owners/{owner_id}`
- `POST|GET /pets`, `GET|PUT|DELETE /pets/{pet_id}`
- `GET /health`

## Estrutura por contextos

- `contexts/pets_and_owners` gerencia donos e pets. O cadastro e a atualização de um pet consultam o dono pela porta `OwnerRepository`.
- `contexts/identity` gerencia contas, senhas e tokens. As rotas protegidas de `pets_and_owners` usam a dependência FastAPI `get_current_user` exposta pela apresentação de `identity`.
- `shared` reúne configuração e conexão com o banco. `main.py` registra os routers e `migrations` mantém o histórico do Alembic.

Dentro de cada contexto, `domain` define entidades e contratos de repositório, `application` implementa os casos de uso, `infrastructure` contém os adaptadores e `presentation` expõe os endpoints. A apresentação conecta os casos de uso aos adaptadores concretos.

No `POST /pets`, o router valida a requisição e monta um `Pet`. O caso de uso verifica se o dono existe pela porta `OwnerRepository` e salva o pet pela porta `PetRepository`. O adaptador SQLAlchemy grava na tabela `pets`, e a apresentação converte o resultado em `PetResponse`.

Veja o [guia de arquitetura](README_ARQUITETURA.md) para os critérios de organização.
