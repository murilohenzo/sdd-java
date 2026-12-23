# Exemplos de componentes e props

## Componente pequeno com variantes em mapa

```tsx
type ApiStatus = 'online' | 'offline';

type StatusCardProps = {
  status: ApiStatus;
};

const STATUS_LABEL: Record<ApiStatus, string> = {
  online: 'API online',
  offline: 'API offline',
};

const STATUS_CLASS: Record<ApiStatus, string> = {
  online: 'text-green-700',
  offline: 'text-red-700',
};

export function StatusCard({ status }: StatusCardProps) {
  return (
    <section aria-labelledby="api-status-title" className="rounded-lg border p-4">
      <h2 id="api-status-title" className="text-sm font-medium">
        Status da API
      </h2>
      <p className={STATUS_CLASS[status]}>{STATUS_LABEL[status]}</p>
    </section>
  );
}
```

O nome da seção vem do título visível. Em componentes reutilizados mais de uma vez na mesma página, gere o `id` com `useId`.

## Props explícitas

Evite repassar props sem tipo, pois isso esconde a API do componente e pode vazar atributos inesperados:

```tsx
// Evite
function Button(props: any) {
  return <button {...props} />;
}
```

Em um componente de domínio, declare as props usadas. O texto visível já é o nome acessível; não repita em `aria-label`:

```tsx
type ButtonProps = {
  label: string;
  onClick: () => void;
  disabled?: boolean;
};

export function Button({ label, onClick, disabled = false }: ButtonProps) {
  return (
    <button
      type="button"
      disabled={disabled}
      onClick={onClick}
      className="rounded bg-blue-600 px-4 py-2 text-white disabled:opacity-50"
    >
      {label}
    </button>
  );
}
```

## Wrapper de elemento nativo

Em um componente de base do design system, o repasse é aceitável quando o tipo das props for explícito e as props próprias forem extraídas antes:

```tsx
import type { ComponentPropsWithoutRef } from 'react';

type Variant = 'primary' | 'secondary';

type BaseButtonProps = ComponentPropsWithoutRef<'button'> & {
  variant?: Variant;
};

const VARIANT_CLASS: Record<Variant, string> = {
  primary: 'bg-blue-600 text-white',
  secondary: 'border border-slate-300 text-slate-900',
};

export function BaseButton({ variant = 'primary', type = 'button', className, ...rest }: BaseButtonProps) {
  const classes = `rounded px-4 py-2 disabled:opacity-50 ${VARIANT_CLASS[variant]} ${className ?? ''}`;

  return <button type={type} className={classes} {...rest} />;
}
```

Em React 19, `ref` chega em `rest` como prop comum; em versões anteriores, use `forwardRef`.
