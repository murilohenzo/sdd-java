---
name: react
description: Padrões para implementar, revisar e refatorar código React com TypeScript, incluindo componentes, props, hooks, efeitos, memoização, integração com backend, formulários, segurança, acessibilidade, design visual e UX, estilização, testes e conferência no navegador. Use ao criar ou alterar componentes e hooks, revisar estado e efeitos, desenhar ou redesenhar uma tela ou avaliar a qualidade de uma interface React.
---

# React

Complementa [javascript-typescript.md](../../rules/javascript-typescript.md); as regras de linguagem continuam valendo.

## Antes de começar

Confirme no `package.json` e nas configurações do aplicativo afetado:

- versão de React e React DOM; recursos de React 19 só se aplicam quando ela for 19 ou superior;
- framework e roteamento (Vite, Next.js, React Router etc.) e se há Server Components;
- solução de estilo (Tailwind, CSS Modules, styled-components, design system interno);
- cliente HTTP e biblioteca de dados (TanStack Query, SWR, RTK Query) e onde ficam os módulos de API;
- React Compiler habilitado ou não;
- ferramentas de teste (Vitest ou Jest, Testing Library, Playwright) e regras do `eslint-plugin-react-hooks`.

Siga o que estiver adotado. Não introduza biblioteca, framework de estilo ou estrutura de pastas sem necessidade demonstrada; os exemplos abaixo ilustram princípios, não instituem dependências.

Carregue as referências somente quando necessário:

- [Componentes e props](references/examples/components.md)
- [Hooks, efeitos e memoização](references/examples/hooks-effects.md)
- [Acesso ao backend](references/examples/backend.md)
- [Acessibilidade](references/examples/accessibility.md)
- [Design visual e UX](references/ui-design.md), ao criar ou redesenhar uma tela
- [Estilização](references/examples/styling.md)
- [Testes](references/examples/testing.md)
- [10 boas práticas adicionais de React](references/react-best-practices.md)

## Componentes

- Use componentes funcionais com uma única responsabilidade e nomes que expressem seu papel, como `StatusCard` ou `LoadingIndicator`.
- Trinta linhas são sinal para revisar o componente, não um limite automático. Extraia subcomponentes ou hooks quando houver mais de uma responsabilidade, lógica de estado relevante ou JSX difícil de ler.
- Reutilize componentes e o design system existente para estruturas e comportamentos comuns.

## Props

- Declare as props com um tipo nomeado e desestruture as usadas pelo componente.
- Não repasse `{...props}` sem tipo: isso esconde a API e pode vazar atributos inesperados.
- Em wrappers de elementos nativos ou do design system, o repasse é aceitável quando o tipo for explícito, como `ComponentPropsWithoutRef<'button'>`, e as props próprias forem extraídas antes do `...rest`.
- Em React 19, receba `ref` como prop comum; use `forwardRef` apenas em versões anteriores.

Consulte os [exemplos de componentes e props](references/examples/components.md).

## Hooks e efeitos

- Crie hooks customizados com o prefixo `use` e siga as Rules of Hooks com `eslint-plugin-react-hooks` habilitado.
- Use `useEffect` somente para sincronizar com sistemas externos: requisições iniciadas manualmente, assinaturas, timers ou APIs do navegador.
- Não use `useEffect` para calcular valores derivados, reagir a eventos de interação ou espelhar props em estado. Calcule durante a renderização ou trate no handler.
- Todo efeito que cria recurso externo retorna a limpeza correspondente; requisições são abortadas ou têm o resultado obsoleto ignorado.

## Memoização

Com React Compiler habilitado, não adicione `useMemo`, `useCallback` ou `memo` manualmente sem medição. Sem ele, use-os apenas para cálculos comprovadamente custosos ou para estabilizar referências passadas a componentes memoizados ou dependências de efeitos. Declare todas as dependências usadas.

Consulte os [exemplos de hooks, efeitos e memoização](references/examples/hooks-effects.md).

## Acesso ao backend

- Separe o acesso ao backend do código visual: chamadas HTTP, URL base e validação de respostas ficam em módulos de API, no local já adotado pelo projeto.
- Leia a URL base da configuração do ambiente; não fixe hosts no código.
- Trate o corpo da resposta como `unknown` e valide-o antes de usá-lo, conforme a rule de JS/TS. Se o contrato OpenAPI gerar um cliente, use-o em vez de escrever as chamadas à mão.
- Se houver biblioteca de dados adotada, use-a para cache, carregamento e erro. Caso contrário, encapsule carregamento, sucesso e erro em um hook com cancelamento.
- O componente consome o estado do hook e cuida apenas de apresentação e interação.

Consulte os [exemplos de acesso ao backend](references/examples/backend.md).

## Formulários

- Associe cada campo a um `label` e cada mensagem de erro ao campo com `aria-describedby` e `aria-invalid`.
- A validação no cliente antecipa o erro, mas não substitui a do servidor. Trate a resposta de erro do contrato: mostre a mensagem no campo quando ela o identificar, ou no formulário quando não.
- Impeça envio duplicado enquanto a requisição estiver em andamento e preserve o que foi digitado quando ela falhar.
- Desabilitar o botão que tem o foco pode tirar o foco do teclado. Durante o envio, use `aria-disabled` com bloqueio no handler ou devolva o foco ao terminar.
- Se a operação aceitar chave de idempotência, reutilize a mesma chave ao repetir o mesmo envio e gere outra quando os dados mudarem. Guarde a chave de cada envio sem resposta conhecida até a resposta definitiva: um envio diferente no meio ou recarregar a página não pode descartá-la. Teste a sequência A incerto, B respondido (recusado e confirmado), A de novo.
- `localStorage` e `sessionStorage` podem lançar erro por bloqueio ou cota. Trate a falha e teste a tela sem eles; ela não pode travar.
- A mensagem de erro só promete o que o código garante.

## Segurança

- Não use `dangerouslySetInnerHTML` com conteúdo externo. Se a exibição de HTML for requisito, sanitize-o com a biblioteca adotada. Valide o esquema de URLs recebidas antes de usá-las em `href` ou `src`.
- Siga a decisão do projeto sobre onde guardar o token. Se ela não existir, trate-a como decisão de arquitetura; não coloque token em URL, log ou `localStorage` por conveniência.
- Esconder um botão ou uma rota melhora a interface, mas não autoriza: a permissão é conferida no servidor.
- Redirecione somente para caminhos internos quando o destino vier da URL ou de armazenamento.

## Acessibilidade

- Prefira elementos HTML semânticos (`button`, `a`, `nav`, `main`, `form`, `label`); use ARIA apenas quando a semântica nativa não expressar o papel ou o estado.
- Todo controle interativo tem nome acessível. Se houver texto visível, ele já é o nome: não sobrescreva com `aria-label` divergente (WCAG 2.5.3). Use `aria-label` em controles só com ícone.
- Indique estado com atributos nativos (`disabled`, `checked`) ou com `aria-expanded`, `aria-pressed` e `aria-current` quando não houver equivalente nativo.
- Anuncie mensagens assíncronas: `role="status"` para informações e `role="alert"` para erros. Marque com `aria-busy` a região que está sendo atualizada.
- Garanta navegação por teclado e foco visível.

Consulte os [exemplos de acessibilidade](references/examples/accessibility.md).

## Design visual e UX

O design system e as telas existentes do projeto vêm primeiro. Para o que eles não definem, siga a [referência de design visual e UX](references/ui-design.md):

- cores nomeadas pelo papel, e nunca só a cor para dar significado;
- poucos tamanhos de texto e espaços tirados de uma escala, com destaque para o dado que a pessoa veio buscar;
- título no início da página, ação principal junto dele ou da tarefa e uma ação primária por região;
- carregamento, vazio, sem resultado e erro desenhados junto com o caminho feliz;
- ação destrutiva separada, com desfazer ou confirmação que diga o que será perdido;
- conteúdo reorganizado em telas estreitas, sem perder informação nem ação.

## Estilização

- Use a solução de estilo adotada pelo projeto e os tokens do design system, quando existirem.
- Com Tailwind, mantenha classes utilitárias no JSX e expresse variantes com um mapa ou com o utilitário já adotado (`clsx`, `cva`), não com ternários espalhados.
- Evite `style` inline, exceto para valores realmente dinâmicos.
- Garanta estados de foco, hover, disabled e responsividade.

Consulte os [exemplos de estilização](references/examples/styling.md).

## Testes

- Teste comportamento observável pelo usuário com a ferramenta já configurada, preferindo consultas por papel e nome acessível (`getByRole`) a seletores de implementação.
- Simule interações com `@testing-library/user-event` quando disponível e intercepte a rede na fronteira (MSW ou mock do módulo de API), não no hook.
- Cubra carregamento, sucesso, erro e estados vazios dos componentes que consomem dados.
- No fluxo SDD, cite `<slug>/<ID>` no título, como `it('reserva-estoque/TC-02 — CA-01: ...')`, conforme [a regra de testes](../../rules/tests.md).

Consulte os [exemplos de testes](references/examples/testing.md).

## Conferência no navegador

O jsdom não calcula layout: um teste de componente aprovado não prova que a tela cabe, rola ou mantém o foco visível. Quando a mudança afetar aparência, responsividade, foco ou navegação, confira em um navegador real, com o build e a API que o caso exigir:

- as larguras suportadas pelo projeto; se não houver definição, use uma de celular (360 px) e uma de desktop (1280 px) e registre a premissa;
- ausência de rolagem lateral, texto cortado, sobreposição e controle espremido;
- contraste, área de toque e hierarquia visual, com os mínimos da [referência de design](references/ui-design.md#conferência);
- a jornada só por teclado, com foco visível, foco inicial e retorno do foco ao fechar diálogos e menus;
- carregamento, vazio e erro com textos longos e dados reais do contrato;
- console sem erros e rede sem chamadas inesperadas.

Registre cada conferência como `E2E-*` ou `MAN-*`, com larguras, passos e resultado. Sem navegador ou servidor disponível, o estado é `BLOQUEADO`, não aprovado.

## Boas práticas adicionais

Aplique também as [10 boas práticas adicionais de React](references/react-best-practices.md): pureza, Rules of Hooks, imutabilidade, chaves estáveis, modelagem de estado, fonte única de verdade, atualizadores funcionais, limpeza de efeitos, preservação de estado e reducers.
