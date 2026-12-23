# Design visual e UX da interface

Use esta referência ao criar ou redesenhar uma tela. O design system, o tema e as telas existentes do projeto têm prioridade; use este texto para o que eles não definem. Ele não exige biblioteca, e não autoriza copiar código, imagens ou estilos de temas comerciais: siga a licença do projeto, também quanto a publicar os arquivos.

## Tokens

Defina cores, espaços e tamanhos de texto em um só lugar e use só esses valores nos componentes. Nomeie as cores pelo papel, não pelo tom. Se o projeto já tiver variáveis, complete-as em vez de criar outro conjunto. Com Tailwind ou outra solução, defina os mesmos papéis no tema dela.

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

## Layout

- Acrescente descrição só se ela disser algo que o título e os campos não dizem.
- Em tela estreita, margens somadas espremem o conteúdo: deixe a página ser a superfície ou reduza os espaços.
- Impeça que código curto ou número com unidade quebre no meio, inclusive em título de diálogo.
- Mantenha os nomes de botão que o projeto, os critérios ou os testes já fixaram.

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

- Meça o contraste no estado normal, em `hover`, com foco e em erro. Se houver tema escuro, meça os dois.
- Confira também as larguras logo antes e logo depois de cada mudança de layout, com nomes longos e números grandes.
- Registre os valores medidos. Preferência estética é melhoria, não defeito.
