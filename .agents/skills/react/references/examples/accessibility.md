# Exemplos de acessibilidade

## Região com carregamento e erro anunciados

`role="status"` já implica `aria-live="polite"`; `role="alert"` anuncia imediatamente. `aria-busy` fica na região que está sendo atualizada:

```tsx
function HealthPanel() {
  const state = useApiHealth();

  return (
    <section aria-labelledby="health-title" aria-busy={state.status === 'loading'}>
      <h2 id="health-title">Saúde da API</h2>
      {state.status === 'loading' && <p role="status">Consultando a API...</p>}
      {state.status === 'error' && <p role="alert">{state.message}</p>}
      {state.status === 'success' && <StatusCard status={toApiStatus(state.health)} />}
    </section>
  );
}
```

## Botão somente com ícone

Sem texto visível, o controle precisa de nome acessível, e o ícone decorativo fica oculto:

```tsx
<button type="button" aria-label="Fechar" onClick={onClose}>
  <XIcon aria-hidden="true" />
</button>
```

## Controle com estado

```tsx
<button type="button" aria-expanded={isOpen} aria-controls="filters-panel" onClick={toggleFilters}>
  Filtros
</button>
<div id="filters-panel" hidden={!isOpen}>
  {/* filtros */}
</div>
```
