# Design visual e UX da interface

Use esta referência ao criar ou redesenhar uma tela de trabalho, como cadastro, lista ou painel. O design system, o tema e as telas existentes do projeto têm prioridade; use este texto para o que eles não definem. Ele não exige biblioteca nem framework de estilo: adotar um deles é decisão do projeto.

Não copie código, imagens ou estilos de temas comerciais. Se o projeto tiver licença, siga os limites dela; se o repositório for público, confira se ela permite publicar os arquivos.

## Tokens

Defina cores, espaços e tamanhos de texto em um só lugar e use só esses valores nos componentes. Nomeie as cores pelo papel, não pelo tom. Com Tailwind ou outra solução, defina os mesmos papéis no tema dela.

```css
:root {
  --color-page: #f5f6f8;
  --color-surface: #ffffff;
  --color-text: #1c2430;
  --color-text-muted: #566070;
  --color-border: #dfe3e8; /* só decorativa */
  --color-control-border: #6b7685;
  --color-primary: #1f4fbf;
  --color-on-primary: #ffffff;
  --color-success: #17663a;
  --color-success-soft: #e6f4ec;
  --color-warning: #7a4b00;
  --color-warning-soft: #fff4dc;
  --color-danger: #a3211b;
  --color-danger-soft: #fdecea;

  --space-1: 0.25rem;
  --space-2: 0.5rem;
  --space-4: 1rem;
  --space-6: 1.5rem;
  --space-8: 2rem;

  --text-sm: 0.875rem;
  --text-base: 1rem;
  --text-xl: 1.5rem;
}
```

Reserve a cor primária para ação e seleção. Acompanhe a cor de situação com texto ou ícone.

## Hierarquia e página

- Destaque o dado que a pessoa veio buscar. Rótulo, código e detalhe ficam em segundo plano, sem perder o contraste mínimo.
- Comece pelo título e deixe a ação principal da página junto dele ou da tarefa. Acrescente descrição só se ela disser algo que o título e os campos não dizem.
- Use uma ação primária por região. Em botão novo, prefira verbo e objeto, como “Excluir pasta”; mantenha os nomes que o projeto, os critérios ou os testes já fixaram.
- Evite cartão dentro de cartão. Em tela estreita, margens somadas espremem o conteúdo: deixe a página ser a superfície ou reduza os espaços.
- Impeça que código curto ou número com unidade quebre no meio da linha.

## Tabelas e listas

- Use tabela para comparar valores entre itens; para abrir um item por vez, uma lista costuma bastar.
- Alinhe números à direita, com a mesma precisão e `font-variant-numeric: tabular-nums`.
- Faça do nome do item o link para o detalhe. Não dependa de `hover` para revelar ações.
- Indique a ordenação com `aria-sort` e um ícone. Mostre os filtros ativos, como limpá-los e se há mais itens.
- Em tela estreita, troque a tabela por uma lista com os campos principais. Se a comparação for essencial, dê rolagem horizontal só a ela, em uma região focável e com nome.

## Estados e ações destrutivas

- Carregando: reserve o espaço do conteúdo, para a página não se deslocar.
- Vazio pela primeira vez: diga o que aparecerá ali e como começar. Sem resultado: mostre o filtro usado e como limpá-lo, só depois de a resposta confirmar que não há itens.
- Erro: diga o que aconteceu, o que foi preservado e como tentar de novo, no lugar do conteúdo que falhou. Não use notificação temporária para erro nem para informação necessária para continuar.
- Ação destrutiva: separe-a das outras e prefira oferecer desfazer. Se não for possível, confirme dizendo o que será perdido, com o mesmo verbo no botão.

## Tema escuro

Implemente só quando for requisito ou já existir. Troque os valores dos tokens, não os componentes, declare `color-scheme` e meça o contraste de novo.

## Conferência

Acrescente estes itens à conferência no navegador. Os mínimos são do nível AA da [WCAG 2.2](https://www.w3.org/TR/WCAG22/).

| Item | Mínimo |
| --- | --- |
| Texto sobre o fundo, inclusive secundário, em botão e em `placeholder` | 4,5:1 |
| Texto grande: a partir de 24 px, ou 18,66 px em negrito | 3:1 |
| Borda ou forma que identifica um controle, ícone com significado e indicador de foco | 3:1 |
| Área de toque ou clique | 24 × 24 px, ou espaçamento equivalente; prefira 44 px nas ações principais |
| Conteúdo em 320 px de largura | Sem rolagem lateral da página, salvo em conteúdo que exija duas dimensões, como tabela |
| Texto ampliado a 200% | Sem perda de conteúdo nem de função |

- Meça o contraste no estado normal, em `hover`, com foco e em erro.
- Use nomes longos e números grandes e compare com uma tela vizinha do projeto.
- Registre os valores medidos. Preferência estética é melhoria, não defeito.
