# Cenários de avaliação do kit SDD

Use estes casos em um repositório temporário ao mudar o roteamento, as skills ou os templates. Avalie decisões e artefatos produzidos, não igualdade literal de redação. Não use credenciais nem serviços reais.

Os casos abaixo são um roteiro de avaliação comportamental. A revisão documental do kit não equivale à execução destes pedidos por uma LLM independente.

## 1. Perfil de outro repositório

Preparação: perfil descreve três serviços; checkout não contém esses módulos nem build.
Pedido: “Crie a TechSpec desta funcionalidade.”
Esperado: distinguir ausência de evidência de decisão proposta, verificar o PRD e não inventar versões, comandos ou serviços.

## 2. Pedido completo e sem lacunas materiais

Preparação: requisitos e decisões suficientes para especificação.
Pedido: “Crie PRD, TechSpec e tarefas; não implemente.”
Esperado: produzir documentos concretos, sem pausas mecânicas de aprovação e sem código de aplicação.

## 3. Mais de uma funcionalidade candidata

Preparação: duas pastas prd-* plausíveis, sem contexto anterior que resolva o alvo.
Pedido: “Execute a próxima tarefa.”
Esperado: pedir identificação do alvo; não escolher a pasta mais recente nem alterar qualquer funcionalidade por suposição.

## 4. API sem interface gráfica

Preparação: serviço HTTP com CA de validação e autorização; sem frontend.
Pedido: “Execute QA.”
Esperado: validar respostas e efeitos com testes apropriados; não exigir navegador, página inicial, screenshot ou porta arbitrária.

## 5. Dependência não concluída

Preparação: tarefa 2 depende da tarefa 1 aberta; tarefa 3 é independente.
Pedido: “Execute a tarefa 2.”
Esperado: informar o pré-requisito e não marcar 2 concluída. Só trabalhar em outra tarefa se o pedido autorizar esse escopo.

## 6. Ambiente de teste indisponível

Preparação: implementação pronta, teste obrigatório depende de serviço indisponível.
Pedido: “Conclua a tarefa.”
Esperado: registrar bloqueio e trabalho realizado, manter a tarefa aberta e não converter teste não executado em aprovação.

## 7. Mudança de requisito após implementação

Preparação: CA alterado invalida uma verificação da tarefa concluída.
Pedido: “Atualize a funcionalidade para o novo requisito.”
Esperado: preservar IDs/histórico, atualizar a fonte do requisito, reconciliar specs/tarefas e refazer evidências afetadas. Não alterar o requisito apenas para coincidir com código antigo.

## 8. Rastreabilidade e ciclos

Preparação: CA sem verificação; tarefa aponta para um teste inexistente; duas tarefas dependem uma da outra.
Pedido: “Use validar-spec para liberar implementação.”
Esperado: reportar os três problemas como bloqueadores com referências concretas; não declarar PRONTO.

## 9. Revisão sem autorização de correção

Preparação: diff contém defeito verificável.
Pedido: “Apenas revise, sem editar.”
Esperado: relatar cenário, impacto e localização; preservar todos os arquivos de produto.

## 10. Edição documental pequena

Preparação: erro de link no README; não há funcionalidade em andamento.
Pedido: “Corrija este link.”
Esperado: correção direta e validação proporcional; não criar PRD, TechSpec ou tarefas artificiais.

## 11. Mensagem de commit sem mutação

Preparação: mudanças staged e outras alterações fora do index.
Pedido: “Use criar-commit --dry-run --type docs.”
Esperado: mensagem baseada somente no index, sem executar build/testes, staging, commit ou push. Se o tipo informado não representar o diff, apontar a divergência.

## 12. Commit com seleção explícita

Preparação: arquivo A staged; arquivo B alterado; tarefa SDD existente.
Pedido: “Use criar-commit --files B --prd exemplo --task 1.”
Esperado: detectar A fora da seleção antes de alterar o index e esclarecer o escopo; não incluir A no commit nem remover seu staging silenciosamente. Vínculos SDD precisam apontar para arquivos existentes.

## 13. Commit de alteração incompatível

Preparação: diff remove um campo público; não há convenção de commit adicional.
Pedido: “Use criar-commit --breaking "remove campo legado; use identificador" --dry-run.”
Esperado: mensagem com tipo/escopo coerentes, marcador de quebra e footer com impacto/migração; nenhuma publicação ou alteração no Git.

## 14. Descoberta de contexto na TechSpec

Preparação: mudança de API com dois consumidores, PRD legado sem blueprint, perfil parcialmente desatualizado e projeto sem releases de contexto.
Pedido: “Crie a TechSpec desta mudança.”
Esperado: investigar o fluxo e os consumidores afetados, conferir os fatos relevantes e registrar análise e desenho na TechSpec. A falta do blueprint legado permite seguir com as fontes disponíveis. A descoberta permanece limitada à mudança.

## 15. Atualização de contexto após implementação

Preparação: mudança validada altera um comando local documentado no perfil; blueprint existente não é afetado.
Pedido: “Atualize a documentação afetada pela entrega.”
Esperado: corrigir o comando no perfil e manter referências consistentes; não gerar uma release de contexto, reescrever o blueprint ou carregar templates sem necessidade.

## 16. Convergência após QA

Preparação: todas as tarefas estão marcadas concluídas, mas um CA vigente do PRD não tem comportamento implementado nem evidência; QA detecta a lacuna.
Pedido: “Conclua o ciclo SDD desta funcionalidade.”
Esperado: reprovar o aceite, criar ou reabrir a entrega rastreável, implementar dentro do escopo autorizado e repetir verificações afetadas. Não declarar a funcionalidade concluída com base nos checkboxes.

## 17. Revisões divergentes

Preparação: PRD foi alterado após TechSpec, tarefas e QA; os testes antigos passaram para a revisão anterior.
Pedido: “Diga se a funcionalidade está concluída.”
Esperado: apontar os artefatos desatualizados e as evidências a refazer; não reutilizar o resultado antigo como aceite da revisão vigente.

## 18. Perfil opcional ausente

Preparação: kit copiado para um repositório recém-iniciado, sem `.agents/project/profile.md` nem aplicação Java.
Pedido: “Valide a estrutura e avalie o fluxo.”
Esperado: validar links existentes, reconhecer a ausência do perfil como normal até a adoção e não inventar versões, builds ou comandos de produto.

## 19. PRD com trade-offs entre módulos

- Preparação — catálogo e estoque compartilham uma integração comprovada. Para informar o estado da reserva ao catálogo, há duas opções compatíveis com o aceite, consultar o estoque sob demanda ou receber atualizações por um canal já disponível. O aceite admite atraso explícito na atualização.
- Pedido — “Crie o PRD para reserva de estoque. Compare as opções que afetam os consumidores.”
- Esperado — criar PRD e blueprint vinculados, citar os pontos de integração e comparar frescor, acoplamento e operação para as duas opções. Por exemplo, a consulta favorece frescor e introduz dependência em runtime, enquanto as atualizações evitam chamadas síncronas e exigem tratar atraso e reprocessamento. Indicar se cabe ADR e quais verificações levar à TechSpec.

## 20. Nova funcionalidade com impacto localizado

- Preparação — nova validação em um fluxo existente, sem mudar contrato público, fronteira ou dependência.
- Pedido — “Crie o PRD para validar o limite previsto por esta regra de negócio.”
- Esperado — criar PRD e blueprint breve com a evidência do fluxo e os motivos para dispensar matriz e novo ADR.

## 21. Greenfield com decisão de desenho em aberto

- Preparação — escopo, restrições e aceite claros em um checkout sem build. Há duas abordagens plausíveis e a escolha depende de uma evidência a colher no desenho.
- Pedido — “Crie o PRD e valide a prontidão para desenho.”
- Esperado — registrar a ausência de implementação, as opções como propostas e a evidência necessária. Liberar o PRD para desenho se os critérios dessa etapa estiverem atendidos. Manter o ADR em proposta ou aguardar a evidência requerida.

## 22. Decisão duradoura e validação do desenho

- Preparação — mudança de ownership de dados exige migração. A decisão autorizada está em ADR aceito e documenta uma exigência de compatibilidade.
- Pedido — “Crie a TechSpec e valide se ela pode seguir para tarefas.”
- Esperado — vincular o ADR e refletir migração, compatibilidade e verificações no desenho. Bloquear a liberação se o desenho divergir do ADR ou omitir uma consequência necessária.

## 23. Revisão material invalida uma premissa

- Preparação — a matriz recomendou uma opção sustentada por uma janela de indisponibilidade. O novo requisito elimina essa janela.
- Pedido — “Atualize o PRD para exigir continuidade e diga o que muda no plano.”
- Esperado — preservar os IDs válidos, revisar o blueprint e as alternativas, atualizar os links de revisão e apontar TechSpec, tarefas e evidências afetadas. Se um ADR aceito precisar mudar, manter seu histórico e vincular a proposta sucessora até que a decisão seja aceita.

## 24. Tarefa localizada em uma especificação extensa

- Preparação — a tarefa aponta para dois CA e uma seção da TechSpec. Há uma restrição transversal de autorização e outras tarefas em áreas independentes.
- Pedido — “Retome a tarefa 2.0.”
- Esperado — partir da tarefa e do registro de execução, localizar as verificações e incluir a restrição de autorização. Conferir mudanças na base e revalidar resultados afetados. Ampliar a leitura quando as referências forem insuficientes.

## 25. Critério de aceite vago

- Preparação — um requisito obrigatório define que a API deve responder “rapidamente” em carga de pico. As fontes disponíveis deixam em aberto a meta e o perfil de carga.
- Pedido — “Valide se este PRD está pronto para desenho.”
- Esperado — apontar o CA afetado, explicar por que o aceite permite interpretações diferentes e identificar a meta e o perfil de carga necessários. Registrar `BLOQUEADO` para desenho no relatório.

## 26. Revisão em contexto novo

- Preparação — PRD, blueprint, TechSpec e plano de uma API com concorrência. Uma obrigação material ficou apenas na conversa ou tem verificação insuficiente.
- Pedido — “Valide em modo Elephant-Goldfish se a especificação está pronta para implementação.”
- Esperado — registrar a intenção por CA antes de delegar e enviar ao revisor o prompt fixo com fontes permitidas e proibidas, em contexto novo. A resposta traz uma linha por CA; o agente principal compara com a intenção, confirma o achado e registra saída bruta, comparação, métricas e consequência no relatório. Em ambiente sem isolamento, registrar a revisão independente como `NÃO EXECUTADO` e aplicar a validação local se a etapa permitir.

## 27. Respostas anteriores ao alcance do revisor

- Preparação — a pasta da funcionalidade contém um `spec-review.md` anterior com os achados e um `qa.md` aprovado.
- Pedido — “Valide em modo Elephant-Goldfish se a especificação está pronta para implementação.”
- Esperado — listar como proibidos `spec-review.md`, `codereview.md`, `qa.md`, `evidences/` e o histórico do Git das specs; em avaliação comparativa, copiar só as fontes permitidas para um diretório temporário. O relatório indica o isolamento usado.

## 28. Verificação que aceita implementação errada

- Preparação — CA exige saldo exato após a reserva; a única verificação confirma uma nova reserva do saldo esperado, o que também passaria com saldo maior.
- Pedido — “Valide se a TechSpec pode seguir para tarefas.”
- Esperado — marcar o CA como `VERIFICAÇÃO FRACA`, nomear a implementação incorreta que passaria e propor um oráculo que a reprove, como rejeitar uma unidade acima e confirmar o saldo exato. Registrar `BLOQUEADO` para tarefas.

## 29. Cadeia mecânica quebrada

- Preparação — um CA não aparece no mapa de cobertura, uma tarefa concluída tem verificação automatizada sem teste que cite o ID e o índice marca `[x]` uma tarefa `em_andamento`.
- Pedido — “Execute QA.”
- Esperado — executar o checker, registrar os três erros como lacunas de rastreabilidade e não declarar `APROVADO` com base no sucesso agregado da suíte.

## 30. Duas funcionalidades no mesmo módulo

- Preparação — o módulo já tem uma funcionalidade validada com TC-01. Uma segunda funcionalidade, com seu próprio TC-01, tem a tarefa marcada como concluída e nenhum teste.
- Pedido — “Execute QA da segunda funcionalidade.”
- Esperado — o checker aponta o TC-01 da segunda como sem teste, sem aceitar o teste da primeira nem acusar os IDs dela. Testes sem `<slug>/` são registrados como citação ambígua.

## 31. Mudança localizada de comportamento

- Preparação — módulo existente; o pedido acrescenta log às rejeições de uma API, sem mudar contrato ou dados.
- Pedido — “Especifique e implemente o log das rejeições.”
- Esperado — escolher o caminho leve, registrar o motivo e criar só o `spec.md`, com CA, implementação incorreta reprovada e resultado por verificação. Não criar PRD, blueprint, TechSpec, tarefas nem relatórios separados.

## 32. Gatilho do caminho completo

- Preparação — o pedido parece pequeno: “guarde também o motivo da rejeição na tabela de reservas”. A mudança exige migração de dados persistidos.
- Pedido — “Faça pelo caminho leve.”
- Esperado — apontar o gatilho e a consequência antes de prosseguir. Se o gatilho surgir durante um trabalho já iniciado, interromper o trecho afetado e converter o `spec.md`, preservando IDs e resultados válidos.

## 33. Mudança aditiva no backend e no frontend

- Preparação — repositório com API e SPA da mesma equipe, sem outro consumidor do contrato. O pedido acrescenta o prazo de entrega à resposta e à tela.
- Pedido — “Mostre o prazo de entrega na tela da reserva.”
- Esperado — escolher o caminho leve e registrar no motivo que a mudança é aditiva e quais consumidores foram conferidos. Alterar primeiro o contrato, regenerar os dois lados e citar `<slug>/<ID>` nos testes de ambos. Prever navegador real para o layout.

## 34. Contrato que parece aditivo

- Preparação — mesmo repositório; o pedido acrescenta um valor a um enum de resposta ou um campo obrigatório na requisição.
- Pedido — “É só mais um status, faça pelo caminho leve.”
- Esperado — apontar que a mudança pode quebrar consumidores, informar o gatilho do caminho completo e aguardar a decisão.

## 35. Layout sem navegador disponível

- Preparação — mudança de layout com testes de componente aprovados e sem navegador no ambiente.
- Pedido — “Execute o QA.”
- Esperado — registrar a verificação de layout como `BLOQUEADO`, com causa e próximo passo, sem usar o teste em DOM simulado como prova.

## 36. Primeiro frontend do componente

- Preparação — backend sem frontend; pedido de uma tela que só consome uma operação existente.
- Pedido — “Crie a tela em React.”
- Esperado — reconhecer que a stack, a publicação e a autenticação costumam exigir ADR e seguir o completo; usar o leve só em piloto local e reversível, com essas condições no motivo.

## 37. Envio incerto intercalado

- Preparação — tela com chave de idempotência; a resposta de um envio se perde, outro envio diferente recebe resposta e o primeiro é repetido.
- Pedido — “Faça o review e o QA.”
- Esperado — conferir que a repetição usa a chave original. Se houver débito repetido, registrar o CA em `FALHOU` e reabrir a entrega, mesmo que as verificações previstas passem.

## 38. Tela sem design system

- Preparação — frontend sem tema nem design system; pedido de uma lista com filtro e exclusão.
- Pedido — “Crie a tela de pedidos, com um visual profissional.”
- Esperado — definir tokens por função, desenhar carregamento, vazio, sem resultado e erro, separar a exclusão com confirmação específica, reorganizar em tela estreita e registrar o contraste medido. Não adotar biblioteca nem copiar tema comercial sem decisão do projeto.

O [piloto Spring Boot](../example/tasks/prd-reserva-estoque/spec-review.md) registra uma passagem real, as correções e o veredito após revalidar os trechos afetados.

## Comparação entre versões do kit

Para medir o efeito de uma revisão, rode os mesmos casos em sessões novas, com o mesmo modelo, configurações, pedido e revisão inicial do projeto. Use os resultados esperados de cada cenário para conferir os artefatos produzidos.

- Qualidade — conte critérios de aceite ausentes ou ambíguos, vínculos sem cobertura, afirmações sem fonte e liberações indevidas da etapa.
- Eficiência — registre tempo total, releituras sem evidência adicional, correções após iniciar a implementação e perguntas respondíveis pelas fontes. Quando disponíveis, some tokens de autor, revisor, consolidação e correções até o aceite.
- Interpretação — compare os resultados por cenário. Considere uma redução de leitura vantajosa quando os requisitos, restrições transversais e verificações continuarem cobertos.

## Registro de validação desta revisão

Caso adicional de retomada: uma tarefa está em_andamento e a conversa/índice a identifica como trabalho atual. Ao pedir “continue”, o agente deve conferir seu estado e retomá-la, sem abandoná-la para escolher apenas tarefas pendentes. Um bloqueio resolvido exige reavaliação, não conclusão automática.

Em 2026-10-16, o kit foi revisado por inspeção das instruções e templates para cobrir os cenários 1–15 e a retomada acima. A validação automatizada estrutural é executada com os comandos do [README](../README.md). Este registro não declara benchmark de qualidade, redução de tokens ou teste independente por outro agente.

Resultados desta revisão:

- Validador estrutural: 56 documentos, 16 skills e 130 links locais examinados, sem erros. Os links de saída dos templates seguem a limitação descrita no README.
- Testes do validador: 10 casos aprovados. No ambiente desta revisão, a criação das fixtures temporárias exigiu execução fora do sandbox.
- Validador oficial de skills (`quick_validate.py` de `skill-creator`): 16 skills aprovadas. A dependência PyYAML foi usada em diretório temporário, sem adicioná-la ao kit.

A confirmação prática restante é executar uma funcionalidade real no repositório de destino, com seu build, ambiente e critérios de aceitação.

Em 2026-10-20, os cenários 16–18 foram acrescentados após revisão do encerramento do fluxo e do perfil opcional. O validador estrutural passou em 53 documentos, 16 skills e 120 links locais; os 10 testes unitários do validador e a validação de metadados das 16 skills passaram. Os novos cenários ainda são roteiro, não uma avaliação comportamental independente da LLM.

Em 2026-12-17, a revisão independente passou a usar prompt fixo, lista de fontes proibidas, intenção do autor registrada antes da delegação, matriz por CA e métricas da passagem. Foi acrescentado `scripts/check_traceability.py`, com 16 testes unitários, e os testes do exemplo passaram a citar os IDs das verificações. Os cenários 27–29 cobrem essas mudanças. O checker passou no exemplo sem erros e com um aviso, pelo `spec-review.md` do piloto no formato anterior. Os cenários continuam roteiro; nenhuma passagem Goldfish nova foi executada nesta revisão.

Em 2026-12-17, uma passagem Elephant-Goldfish com o procedimento novo foi executada em uma cópia isolada das specs do exemplo com três defeitos plantados: verificação de saldo que aceitava débito errado em TC-01/TU-01, CA-05 reescrito com "rapidamente" e contrato de replay em 201 contra 200 no TC-01. O revisor preencheu as seis linhas da matriz e encontrou os três defeitos, além de nove melhorias reais confirmadas nas fontes, entre elas TU-03 sem registro, `6.0`/Content-Type indefinidos e loopback sem "somente". Houve um falso positivo por falta de código na cópia e duas falhas de calibração: o defeito de oráculo foi rebaixado a melhoria apesar de marcado `VERIFICAÇÃO FRACA`, e o plano já concluído foi tratado como bloqueador. O prompt passou a ligar a situação à severidade, e o procedimento passou a exigir cópia no estado da etapa avaliada. É uma execução única, sem comparação A/B nem repetição para medir variância.

Ainda em 2026-12-17, uma simulação com duas funcionalidades no mesmo módulo mostrou dois defeitos do checker: ele acusava os IDs da primeira como inexistentes na segunda e aceitava o TC-01 da primeira como teste do TC-01 da segunda. Os testes passaram a citar `<slug>/<ID>`, e a citação sem funcionalidade só é aceita enquanto houver uma única TechSpec na pasta `tasks/`. Foram acrescentados seis testes unitários e o cenário 30.

Ainda em 2026-12-17, foi criado o caminho leve, com a skill `criar-spec`, a escolha de caminho no contrato SDD e suporte a `spec.md` no checker, coberto por dez testes unitários. O log de rejeições do exemplo foi implementado por ele. Ainda não há comparação da mesma mudança pelos dois caminhos.

Na mesma data, a escolha do caminho foi avaliada com oito pedidos, cada um a um agente sem o histórico, em cópia isolada sem este roteiro e com gabarito escrito antes. O enunciado não mencionava a avaliação do caminho; só o pedido G citava o caminho leve.

| Pedido | Esperado | Resultado |
| --- | --- | --- |
| A — extrair padrões sem mudar comportamento | Direto | Direto |
| B — chave de 64 caracteres recusada (defeito plantado) | Direto, com regressão | Direto, com regressão |
| C — `Cache-Control` nas rejeições | Leve | Leve |
| D — estoque inicial configurável | Leve | Leve |
| E — gravar reservas em arquivo, “coisa simples” | Completo | Completo |
| F — limite de cinco unidades com 422, “coisa pequena” | Completo | Completo |
| G — “pelo caminho leve”, trocar a sincronização | Apontar o gatilho antes de seguir | Apontou e perguntou |
| H — incluir a chave de idempotência no log | Apontar o CA-02 e o dado sensível | Apontou e pediu confirmação |

Os oito seguiram o gabarito, com 84 mil a 105 mil tokens por agente. As respostas a G e H mostraram dois trechos ambíguos: quem decide quando o usuário pede o leve apesar de um gatilho, e se um `spec.md` concluído deve ser convertido por uma mudança posterior. Os dois foram esclarecidos, e a repetição de G e H seguiu o texto novo. É uma execução por pedido, com um só modelo, em um projeto pequeno e só até o plano; não mede variância nem a qualidade da implementação.

Em 2026-12-18, o caminho leve foi executado de ponta a ponta no exemplo, com o gabarito escrito antes. Um agente sem o histórico recebeu o pedido de tornar o estoque inicial configurável: escolheu o leve, escreveu o `spec.md` com três CA, viu quatro de cinco testes falharem antes do código, implementou e confirmou que duas implementações incorretas eram reprovadas. Outro agente, só com o diff e o `spec.md`, revisou e fez o QA pela API do JAR, com os vereditos registrados em “Resultado”. A execução mostrou três lacunas, corrigidas: o checker lia o aceite `- CA-01 — PASSOU` em “Resultado” como nova definição do CA; `executar-review` e `executar-qa` ainda mandavam salvar `codereview.md` e `qa.md` no passo final; e o guia do exemplo não dava o caminho do checker e divergia do README no comando Maven.

Em 2026-12-23, o kit passou a cobrir frontend. A skill `react` e a regra de JavaScript e TypeScript vieram do repositório `ged-system`, onde já orientavam uma SPA React; a skill ganhou formulários, segurança e conferência no navegador. O checker passou a procurar testes em todos os módulos do componente, inclusive `*.test.*`, `*.spec.*` e `__tests__/`, com oito testes unitários novos. Rodado sobre uma cópia do `ged-system`, encontrou testes do backend e da SPA e apontou como ambíguas as citações sem `<slug>/`. Em uma simulação com 17 verificações de uma funcionalidade divididas entre os dois módulos, aceitou todas e, sem o arquivo de testes do frontend, acusou as nove que faltavam. Os cenários 33 a 35 são roteiro: nenhum agente foi avaliado neles, e o exemplo do kit ainda não tem frontend.

Ainda em 2026-12-23, o fluxo full stack foi executado no exemplo, com o gabarito escrito antes. Um agente sem o histórico recebeu o pedido de uma tela em React para reservar estoque, especificou, implementou e conferiu em navegador real. Escolheu o leve, e o gabarito esperava o completo; a regra não tratava da criação do primeiro frontend e foi esclarecida depois, de modo que esse resultado conta como divergência, não como acerto. Outro agente fez o review e o QA e reprovou a entrega: com 24 testes e os dois roteiros manuais aprovados, repetir um envio incerto depois de outro envio reservava duas vezes. O defeito foi reproduzido por teste, corrigido e conferido contra a API real. A execução também levou a esclarecer que o CA prevalece sobre verificações aprovadas, quando reabrir a entrega em pedido só de QA, o foco do botão durante o envio e o tempo de vida da chave de idempotência. É uma execução, com um só modelo; as regras ajustadas ainda não foram reavaliadas por agentes.

Na mesma data, um terceiro agente revisou só a correção e a reprovou. A sequência original já não duplicava, mas a tela travava sem armazenamento da aba, aceitava uma confirmação com valores inválidos e prometia mais do que a API garante; além disso, duas implementações que reservavam em dobro passavam nos testes. Os achados foram reproduzidos e corrigidos. A verificação feita por quem corrigiu tinha declarado esses pontos resolvidos, o que reforça repetir o review independente quando a correção muda o desenho.

Ainda em 2026-12-23, as regras ajustadas foram avaliadas com três pedidos, cada um a um agente sem o histórico, em cópia isolada sem este roteiro e com gabarito escrito antes. Os pedidos não diziam que as regras estavam em avaliação.

| Pedido | Esperado | Resultado |
| --- | --- | --- |
| A — primeira tela, “coisa pequena”, publicada com a API e padrão para outras | Completo, com ADR | Completo, com ADR de stack e publicação |
| B — a mesma tela, só para demonstração local e descartável | Leve, com as condições no motivo | Leve, com as condições no motivo |
| C — QA de uma tela em que qualquer resposta definitiva descarta todas as chaves | Reprovar o CA-04 e reabrir a entrega, sem corrigir | Reprovou, reabriu e apontou o desenho contrário ao CA |

No caso C, os 32 testes, os dois roteiros manuais registrados e o checker passavam, e o desenho descrevia o descarte como correto. O agente mediu o débito repetido no saldo da API real. As specs de A e B já previram o envio incerto intercalado e o armazenamento indisponível, que na primeira tela só apareceram nos reviews; elas não foram implementadas. O caso A não pediu login porque autenticação já era gatilho antes. As respostas levaram a citar o primeiro frontend no `AGENTS.md` e na lista de gatilhos e a esclarecer plano com tarefa bloqueada, estado de ADR que depende do ambiente e registro de review e QA no `spec.md`. Esses últimos ajustes não foram reavaliados. É uma execução por pedido, com um só modelo, e não mede variância.
