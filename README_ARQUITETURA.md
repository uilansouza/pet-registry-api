# Guia de implementação da arquitetura hexagonal por contextos

Use este documento como instrução para implementar ou reorganizar um projeto usando arquitetura hexagonal e práticas de Domain-Driven Design (DDD). A referência é a Policy Library API. Adapte os nomes, os conceitos e os componentes à stack e ao domínio do projeto de destino.

## Objetivo

Organize o código em módulos de negócio com limites explícitos. Dentro de cada módulo, mantenha as regras de domínio independentes de HTTP, banco de dados e serviços externos. Use casos de uso para coordenar operações e portas para expressar as dependências externas dessas operações.

Trate a estrutura abaixo como referência para um monólito modular. Crie as pastas à medida que surgirem responsabilidades concretas.

```text
app/
├── contexts/
│   └── <contexto>/
│       ├── domain/
│       │   ├── entities/
│       │   ├── value_objects/
│       │   ├── services/
│       │   ├── repositories/
│       │   └── exceptions/
│       ├── application/
│       │   ├── use_cases/
│       │   ├── dto/
│       │   └── ports/
│       ├── infrastructure/
│       │   └── repositories/
│       └── presentation/
│           ├── routers/
│           ├── schemas/
│           └── dependencies/
├── shared/
└── main.py
```

## Como identificar os contextos

- Leia a documentação, as rotas, os modelos de dados e os testes existentes. Identifique operações de negócio, vocabulário, regras e quem é responsável por cada conjunto de dados.
- Agrupe operações que usam o mesmo modelo e precisam manter as mesmas regras. Na Policy Library, `priorities` cuida de regras de prioridade, `configuration` de parâmetros dos motores, `demand` de unidades de demanda e `reporting` de consultas e relatórios de execução.
- Quando dois módulos precisarem se comunicar, estabeleça um contrato explícito, por exemplo, um caso de uso público ou uma porta com um adaptador. Preserve a responsabilidade de cada módulo sobre seus dados e regras.
- Use `shared/` para recursos transversais, como logging, middleware e conexão com o banco. Mantenha os conceitos de negócio no módulo responsável por eles.

## Responsabilidades e dependências

| Camada | Responsabilidade |
|---|---|
| `domain` | Entidades com identidade e comportamento, objetos de valor, invariantes, serviços de domínio e contratos de repositório quando expressarem operações do domínio. Em Python, use classes ou dataclasses independentes do framework. |
| `application` | Casos de uso, DTOs e portas externas exigidas pelos fluxos da aplicação. Coordena validações que precisam consultar outros registros, persistência e efeitos externos. Depende do domínio e de contratos próprios. |
| `infrastructure` | Adaptadores concretos para banco, arquivos, filas e serviços externos. Implementa portas e converte registros externos em tipos internos. |
| `presentation` | Adaptadores de entrada. Validam o formato da requisição, chamam o caso de uso e convertem resultados e erros em respostas. Em FastAPI, use routers, schemas e `Depends`. |

Mantenha as dependências de código voltadas para dentro. A aplicação importa os contratos que usa. A infraestrutura importa esses contratos para implementá-los. A composição, em `main.py` ou nas dependências da apresentação, conecta as implementações aos casos de uso. Um caso de uso recebe suas dependências no construtor e pode ser executado sem subir o servidor HTTP.

Modele regras sobre o estado de uma entidade no domínio. Quando uma regra exige consultar dados persistidos, coordene a consulta no caso de uso. Para invariantes que precisam valer sob concorrência, use a garantia adequada no armazenamento, como uma restrição de unicidade ou uma transação, e traduza a falha para o erro que o fluxo espera.

## Exemplo de ponta a ponta

Na Policy Library, o cadastro de regra de prioridade segue este fluxo.

1. O router recebe a requisição, valida o formato e monta o DTO de entrada.
2. `CreatePriorityRuleUseCase` cria uma `PriorityRule`. A entidade exige justificativa quando a prioridade é zero e valida as datas de vigência.
3. O caso de uso consulta `PriorityRuleRepository` para verificar se já existe uma regra ativa com a mesma prioridade para o tenant. Se a operação for válida, salva a regra pela mesma porta.
4. `PostgresPriorityRuleRepository` implementa a consulta e a persistência. O router recebe o resultado e o converte no schema de resposta.

O mesmo princípio vale para outros tipos de integração. Em `reporting`, o repositório de execuções recebe uma porta de armazenamento. A composição seleciona o adaptador local ou Huawei OBS conforme a configuração.

## Como aplicar ao projeto de destino

1. Inventarie os fluxos existentes e identifique os contextos a partir do domínio. Registre as responsabilidades e dependências de cada contexto.
2. Escolha um fluxo representativo. Identifique o ponto de entrada, as regras de negócio, a persistência e as integrações que ele usa.
3. Implemente a entidade ou objeto de valor onde houver regras a encapsular. Crie o caso de uso e declare as portas externas de que ele precisa.
4. Implemente ou reaproveite os adaptadores. Conecte o fluxo ao ponto de entrada normal do projeto e preserve os contratos públicos, os dados existentes e o comportamento que a mudança não pretende alterar.
5. Valide o domínio diretamente, exercite o caso de uso com implementações em memória quando fizer sentido e rode os testes de integração pelo ponto de entrada. Em uma migração, avance fluxo por fluxo.

Ao entregar, descreva os contextos encontrados, a responsabilidade de cada um, os contratos entre módulos e um fluxo completo, da entrada ao armazenamento. Informe quais verificações foram executadas e quais decisões dependem de hipóteses sobre o domínio.
