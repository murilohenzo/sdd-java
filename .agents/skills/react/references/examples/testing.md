# Exemplos de testes

Os exemplos usam Vitest e Testing Library; adapte à ferramenta configurada no projeto (Jest usa `jest.mock` e `jest.fn`).

## Comportamento observável e estados de dados

```tsx
import { render, screen } from '@testing-library/react';
import { describe, expect, it, vi } from 'vitest';
import { fetchHealth } from '../api/health';
import { HealthPanel } from './HealthPanel';

vi.mock('../api/health');

describe('HealthPanel', () => {
  it('exibe o status quando a API responde', async () => {
    vi.mocked(fetchHealth).mockResolvedValue({ status: 'UP' });

    render(<HealthPanel />);

    expect(await screen.findByText('API online')).toBeInTheDocument();
  });

  it('anuncia o erro quando a API falha', async () => {
    vi.mocked(fetchHealth).mockRejectedValue(new Error('Falha ao consultar a API: HTTP 503'));

    render(<HealthPanel />);

    expect(await screen.findByRole('alert')).toHaveTextContent('HTTP 503');
  });
});
```

## Interação pelo papel e nome acessível

```tsx
import userEvent from '@testing-library/user-event';

it('aciona a atualização ao clicar', async () => {
  const onRefresh = vi.fn();
  render(<RefreshButton onRefresh={onRefresh} />);

  await userEvent.click(screen.getByRole('button', { name: 'Atualizar status' }));

  expect(onRefresh).toHaveBeenCalledOnce();
});
```

Consultar por papel e nome também valida a acessibilidade: se o teste não encontra o botão pelo nome, o leitor de tela também não o anuncia corretamente.
