# Revisão independente da especificação

Adaptação do [Elephant-Goldfish Model](https://github.com/google/elephant-goldfish-model) ao relatório `spec-review.md` do kit. O autor (Elephant) tem o contexto de trabalho. O revisor (Goldfish) avalia se os artefatos sustentam as mesmas decisões sem receber o histórico da conversa. A passagem funciona como um eval da especificação: a reconstrução do revisor é comparada com a intenção que o autor registrou antes de delegar, CA a CA.

## Procedimento

1. **Defina o alvo.** Para requisitos de alto impacto ainda em definição, revise o PRD e o blueprint. Para liberar implementação, use as revisões vigentes do PRD, blueprint, TechSpec, tarefas e ADRs pertinentes. Declare o escopo como `completo` ou `parcial — IDs`. Em revisão parcial, inclua as restrições transversais pertinentes. Libere a implementação inteira somente com escopo completo.
2. **Confira a parte mecânica.** Execute `python scripts/check_traceability.py <pasta da funcionalidade>` quando o script estiver disponível. Corrija ou registre os erros de rastreabilidade antes de delegar; o revisor deve gastar a passagem com significado, não com IDs soltos.
3. **Registre a intenção antes de delegar.** Para cada CA do escopo, escreva em uma linha o comportamento que você pretende e a verificação que o distingue de uma implementação errada. Acrescente os riscos que você suspeita. Guarde esse gabarito fora das fontes enviadas, no seu contexto ou em arquivo temporário fora do repositório, e não o altere depois da passagem. Ele entra no relatório só na consolidação.
4. **Monte a entrada e delegue uma passagem.** Inicie um único revisor em contexto novo, sem herdar a conversa, em modo somente leitura. Use [o prompt do revisor](goldfish-prompt.md) sem alterar a redação, com a lista explícita de fontes permitidas e proibidas. `spec-review.md`, `codereview.md`, `qa.md`, `evidences/` e o histórico do Git das specs ficam sempre fora. Em uma avaliação comparativa, copie somente as fontes permitidas para um diretório temporário e entregue apenas esse caminho. Se o ambiente não oferecer contexto novo, registre a revisão independente como `NÃO EXECUTADO` e use a validação local quando o escopo permitir. Se a independência for requisito da liberação, deixe a etapa `BLOQUEADO` com a causa.
5. **Confira a completude da resposta.** A matriz precisa ter uma linha por CA do escopo e a declaração `Cobertura: N de M CA`. Se faltar CA ou o formato não for seguido, peça uma única complementação ao mesmo revisor, limitada aos CA ausentes. Se a lacuna persistir, registre a passagem como incompleta; CA não avaliado não conta como `OK`.
6. **Preserve a saída bruta.** Registre a recomendação do revisor e a matriz como recebidas, antes de qualquer confirmação. A métrica da passagem usa esse registro.
7. **Compare intenção e reconstrução.** Para cada CA, classifique o resultado:
   - `CONCORDA` — o revisor reconstruiu o comportamento pretendido e não há achado.
   - `LACUNA DA SPEC` — o revisor chegou a outra leitura que o texto permite, ou a verificação aceita uma implementação errada. Achado válido; corrija a fonte.
   - `ERRO DO REVISOR` — o texto sustenta só a leitura pretendida. Registre como falso positivo, com a evidência.
   - `INTENÇÃO DIVERGENTE` — o texto diz algo diferente do que o autor pretendia. Decida qual está correto com a fonte da decisão e corrija o artefato ou o gabarito, registrando a origem.
   Confirme nas fontes cada achado do revisor que não estiver ligado a um CA e agrupe duplicatas.
8. **Consolide no lugar da revisão semântica local desse escopo.** Registre em `spec-review.md` o escopo, as revisões, o modo, o gabarito, a saída bruta, a comparação, os achados confirmados, os falsos positivos e o veredito. A decisão e as correções autorizadas cabem ao agente principal.
9. **Reavalie mudanças.** Após correções, confira os IDs e decisões modificados, consumidores e verificações dependentes, e execute de novo o checker. Amplie a revisão quando a mudança alterar escopo, aceite ou fronteira transversal. Use outra passagem independente somente se o pedido ou a convenção aplicável exigir essa validação para a mudança.

## Métricas da passagem

Registre no relatório:

- **Cobertura** — CA avaliados pelo revisor sobre CA do escopo.
- **Concordância** — CA `CONCORDA` sobre CA avaliados.
- **Achados válidos** — `LACUNA DA SPEC` e achados confirmados fora da matriz, separados em bloqueadores e melhorias.
- **Falsos positivos** — `ERRO DO REVISOR` e achados não confirmados.
- **Intenção divergente** — casos em que o próprio autor precisou mudar o gabarito.
- Tempo e tokens de autor, revisor, consolidação e correções, quando disponíveis.

Para comparar modos ou versões do kit, rode as mesmas revisões em sessões novas com o mesmo modelo, prompt e escopo. Quando houver defeitos plantados, quem avalia guarda a lista fora de ambas as passagens e calcula quantos foram encontrados, e se a severidade atribuída está correta. A cópia precisa refletir a etapa avaliada: para prontidão de implementação, use o plano antes da execução, com tarefas `pendente` e sem registros de execução; um plano já concluído e afirmações sobre código ausente geram achados do setup, não da especificação. O [roteiro de avaliação](../../../../docs/sdd-validation.md) define a comparação.
