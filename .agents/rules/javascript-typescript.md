---
name: javascript-typescript
description: Padrões para código JavaScript e TypeScript legível, tipado e imutável, subordinados ao ESLint, Prettier e tsconfig reais do aplicativo afetado.
---

# Regras de JavaScript e TypeScript

Use estas regras em código JavaScript ou TypeScript novo ou alterado. Antes de aplicá-las, identifique o aplicativo afetado (`package.json` mais próximo) e verifique a configuração efetiva de ESLint, Prettier, `tsconfig` (`strict`, `target`, `lib`) e versão do Node. A configuração automatizada do projeto prevalece sobre preferências de formatação deste documento; em conflito material, registre a divergência em vez de contorná-la.

As regras de tipagem valem para TypeScript. Em JavaScript puro, aplique as demais e use JSDoc com `checkJs` somente se o projeto já o adotar.

## Preferir `const`

Use `const` por padrão e `let` somente quando a variável precisar receber um novo valor. Nunca use `var`: ele tem escopo de função e sofre hoisting.

Evite:

```ts
var total = 0;
var retries = 0;
retries = retries + 1;
```

Prefira:

```ts
const total = 0;
let retries = 0;
retries = retries + 1;
```

`const` impede reatribuição, não mutação do conteúdo. Para imutabilidade de objetos e arrays, veja [Imutabilidade e coleções](#imutabilidade-e-coleções).

## Comparações explícitas

Use `===` e `!==`. Não use `==` nem `!=`, pois a conversão implícita de tipos produz resultados inesperados. Se o ESLint do projeto permitir `== null` (`eqeqeq` com `null: 'ignore'`), siga a configuração.

Evite:

```ts
if (userId == 0 || status != 'active') {
  return false;
}
```

Prefira:

```ts
if (userId === 0 || status !== 'active') {
  return false;
}
```

Para valores opcionais, avalie a condição necessária. Use `??` quando apenas `null` e `undefined` forem ausência, e `||` somente quando valores falsy, como string vazia ou zero, também forem inválidos:

```ts
const displayName = user.name ?? 'Usuário sem nome';
const pageSize = configuredPageSize || DEFAULT_PAGE_SIZE;
```

## Tipagem e proibição de `any`

Mantenha `strict` habilitado quando o projeto o adotar e não o desligue para fazer o código compilar. Não use `any`, explícito ou implícito. Use `unknown` para valores realmente desconhecidos e refine o tipo antes do uso. Evite asserções (`as T`) e o operador `!` para silenciar o compilador; prefira type guards ou validação.

Evite:

```ts
function parseResponse(response: any): any {
  return response.data;
}
```

Prefira:

```ts
type ApiResponse<T> = {
  data: T;
};

function parseResponse<T>(response: ApiResponse<T>): T {
  return response.data;
}
```

Entrada externa (HTTP, `JSON.parse`, storage, mensagens) é `unknown` até ser validada. Use type guards ou a biblioteca de schema já adotada no projeto:

```ts
function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === 'object' && value !== null;
}

function getMessage(value: unknown): string | undefined {
  if (!isRecord(value) || typeof value.message !== 'string') {
    return undefined;
  }

  return value.message;
}
```

Tipe parâmetros e retornos de funções exportadas e de funções que lidam com objetos. Prefira `type` ou `interface` com nomes de domínio a objetos anônimos repetidos:

```ts
type CreateProductInput = {
  name: string;
  priceInCents: number;
};

type Product = CreateProductInput & {
  id: string;
};

function createProduct(input: CreateProductInput): Product {
  return { id: crypto.randomUUID(), ...input };
}
```

Tipe retornos assíncronos com `Promise<T>` e represente a ausência no tipo:

```ts
async function findProduct(id: string): Promise<Product | undefined> {
  return productRepository.findById(id);
}
```

Deixe a inferência agir em variáveis locais e em parâmetros de callbacks cujo tipo já é conhecido; anotar `(user: User) =>` em um `users.map` apenas repete informação.

## Funções e arrow functions

Use arrow functions em callbacks, como os de `map`, `filter`, `reduce`, `sort` e handlers inline:

```ts
const activeNames = users.filter((user) => user.active).map((user) => user.name);
```

Para funções principais de módulos, serviços e handlers, siga a convenção já dominante no projeto. Sem convenção, prefira declarações `function`: elas são içadas e deixam explícito o ponto de entrada do módulo.

```ts
function listActiveUserNames(users: User[]): string[] {
  return users.filter((user) => user.active).map((user) => user.name);
}
```

Evite callbacks aninhados. Extraia funções nomeadas ou use `async/await`.

## Código assíncrono

- Prefira `async/await` a cadeias de `.then`.
- Não deixe promises flutuantes: aguarde, retorne ou trate explicitamente cada promise. Quando a execução em segundo plano for intencional, use `void` e trate o erro.
- Execute operações independentes em paralelo com `Promise.all` ou `Promise.allSettled`, conforme a falha de uma deva ou não interromper as demais.
- Propague `AbortSignal` em operações canceláveis, como requisições HTTP.

## Ternários simples

Use ternário somente para uma decisão curta e direta. Não aninhe ternários e não os use para executar efeitos colaterais.

Evite:

```ts
const label = isAdmin ? (isActive ? 'Administrador ativo' : 'Administrador inativo') : 'Usuário';
isReady ? startProcess() : stopProcess();
```

Prefira:

```ts
const label = isAdmin ? 'Administrador' : 'Usuário';

if (isReady) {
  startProcess();
} else {
  stopProcess();
}
```

Com mais de uma condição, use `if`, cláusulas de guarda ou uma função com nome expressivo:

```ts
function getAccessLabel(user: User): string {
  if (!user.active) {
    return 'Inativo';
  }

  return user.isAdmin ? 'Administrador' : 'Usuário';
}
```

## Imutabilidade e coleções

Não altere parâmetros, estado ou coleções compartilhadas. Retorne novos objetos e arrays. Use `map` para transformar, `filter` para selecionar, `find` para buscar um elemento e `reduce` somente quando a redução expressar claramente a intenção.

Evite:

```ts
function addTag(tags: string[], tag: string): string[] {
  tags.push(tag);
  return tags;
}
```

Prefira:

```ts
function addTag(tags: string[], tag: string): string[] {
  return [...tags, tag];
}

function activateUser(user: User): User {
  return { ...user, active: true };
}
```

`sort`, `reverse` e `splice` alteram o array original. Use `toSorted`, `toReversed` e `toSpliced` quando o `target`/`lib` do projeto incluir ES2023; caso contrário, copie antes:

```ts
function sortByName(users: readonly User[]): User[] {
  return [...users].sort((first, second) => first.name.localeCompare(second.name));
}
```

Use `readonly` em parâmetros e tipos quando quiser que o compilador impeça mutações.

## Tratamento de erros

Lance instâncias de `Error` com mensagens úteis. Não capture um erro apenas para ignorá-lo. Ao encapsular, preserve a causa com `{ cause }` (requer `lib` ES2022 ou superior):

```ts
function getErrorMessage(error: unknown): string {
  return error instanceof Error ? error.message : 'Erro desconhecido';
}

async function loadData(): Promise<Data> {
  try {
    return await dataRepository.load();
  } catch (error: unknown) {
    throw new Error(`Falha ao carregar dados: ${getErrorMessage(error)}`, { cause: error });
  }
}
```

Trate `catch` como `unknown` (`useUnknownInCatchVariables`, incluído em `strict`). Encapsule ou trate o erro apenas na camada que tiver contexto para decidir a resposta ou a recuperação; nas demais, deixe-o propagar.

## Imports, módulos e nomes

- Use módulos ES com `import` e `export`, salvo quando o pacote for declaradamente CommonJS.
- Remova imports não utilizados e não exporte símbolos que não façam parte do contrato do módulo.
- Use `import type` para importações somente de tipos quando o projeto usar `verbatimModuleSyntax` ou `isolatedModules`.
- Prefira nomes completos e expressivos. Use `is`, `has` e `can` em funções e variáveis booleanas, como `isValidEmail`, `hasPermission` e `canPublish`. Evite abreviações que não sejam universalmente compreendidas.
- Mantenha funções curtas e com uma única responsabilidade; trinta linhas são sinal de revisão, não proibição automática.
- Extraia constantes para números, strings e expressões regulares que representem regras de negócio.

## Segurança

- Mantenha segredos, tokens e chaves fora do código, de fixtures e do bundle. Em frontend, toda variável exposta ao cliente (`VITE_*`, `NEXT_PUBLIC_*` e equivalentes) é pública.
- Não registre dados sensíveis em `console` ou logs.
- Não monte HTML, SQL ou comandos de shell por concatenação de entrada externa.

## Validação

Ao concluir uma alteração em JavaScript ou TypeScript, execute as verificações configuradas no `package.json` do aplicativo afetado, usando o gerenciador de pacotes indicado pelo lockfile (`package-lock.json`, `pnpm-lock.yaml`, `yarn.lock` ou `bun.lockb`). Procure, nesta ordem, os scripts equivalentes a lint, typecheck (por exemplo `tsc --noEmit`), testes e build.

Use somente scripts existentes. Se não houver lint ou typecheck configurado, registre a ausência na entrega em vez de inventar um comando. O linter não substitui typecheck, testes ou build. Siga [execution.md](execution.md) para evidências e controle de processos iniciados.
