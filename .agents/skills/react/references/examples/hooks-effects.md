# Exemplos de hooks, efeitos e memoização

## Evite efeito para valor derivado

```tsx
// Evite: estado redundante e uma renderização extra
const [fullName, setFullName] = useState('');

useEffect(() => {
  setFullName(`${firstName} ${lastName}`);
}, [firstName, lastName]);
```

Prefira calcular durante a renderização:

```tsx
const fullName = `${firstName} ${lastName}`;
```

## Evite efeito para reagir a evento

```tsx
// Evite: o envio é consequência do clique, não da mudança de estado
useEffect(() => {
  if (submitted) {
    void sendForm(form);
  }
}, [submitted, form]);
```

Prefira tratar no handler:

```tsx
async function handleSubmit(): Promise<void> {
  await sendForm(form);
}
```

## Efeito com limpeza

```tsx
useEffect(() => {
  const intervalId = window.setInterval(refreshClock, ONE_SECOND_IN_MS);
  return () => window.clearInterval(intervalId);
}, []);
```

## Memoização

Uma filtragem simples não precisa de `useMemo`:

```tsx
const visibleUsers = users.filter((user) => user.name.includes(searchTerm));
```

Sem React Compiler, memoize apenas cálculo comprovadamente custoso ou referência que precise ser estável:

```tsx
const report = useMemo(() => buildYearlyReport(transactions), [transactions]);
```
