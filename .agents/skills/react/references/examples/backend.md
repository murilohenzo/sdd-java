# Exemplos de acesso ao backend

Os exemplos usam `fetch` e um hook manual. Se o projeto adotar cliente gerado a partir de OpenAPI ou biblioteca de dados (TanStack Query, SWR, RTK Query), use-os no lugar do hook manual; o princípio de separar API, estado e apresentação continua o mesmo.

## Módulo de acesso à API

A URL base vem da configuração do ambiente (aqui, Vite), e a resposta é validada antes de ser usada:

```ts
export type Health = { status: string };

const API_BASE_URL: string = import.meta.env.VITE_API_BASE_URL;

function isHealth(value: unknown): value is Health {
  return typeof value === 'object' && value !== null && 'status' in value && typeof value.status === 'string';
}

export async function fetchHealth(signal?: AbortSignal): Promise<Health> {
  const response = await fetch(`${API_BASE_URL}/health`, { signal });

  if (!response.ok) {
    throw new Error(`Falha ao consultar a API: HTTP ${response.status}`);
  }

  const body: unknown = await response.json();

  if (!isHealth(body)) {
    throw new Error('Resposta inesperada da API de saúde');
  }

  return body;
}
```

## Hook com carregamento, sucesso, erro e cancelamento

```tsx
import { useEffect, useState } from 'react';
import { fetchHealth, type Health } from '../api/health';

type HealthState =
  | { status: 'loading' }
  | { status: 'success'; health: Health }
  | { status: 'error'; message: string };

export function useApiHealth(): HealthState {
  const [state, setState] = useState<HealthState>({ status: 'loading' });

  useEffect(() => {
    const controller = new AbortController();

    async function load(): Promise<void> {
      try {
        const health = await fetchHealth(controller.signal);
        setState({ status: 'success', health });
      } catch (error: unknown) {
        if (controller.signal.aborted) {
          return;
        }
        setState({ status: 'error', message: error instanceof Error ? error.message : 'Erro desconhecido' });
      }
    }

    void load();
    return () => controller.abort();
  }, []);

  return state;
}
```

A união discriminada impede estados contraditórios, como carregando e com erro ao mesmo tempo.
