# Pet Registry API

API REST para cadastrar pets e seus donos, com autenticação JWT. O projeto usa FastAPI para expor os endpoints, PostgreSQL para persistir os dados, SQLAlchemy para acessar o banco e Alembic para versionar o esquema.

## Contextos de negócio

O projeto é um **monólito modular**. Uma única aplicação FastAPI reúne dois contextos com responsabilidades distintas.

| Contexto | Responsabilidade |
| --- | --- |
| [`pets_and_owners`](src/app/contexts/pets_and_owners) | Gerencia o cadastro de pets e donos. Para criar ou atualizar um pet, o dono informado precisa existir. |
| [`identity`](src/app/contexts/identity) | Gerencia contas, verifica senhas e emite e valida tokens de acesso. As rotas protegidas usam a dependência `get_current_user` desse contexto. |

`Owner` representa o dono cadastrado de um animal. `User` representa a conta que acessa a API. Por exemplo, um usuário autenticado pode cadastrar um pet para um dono já registrado. O modelo atual mantém esses cadastros independentes.

## Arquitetura hexagonal

Cada contexto organiza o código em quatro camadas. As **portas** são contratos Python que descrevem o que o caso de uso precisa. Os **adaptadores** ligam esses contratos ao banco, às bibliotecas de autenticação e à interface HTTP.

| Camada | O que contém | Exemplo |
| --- | --- | --- |
| `domain` | Entidades, exceções e contratos de repositório. | [`Pet`](src/app/contexts/pets_and_owners/domain/entities/pet.py) e [`OwnerRepository`](src/app/contexts/pets_and_owners/domain/repositories/owner.py) |
| `application` | Casos de uso e contratos para serviços externos usados por eles. | [`PetUseCases`](src/app/contexts/pets_and_owners/application/use_cases/pets.py) e [`PasswordHasher`](src/app/contexts/identity/application/ports.py) |
| `infrastructure` | Modelos SQLAlchemy e implementações concretas das portas. | [`SqlPetRepository`](src/app/contexts/pets_and_owners/infrastructure/repositories/pet.py) |
| `presentation` | Rotas FastAPI, schemas Pydantic e montagem das dependências. | [Router de pets](src/app/contexts/pets_and_owners/presentation/routers/pets.py) e [dependências](src/app/contexts/pets_and_owners/presentation/dependencies.py) |

O pacote [`shared`](src/app/shared) reúne a configuração e a conexão com o banco. O [`main.py`](src/app/main.py) registra os routers, e a pasta [`migrations`](migrations) guarda o histórico do esquema do PostgreSQL.

### Do POST /pets ao banco

1. O FastAPI autentica a requisição com a dependência de `identity`. O schema `PetCreate` valida o JSON recebido.
2. O router monta um `Pet` e chama `PetUseCases.create`.
3. O caso de uso consulta `OwnerRepository`. Se o dono não existir, o router converte a exceção `OwnerNotFound` em HTTP `404`.
4. Quando o dono existe, o caso de uso salva o pet pela porta `PetRepository`. O adaptador SQLAlchemy grava na tabela `pets`, e a API devolve `201 Created` com o pet cadastrado.

A regra de verificar o dono pode ser testada chamando o caso de uso com repositórios em memória. O [guia de arquitetura](README_ARQUITETURA.md) explica os critérios usados para organizar os contextos e as camadas.

## Executar o projeto

### Com Docker

Com Docker e Docker Compose instalados, execute:

```bash
docker compose up --build
```

O container da API aplica as migrations ao iniciar. A documentação interativa fica em [Swagger UI](http://localhost:8000/docs), e o contrato está disponível em [OpenAPI](http://localhost:8000/openapi.json).

### Localmente com uv

Com Docker Compose e `uv` instalados, inicie o PostgreSQL. Se ainda não houver um `.env` local, crie-o a partir do arquivo de exemplo.

```bash
docker compose up -d db
cp -n .env.example .env
uv sync
uv run alembic upgrade head
uv run uvicorn app.main:app --reload --app-dir src
```

Para depurar com o VS Code, inicie o banco e aplique as migrations como acima. No painel **Run and Debug**, selecione **FastAPI: Debug** e pressione **F5**. A [configuração do VS Code](.vscode/launch.json) carrega o `.env` e inicia a API na porta 8000.

## Usar a API

1. Crie uma conta em `POST /auth/register` enviando `username` e `password` em JSON.
2. Envie as mesmas credenciais em `POST /auth/login` como formulário para receber o `access_token`.
3. Use o cabeçalho `Authorization: Bearer <access_token>` nas rotas protegidas. No Swagger, clique em **Authorize** e informe as credenciais.
4. Cadastre um dono em `POST /owners` e use o ID recebido no campo `owner_id` de `POST /pets`.

| Método | Endpoint | Operação |
| --- | --- | --- |
| GET | `/health` | Verificar se a API está respondendo |
| POST | `/auth/register` | Criar conta |
| POST | `/auth/login` | Obter token |
| POST, GET | `/owners` | Cadastrar ou listar donos |
| GET, PUT, DELETE | `/owners/{owner_id}` | Consultar, atualizar ou remover um dono |
| POST, GET | `/pets` | Cadastrar ou listar pets |
| GET, PUT, DELETE | `/pets/{pet_id}` | Consultar, atualizar ou remover um pet |

A [collection do Postman](postman/Pet-API.postman_collection.json) já salva o token e os IDs retornados. Para testar o fluxo, execute **Health check → Register user → Login → Create owner → Create pet**.

## Alterar o esquema do banco

Ao alterar um modelo SQLAlchemy, gere a migration com o banco local atualizado. Revise o `upgrade()` e o `downgrade()` gerados antes de aplicar a mudança.

```bash
uv run alembic revision --autogenerate -m "descreve a mudança"
uv run alembic upgrade head
```

Versione o arquivo gerado em `migrations/versions/` junto com a alteração do modelo.
