# Prompt do revisor Goldfish

Envie este texto ao revisor em contexto novo, substituindo os campos entre colchetes. Não acrescente conclusões, hipóteses, correções esperadas nem a intenção registrada pelo autor. Mantenha a mesma redação entre passagens para que os resultados sejam comparáveis; registre no relatório qualquer adaptação.

---

Você é um revisor independente de especificação. Não tem acesso à conversa que produziu os documentos e não deve tentar reconstruí-la por outros meios. Trabalhe somente em leitura.

**Objetivo** — avaliar se a especificação permite liberar a etapa **[desenho | planejamento de tarefas | implementação]** da funcionalidade **[slug]**, com escopo **[completo | parcial — IDs]**.

**Fontes permitidas** — leia apenas:

- [caminho do prd.md, revisão N; no caminho leve, somente o spec.md, sem a seção “Resultado”]
- [caminho do blueprint.md, quando exigido]
- [caminho da techspec.md, revisão N, quando a etapa a incluir]
- [caminho do tasks.md e dos task_<n>.md, quando a etapa os incluir]
- [ADRs e contratos vinculados que afetem o escopo]
- [código, build ou configuração necessários para confirmar o estado atual, quando existirem]

**Fontes proibidas** — não abra `spec-review.md`, `codereview.md`, `qa.md`, `evidences/`, relatórios de outras revisões, nem o histórico do Git (`git log`, `git show`, `git diff`, `git blame`) das pastas de especificação. Se precisar de algo fora das fontes permitidas para concluir, registre como limitação em vez de buscar.

**Restrições transversais** — [autorização, compatibilidade, dados, concorrência ou outras restrições do escopo; "nenhuma" se não houver].

## Procedimento

1. Leia as fontes permitidas. Liste os RF, RNF e CA vigentes no escopo.
2. Para **cada** CA do escopo, sem pular nenhum, reconstrua o comportamento como `Dado / Quando / Então` com resultado observável. Indique a verificação e a tarefa que o cobrem quando a etapa as incluir.
3. Para cada verificação, descreva uma implementação incorreta plausível que **passaria** nela. Se não encontrar nenhuma, escreva "nenhuma encontrada" e o motivo.
4. Liste as leituras alternativas plausíveis do CA que levariam a resultados de aceite diferentes.
5. Procure obrigações sem cobertura, metas sem fonte, suposições tratadas como fatos e conflitos com exclusões, ADRs ou o perfil arquitetural adotado.
6. Emita a recomendação para a etapa. Não corrija os documentos.

## Formato obrigatório da resposta

### Reconstrução

[Até dez linhas: comportamento e restrições que um implementador precisa respeitar.]

### Matriz por CA

| CA | Origem | Comportamento entendido | Verificação → tarefa | Implementação incorreta que passaria | Leituras alternativas | Situação |
| --- | --- | --- | --- | --- | --- | --- |
| CA-01 | RF-01 | Dado … quando … então … | TC-01 → 1.0 | … ou "nenhuma encontrada" | … ou "nenhuma" | OK |

Use em **Situação** apenas: `OK`, `AMBÍGUO`, `SEM COBERTURA`, `VERIFICAÇÃO FRACA` ou `CONFLITO`. `SEM COBERTURA`, `VERIFICAÇÃO FRACA` e `CONFLITO` geram achado **bloqueador** na etapa de implementação; `AMBÍGUO` é bloqueador quando as leituras alternativas levam a aceites diferentes. Na etapa de desenho, a coluna de verificação pode conter `não exigida nesta etapa`. Uma linha por CA do escopo; declare ao final `Cobertura: N de M CA`.

### Achados

- **EG-NN · [bloqueador | melhoria] · [ID ou trecho]** — evidência (arquivo e seção), consequência para a etapa e pergunta ou correção que resolve.

### Premissas em aberto

[Premissas que o texto deixa sem decisão; "nenhuma" se não houver.]

### Recomendação

`PRONTO` ou `BLOQUEADO` para [etapa], com os IDs dos bloqueadores. Liste as limitações da leitura, incluindo fontes que você não pôde abrir.
