# TechSpec — [funcionalidade]

- Estado: [rascunho | pronto | desatualizado]
- Revisão: [número]
- Atualizado em: [AAAA-MM-DD]
- PRD de origem: [prd.md](prd.md), revisão [número]
- Base arquitetural — [blueprint.md](blueprint.md), matriz e ADRs aplicáveis. [Em PRD legado sem blueprint, indique as fontes consultadas.]

## Contexto confirmado

[Referencie o blueprint e acrescente as evidências necessárias ao desenho, como módulos, versões efetivas, configuração e limitações.]

## Solução e decisões

[Abordagem, responsabilidades e fluxo. Vincule RF/RNF/CA e justifique a escolha com a matriz ou o ADR correspondente, quando aplicável. Indique compromissos e mitigações que precisam aparecer nas verificações.]

## Componentes e arquivos

- [Caminho existente ou proposto]: [responsabilidade, mudança e consumidores impactados].

[Um diagrama pequeno é opcional quando esclarecer o fluxo.]

## Contratos, dados e compatibilidade

[Somente quando aplicável: entradas/saídas, validação, erros, autorização, persistência e eventos. Referencie schema/OpenAPI versionado, operationId ou tipo; não duplique o contrato inteiro. Para contrato novo ainda não existente, indique destino e conteúdo proposto.]

[Considere migração, compatibilidade dos consumidores, transações, idempotência e falhas conforme o risco real. Não imponha campos nulos, envelope de erro ou padrões de outro projeto.]

## Verificação e rastreabilidade

| ID | CA | Cenário, dados e resultado esperado | Implementação incorreta reprovada | Nível, local e execução |
| --- | --- | --- | --- | --- |
| [TU-01 \| TI-01 \| TC-01 \| E2E-01 \| MAN-01] | [CA-*] | [precondições, ação e resultado observável] | [falha plausível que este caso reprova] | [menor nível suficiente, teste previsto, comando e diretório] |

[Todos os CA precisam de verificação; não é obrigatório utilizar todos os níveis. A coluna de implementação incorreta mostra que o caso distingue o comportamento exigido de um erro plausível; por exemplo, confirmar uma reserva de quatro prova só que havia ao menos quatro, enquanto rejeitar cinco e confirmar quatro prova o saldo exato. Registre dependências de ambiente abaixo da tabela. Verificações arquiteturais automatizadas usam `**ARQ-01** — [regra e decisão protegida]`. Para novo build, explicite comandos propostos e a tarefa que os disponibilizará.]

## Entrega e operação

[Sequência de construção, dependências, observabilidade, configuração e implantação/reversão quando a mudança exigir. Não adicione infraestrutura por padrão.]

## Riscos e pendências

[Impacto, mitigação, decisão necessária e etapa bloqueada, ou nenhuma pendência material.]

## Regras e skills aplicáveis

[Liste somente documentos pertinentes e decisões que afetam a solução. Registre desvios e justificativas; não use uma declaração genérica de leitura de todas as regras.]

## Alterações desta revisão

[Motivo/origem, decisões alteradas e impacto em tarefas, contratos e verificações.]
