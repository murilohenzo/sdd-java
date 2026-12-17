# Validação de especificação — [funcionalidade]

- Data: [AAAA-MM-DD]
- Etapa avaliada: [desenho | planejamento de tarefas | implementação]
- Escopo: [completo | parcial — IDs]
- Artefatos e revisões: [documentos lidos]
- Modo — [local | Elephant-Goldfish]. [Se a revisão independente foi solicitada, indique o isolamento, as fontes permitidas e o resultado da execução.]
- Checagem mecânica: [comando do checker e resultado, ou motivo de não execução]
- Veredito: [PRONTO | BLOQUEADO] para [etapa]

## Matriz por CA

| CA | Origem | Comportamento esperado | Verificação → tarefa | Implementação incorreta reprovada | Situação |
| --- | --- | --- | --- | --- | --- |
| CA-01 | RF-01 | Dado … quando … então … | TC-01 → 1.0 | [falha plausível que a verificação detecta] | [OK \| AMBÍGUO \| SEM COBERTURA \| VERIFICAÇÃO FRACA \| CONFLITO] |

[Uma linha por CA do escopo. Na etapa de desenho, a verificação pode estar `não exigida nesta etapa`. Em Elephant-Goldfish, use a matriz consolidada e acrescente a coluna `Comparação` (CONCORDA, LACUNA DA SPEC, ERRO DO REVISOR, INTENÇÃO DIVERGENTE).]

## Achados

- [ID, bloqueador/melhoria, arquivo/seção/ID afetado, evidência, consequência e correção sugerida].

[Declare ausência de achados se aplicável. Diferencie documento ainda não necessário de pré-requisito ausente.]

## Passagem independente

[Somente em Elephant-Goldfish; remova no modo local.]

- Gabarito do autor — [intenção por CA registrada antes da delegação, sem edição posterior].
- Saída bruta do revisor — [recomendação e matriz como recebidas, ou caminho do registro].
- Métricas — cobertura [N/M CA]; concordância [N/M]; achados válidos [bloqueadores/melhorias]; falsos positivos [N]; intenção divergente [N]; tempo e tokens [quando disponíveis].

## Cobertura e consistência

[Resultado do checker e do que foi conferido manualmente: requisitos sem aceite, CA sem verificação, verificações sem tarefa, IDs inválidos, dependências ausentes/cíclicas e conflitos de revisão.]

## Coerência arquitetural

[Revisão analisada pelo blueprint, fontes, qualidade da comparação ou motivo para dispensar a matriz, ADRs aplicáveis e aderência do desenho. Diferencie lacunas que afetam a etapa de decisões programadas para uma etapa posterior.]

## Decisões e próximos passos

[Pendente, responsável/fonte quando conhecido e trecho afetado. Registre correções realizadas somente se autorizadas.]

## Limites da análise

[Fontes ausentes e aspectos não verificáveis documentalmente. Este relatório não atesta execução nem aprovação humana.]
