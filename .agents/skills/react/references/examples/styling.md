# Exemplos de estilização

Os exemplos usam Tailwind CSS; aplique-os somente se ele estiver configurado no projeto. Com outra solução, mantenha os mesmos princípios: tokens do design system, variantes explícitas e estados de interação visíveis.

## Controle com estados de interação

O texto visível é o nome acessível; não há `aria-label` divergente:

```tsx
<button
  type="button"
  onClick={onRefresh}
  className="rounded-md bg-slate-900 px-4 py-2 text-white hover:bg-slate-700 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blue-500 disabled:opacity-50"
>
  Atualizar status
</button>
```

Prefira `focus-visible` a remover o contorno em `focus`: o anel aparece na navegação por teclado sem poluir o clique.

## Variantes

Expresse variantes com mapa tipado ou com o utilitário já adotado (`clsx`, `cva`), em vez de ternários espalhados no JSX:

```tsx
const SIZE_CLASS: Record<'sm' | 'md', string> = {
  sm: 'px-2 py-1 text-sm',
  md: 'px-4 py-2 text-base',
};
```
