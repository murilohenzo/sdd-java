---
name: validar-spec
description: Verifica ambiguidades, rastreabilidade e coerência entre PRD, blueprint, ADRs, TechSpec e tarefas, com matriz por CA e modo independente Elephant-Goldfish. Use ao liberar uma etapa do SDD ou revisar especificações alteradas.
---

# Validar especificação

## Entrada e leitura

Leia [o contrato SDD](../../rules/spec-driven-development.md) e [o template](references/TEMPLATE.md). Resolva a funcionalidade e a etapa que se quer liberar. Leia o PRD, o blueprint e os artefatos pertinentes em `tasks/prd-<slug>/`, além dos ADRs vinculados que afetem a etapa.

Para liberar o desenho, confira o PRD e o blueprint quando exigido. Para liberar o planejamento de tarefas, inclua a TechSpec. Para liberar a implementação, inclua também o plano e as tarefas.

No caminho leve, a única etapa é a implementação e a única especificação é o `spec.md`. Confira também se o motivo registrado resiste aos gatilhos do caminho completo. Entregue o resultado na resposta; salve `spec-review.md` somente quando o usuário pedir o relatório ou a revisão independente.

Use [o procedimento Elephant-Goldfish](references/elephant-goldfish.md) quando o usuário solicitar revisão independente ou uma convenção local autorizá-la. É especialmente útil quando uma interpretação errada afetaria contratos, dados, concorrência ou múltiplos módulos. Nesse modo, o revisor recebe [o prompt fixo](references/goldfish-prompt.md) e preenche a matriz por CA; o agente principal compara a reconstrução com a intenção registrada antes da passagem, confirma os achados e decide o veredito.

## Procedimento

1. Identifique revisões, fontes e decisões relevantes para a etapa. Se as revisões divergirem, verifique quais requisitos, restrições ou decisões mudaram e avalie os vínculos afetados.
2. Execute `python scripts/check_traceability.py tasks/prd-<slug>` quando o script estiver disponível. Cada erro é um achado de cobertura; não repita manualmente o que o script já conferiu. Sem o script, faça a mesma conferência pelos IDs.
3. Preencha a matriz por CA com uma linha para **cada** CA do escopo. Confira condições, ação ou evento, resultado observável e origem. Procure interpretações que produziriam aceites diferentes, metas sem fonte, suposições tratadas como fatos e conflitos com restrições ou exclusões.
4. Confira o blueprint exigido para a revisão do PRD. Verifique fontes do estado observado, fronteiras afetadas, critérios comuns da matriz de trade-offs ou justificativa para dispensá-la e avaliação da necessidade de ADR. Uma decisão proposta pode seguir para desenho se escopo, restrições e aceite estiverem claros.
5. Quando houver TechSpec, confira solução, ADRs vigentes e verificações de cada CA. Para cada verificação, descreva uma implementação incorreta plausível e confirme que ela seria reprovada. Uma verificação que aceita a implementação errada é `VERIFICAÇÃO FRACA` e bloqueia a liberação de tarefas. Para o perfil arquitetural adotado, verifique se o desenho explicita responsabilidades, direção das dependências e como serão verificados os limites relevantes.
6. Quando houver tarefas, percorra `RF/RNF → CA → verificação → tarefa` nos dois sentidos. Confira, além do resultado do checker, o propósito das entregas, a viabilidade das verificações e os critérios de conclusão.
7. Cite o ID ou trecho, a consequência para a etapa e a correção sugerida. Explique qual obrigação cada bloqueador impede. Registre melhorias e decisões previstas para etapas posteriores conforme o impacto. Faça a análise documental. Altere os artefatos analisados somente quando o pedido incluir correções.
8. Salve `spec-review.md` com `PRONTO` ou `BLOQUEADO` **para a etapa avaliada**. Após correções autorizadas, repita o checker e as checagens afetadas.

## Saída e conclusão

Informe etapa, escopo, veredito, lacunas e próximos passos. `PRONTO` exige matriz completa para o escopo, nenhum CA em `AMBÍGUO`, `SEM COBERTURA`, `VERIFICAÇÃO FRACA` ou `CONFLITO` que afete a etapa e checker sem erros, ou erros registrados como fora da etapa. Ausência de achados em análise documental não prova execução nem aprovação humana.
