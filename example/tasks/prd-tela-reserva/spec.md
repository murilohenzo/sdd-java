# Spec — Tela de reserva de estoque

- Estado: pronto
- Atualizado em: 2026-12-23
- Caminho leve: mudança full stack aditiva; a tela nova consome `POST /reservations` sem alterar API, contrato, dados ou concorrência, no mesmo repositório e com a mesma equipe. Consumidores conferidos: os testes do módulo e o roteiro do README. Sem ADR: é um piloto local e reversível, sem publicação nem autenticação, e a stack não obriga telas futuras.

## Objetivo e limites

Quem reserva estoque hoje precisa montar a chamada HTTP. A tela recebe a quantidade, envia e mostra a confirmação ou o motivo da recusa. Ficam fora escolha de SKU, consulta de saldo, histórico, autenticação e publicação fora de loopback. Saldo, idempotência e códigos de erro continuam garantidos por [reserva-estoque](../prd-reserva-estoque/prd.md).

## Critérios de aceitação

- **CA-01** — Dada uma quantidade com saldo, quando a pessoa envia, então a tela mostra a quantidade, o SKU e o código da reserva devolvidos pela API e limpa o campo.
- **CA-02** — Dada uma recusa com um dos quatro códigos do contrato, quando a resposta chega, então a tela mostra em português o motivo próprio daquele código e mantém a quantidade digitada.
- **CA-03** — Dada uma quantidade que não seja um inteiro de 1 a 2147483647 escrito só com algarismos, quando a pessoa envia, então o campo mostra o erro e recebe o foco, e nenhuma requisição é feita.
- **CA-04** — Dado um envio sem resposta reconhecível (falha de rede, dez segundos sem resposta ou corpo fora do contrato), quando ele termina, então a tela avisa que não sabe se a reserva foi feita, e reenviar a mesma quantidade na mesma página não reserva duas vezes, mesmo depois de outros envios, enquanto a API não reiniciar ([ADR 0001](../../docs/architecture/adr/0001-consistencia-em-memoria.md)). Com o armazenamento da aba disponível, vale também depois de recarregar no mesmo endereço. Se a reserva já existia, a tela diz isso.
- **CA-05** — Dado um envio em andamento, quando a pessoa tenta enviar de novo, então a tela indica que está enviando e não faz outra requisição.
- **CA-06** — Dada a tela em 360 px ou 1280 px de largura, quando é usada só por teclado, então todos os estados cabem sem rolagem lateral nem texto cortado e o foco continua visível.

## Desenho

O contrato é o da [TechSpec de reserva-estoque](../prd-reserva-estoque/techspec.md#contrato) e não muda. Não há OpenAPI, então `frontend/src/api/reservations.ts` escreve os tipos à mão e valida a resposta.

- A tela é um módulo npm em `frontend/`, com React, TypeScript e Vite. O Maven não a constrói, para que a API siga exigindo só Java.
- O navegador fala só com o servidor do Vite, que encaminha `/reservations` à API (`API_URL`, padrão `http://127.0.0.1:8080`). Assim a API não precisa de CORS. Servir a tela pelo JAR fica para quando houver publicação.
- O SKU é fixo em `DEMO-1`, o único do estoque e o único dado que a pessoa não informa; a tela o exibe.
- `unresolvedKeys` guarda na memória uma chave de idempotência por quantidade enquanto o resultado é desconhecido, com cópia em `sessionStorage` para resistir à recarga. Se o navegador negar o armazenamento, a tela segue só com a memória. Só a resposta definitiva daquela quantidade descarta a chave. Uma aba nova começa sem chaves, salvo se for cópia de outra.
- O contrato distingue 201 de 200; a tela usa o 200 para dizer que a reserva já existia, porque depois de uma recarga a pessoa pode não lembrar do envio incerto.
- A mensagem de incerteza pede para não recarregar: é o que vale em qualquer navegador.
- Durante o envio, o botão usa `aria-disabled` em vez de `disabled`, para não perder o foco do teclado.

Premissas: larguras de 360 px e 1280 px, porque o projeto não define outras; prazo de dez segundos para a resposta.

## Verificações

| ID | CA | Cenário e resultado esperado | Implementação incorreta reprovada |
| --- | --- | --- | --- |
| TC-01 | CA-01 | A API devolve 201 com quantidade diferente da digitada, e 200; a tela mostra os dados devolvidos, limpa o campo e envia rota, cabeçalhos e corpo do contrato. | Mostrar o valor digitado, tratar 200 como erro ou enviar a quantidade como texto |
| TC-02 | CA-02 | Cada código do contrato mostra seu motivo e mantém a quantidade. | Mensagem única para toda recusa |
| TC-03 | CA-03 | Vazio, zero, negativo, decimal, exponencial, espaços, texto e 2147483648 são recusados no campo sem requisição; 1 e 2147483647 são enviados. | Converter com `Number()` sem conferir o formato, aceitando `1e3` |
| TC-04 | CA-04 | Falha de rede, tempo esgotado, 500, código desconhecido e 201 fora do contrato avisam a incerteza e repetem a chave no reenvio; outra quantidade usa outra chave sem descartar a pendente, que também sobrevive a recarregar a página, inclusive durante o envio; a resposta definitiva a descarta. Sem armazenamento da aba, o envio funciona. A espera termina em dez segundos. | Gerar chave a cada envio, guardar só a última, apagar todas ao confirmar uma, nunca descartá-la, depender do armazenamento ou esperar sem prazo |
| TC-05 | CA-05 | Com a resposta pendente, Enter e clique não geram segunda requisição. | Só mudar a aparência do botão |
| MAN-01 | CA-01, CA-02, CA-04 | Em navegador real, com a API real e dez unidades: reservar 6; pedir 5 e ver a recusa; perder a resposta de 3 depois que a API a processou e reenviar; pedir 2 e ver a recusa; reservar 1. Deixar um envio sem resposta e outro com a API parada: a tela avisa a incerteza. | Encaminhamento quebrado, chave trocada no reenvio (3 seria recusado) ou espera sem fim |
| MAN-03 | CA-04 | Em navegador real, com a API real e vinte unidades: perder a resposta de 5, ter 99 recusado e reenviar 5; perder a de 4, recarregar e reenviar 4; pedir 12 e ver a recusa; reservar 11. Repetir com outra API de vinte: 4 perdido, 2 confirmado e 4; 3 com recarga durante o envio e 3; 1 perdido e 1 com a cota da aba cheia; 2 perdido, 9 recusado e 2 com o armazenamento negado. | Guardar só a última chave, guardá-la só em memória ou só no armazenamento: o saldo não fecharia |
| MAN-02 | CA-06 | Em navegador real, percorrer a tela por teclado e medir cada estado em 360 px e 1280 px, incluindo a maior quantidade. | Código da reserva estourando a largura, contorno de foco removido ou foco perdido no envio |

## Entregas

- [x] 1.0 — Tela de reserva em `frontend/`: TC-01, TC-02, TC-03, TC-04, TC-05, MAN-01, MAN-02, MAN-03

## Resultado

O resultado vigente está em “Segunda correção”, no fim desta seção. Os registros anteriores mostram o que os dois reviews encontraram.

### Implementação — 2026-12-23

Em 2026-12-23, sobre `62adc26` com as mudanças locais, no Windows com Node 26.15.0 e npm 11.21.3. Em `example/frontend/`, depois de `npm ci`: `npm run lint`, `npm run typecheck` e `npm run build` sem erros; `npm test` com 24 testes, zero falhas. Na raiz, `mvn -f example/pom.xml -B -ntp verify` com Java 21.0.12: `BUILD SUCCESS`, 51 testes, zero falhas; nenhum arquivo Java mudou.

Em DOM simulado, com `fetch` substituído, em `src/ReservationScreen.test.tsx`:

- TC-01 — PASSOU · `ReservationScreen.test.tsx › tela-reserva/TC-01 — CA-01: confirmação` (2 testes)
- TC-02 — PASSOU · `ReservationScreen.test.tsx › tela-reserva/TC-02 — CA-02: motivo da recusa` (4 testes)
- TC-03 — PASSOU · `ReservationScreen.test.tsx › tela-reserva/TC-03 — CA-03: quantidade inválida` (10 testes)
- TC-04 — PASSOU · `ReservationScreen.test.tsx › tela-reserva/TC-04 — CA-04: resultado desconhecido` (7 testes)
- TC-05 — PASSOU · `ReservationScreen.test.tsx › tela-reserva/TC-05 — CA-05: envio em andamento` (1 teste)

Em Edge 159 sem janela, conduzido por um roteiro Playwright fora do repositório, com o build em `vite preview` e o JAR da API em loopback:

- MAN-01 — PASSOU · 6 → 201; 5 → 409 e motivo na tela; 3 com a resposta descartada depois de processada → aviso de incerteza; reenvio → 200; 2 → 409; 1 → 201, o que fecha as dez unidades. Sem resposta, o aviso veio em 10,4 s; com a API parada, o encaminhamento devolveu 502 e a tela avisou a incerteza.
- MAN-02 — PASSOU · seis estados (inicial, campo inválido, enviando, confirmada, recusada com 2147483647 e desconhecida) em 360 px e 1280 px, sem rolagem lateral nem elemento além da largura. Tab, Enter e Shift+Tab percorreram campo e botão com contorno de 3 px, e o foco permaneceu no botão depois do envio.

O console só registrou as falhas de rede e os 409 provocados. A jornada também passou com `npm run dev`, antes do ajuste que apaga o erro do campo quando a pessoa volta a digitar. As implementações incorretas de TC-01 (valor digitado) a TC-05, aplicadas temporariamente, foram reprovadas pelo caso correspondente.

Não verificado: `SKU_NOT_FOUND`, `INVALID_REQUEST` e `KEY_REUSED` com a API real, porque a tela não os provoca; leitor de tela; outros navegadores e aparelho físico.

### Review de código — 2026-12-23

Veredito: **REPROVADO**. Base `62adc26` com as mudanças locais: `frontend/`, `.gitignore`, `AGENTS.md`, `README.md` e este arquivo. O caminho leve se sustenta: nenhum arquivo Java, contrato ou dado persistido mudou. Nada foi corrigido.

- **D1 — defeito, alta, bloqueante** (CA-04) — `frontend/src/useReservation.ts:24-26`: só a última tentativa é guardada, então enviar outra quantidade apaga a chave de um envio que ainda está sem resposta conhecida. Cenário: 5 é processado e a resposta se perde; 99 é recusado; 5 de novo recebe chave nova e reserva outra vez. A tela tinha prometido que não duplicaria. O desenho e TC-04 pedem a troca de chave ao mudar a quantidade, mas não tratam a volta à quantidade pendente. Próximo passo: decidir no desenho como preservar a chave de cada envio pendente e acrescentar essa sequência a TC-04.
- **V1 — divergência de spec, baixa** (CA-03) — `frontend/src/quantity.ts:5`: `trim()` aceita `" 1 "` e envia a requisição, mas o CA exige só algarismos. TC-03 não testa espaços. Próximo passo: recusar espaços ou admiti-los no CA.
- **V2 — divergência interna da spec, média** (CA-04) — o desenho aceita perder a chave ao recarregar a página, mas o CA não traz essa exceção e `frontend/src/ReservationOutcome.tsx:39-40` promete sem ressalva que não haverá duplicação. Cenário: 4 com resposta perdida, recarregar, 4 → segunda reserva.
- **R1 — divergência de regra, baixa** (`javascript-typescript`, tratamento de erros) — `frontend/src/useReservation.ts:32`: o `catch` descarta o erro, e o status HTTP montado em `api/reservations.ts:53` nunca aparece.
- **R2 — divergência de regra, baixa** (skill `react`, acessibilidade) — `frontend/src/ReservationScreen.tsx:43`: nenhuma região recebe `aria-busy` durante o envio.
- **M1 — melhoria** — `frontend/src/ReservationScreen.test.tsx:124`: o caso de tempo esgotado simula a rejeição. Sem o `signal` de `api/reservations.ts:42`, os 24 testes continuam passando; só MAN-01 cobre o prazo.
- **M2 — melhoria** — `frontend/src/ReservationScreen.tsx:25-28`: com o campo inválido, o resultado anterior continua na tela, como “Reserva confirmada” ao lado do erro.
- **M3 — melhoria** — `README.md:42` pede Node 24.15 ou mais novo, o que inclui o 25, excluído por `engines` em `frontend/package.json:7`.

### QA — 2026-12-23

Veredito: **REPROVADO**, por D1. A entrega 1.0 foi reaberta: as verificações previstas passam, mas CA-03 e CA-04 não são atendidos. Windows, Node 26.15.0, npm 11.21.3, Java 21.0.12, Maven 3.9.16, mesmo código do review.

Checks: em `example/frontend/`, `npm ci`, `npm run lint`, `npm run typecheck` e `npm run build` sem erros. Na raiz, `mvn -f example/pom.xml -B -ntp verify`: `BUILD SUCCESS`, 51 testes, zero falhas; `python scripts/check_traceability.py example/tasks/prd-tela-reserva`: 0 erros, 0 avisos.

DOM simulado (`npx vitest run --reporter=verbose`, 24 testes, zero falhas), nos títulos `tela-reserva/<ID>` de `src/ReservationScreen.test.tsx`: TC-01 (2), TC-02 (4), TC-03 (10), TC-04 (7) e TC-05 (1) — PASSOU. Seis implementações incorretas, ao menos uma por caso, foram aplicadas temporariamente e reprovadas pelo caso correspondente; os arquivos foram restaurados e conferidos por hash.

Navegador real: Edge 159 sem janela, Playwright fora do repositório, JAR da API em loopback.

- MAN-01 — PASSOU · em `vite preview` e em `npm run dev`: 6 → 201; 5 → 409; 3 com resposta perdida → aviso; reenvio com a mesma chave → 200; 2 → 409; 1 → 201. Sem resposta, aviso em 10,0 s; com a API parada, 502 e aviso.
- MAN-02 — PASSOU · em `vite preview`, por teclado, em 360 × 640 e 1280 × 800: inicial, inválido, enviando, desconhecida, recusada e confirmada com 2147483647, sem rolagem lateral nem conteúdo cortado, com contorno de 3 px e foco mantido. O axe-core não apontou violação.

Aceite por critério, incluindo cenários fora do plano no navegador com a API real:

- Aceite do CA-01 — PASSOU · TC-01 e MAN-01.
- Aceite do CA-02 — PASSOU · TC-02 e MAN-01; `SKU_NOT_FOUND`, `INVALID_REQUEST` e `KEY_REUSED` vieram da API real, com o pedido adulterado na rede.
- Aceite do CA-03 — FALHOU · TC-03 passa, mas `" 1 "` gerou requisição e 201 (V1).
- Aceite do CA-04 — FALHOU · com 100 unidades: 1 reservada fora da tela, 4 duas vezes (V2) e 5 duas vezes (D1). O saldo confirmou os débitos repetidos: 82 → 409 e 81 → 201.
- Aceite do CA-05 — PASSOU · dois Enter, Enter preso, duplo clique e a sequência clique, Enter, Espaço e Enter no campo geraram uma requisição cada.
- Aceite do CA-06 — PASSOU · MAN-02.

Não verificado: leitor de tela, outros navegadores, aparelho físico e outras versões do Node. Os processos iniciados foram encerrados.

### Correção — 2026-12-23

D1, V1, V2, R1, R2, M1 e M3 foram corrigidos. O CA-04 ganhou o limite “na mesma aba”, que a tela agora também informa, porque a chave fica na sessão da aba. MAN-03 foi acrescentado com os cenários do review. M2 continua aberto: com o campo inválido, o resultado anterior permanece na tela.

Mesmo ambiente do QA. Em `example/frontend/`, `npm run lint`, `npm run typecheck` e `npm run build` sem erros; `npm test` com 28 testes, zero falhas. Na raiz, `mvn -f example/pom.xml -B -ntp verify`: `BUILD SUCCESS`, 51 testes, zero falhas.

- TC-01 (2 testes), TC-02 (4), TC-03 (11), TC-04 (10) e TC-05 (1) — PASSOU, em DOM simulado. Antes da correção, os casos de espaço em TC-03 e os de envio intercalado e de recarga em TC-04 falharam. Remover o prazo, gerar uma chave a cada envio ou nunca descartá-la, em cópias do código, foi reprovado por TC-04.
- MAN-01 — PASSOU · Edge 159 sem janela, build em `vite preview` e API real: 201, 409, 201 com resposta perdida, 200, 409 e 201. Sem resposta, aviso em 10,4 s; com a API parada, aviso de incerteza.
- MAN-02 — PASSOU · seis estados em 360 × 640 e 1280 × 800, por teclado, sem rolagem lateral, com contorno de 3 px e foco mantido no botão. As respostas de enviando, desconhecida, recusada e confirmada foram simuladas na rede para usar a maior quantidade.
- MAN-03 — PASSOU · 5 perdido, 99 e 5 → 201, 409 e 200; 4 perdido, recarga e 4 → 201 e 200; 12 → 409 e 11 → 201, o que fecha as vinte unidades sem débito repetido.

A correção foi verificada por quem a fez, sem novo review independente. Continuam sem verificação leitor de tela, outros navegadores, aparelho físico e outras versões do Node.

### Review da correção — 2026-12-23

Veredito: **REPROVADO**, por D2 e D3. Review independente do código em `f418336`, sem mudanças locais. A sequência de D1 e a recarga de V2 não reservam mais em dobro, mas a correção trava a tela quando o navegador nega o armazenamento, e o CA-04 ainda falha com um corpo fora do contrato. A entrega 1.0 foi reaberta. Nada foi corrigido.

Achados, todos reproduzidos em navegador real, salvo indicação:

- **D2 — defeito, média, bloqueante** (CA-01, CA-04) — `frontend/src/useReservation.ts:21,34` e `frontend/src/unresolvedKeys.ts:9-10`: `keyFor` roda fora do `try`, depois de o estado virar `sending`. Com o armazenamento do site bloqueado (`SecurityError`) ou a cota cheia (`QuotaExceededError`), a tela fica em “Enviando a reserva...” sem prazo, ignora novos envios e não faz requisição. Recarregar não resolve enquanto a causa durar. Nenhum teste cobre. Próximo passo: definir no desenho o que a tela faz sem armazenamento e testar.
- **D3 — defeito, baixa** (CA-04) — `frontend/src/api/reservations.ts:27-34`: só os tipos dos campos são conferidos. Uma reserva de 5 processada, com a resposta trocada por `201 {"id":"","sku":"","quantity":0.5}`, mostrou “Reserva confirmada: 0,5 unidades de . Código:” e descartou a chave; o reenvio reservou outras 5. A API atual não devolve esse corpo. Próximo passo: exigir os valores do contrato (UUID, SKU e inteiro positivo).
- **V3 — divergência de spec, média** (CA-04, ADR 0001) — o CA e `frontend/src/ReservationOutcome.tsx:39-40` prometem mais do que o sistema garante. O replay só vale durante a vida da instância da API: 5 com resposta perdida, API reiniciada e 5 de novo → 201 e 201, com códigos diferentes (o reinício também restaura o saldo). “Na mesma aba” também não basta, porque a chave é por origem: trocar `127.0.0.1` por `localhost` na mesma aba debitou 5 duas vezes. Próximo passo: decidir o limite no CA e ajustar a mensagem.
- **V4 — divergência de spec, baixa** (Desenho) — “Outra aba [...] começa sem chaves” não vale para uma aba aberta pela própria página, com `window.open`, que copia as chaves. Depois de a aba original resolver a pendência, um 5 novo na cópia mostrou “Reserva confirmada” com o código antigo e sem débito.
- **R3 — divergência de regra, baixa** (`javascript-typescript`, tratamento de erros) — `frontend/src/api/reservations.ts:44`: R1 foi corrigido em parte. Com 500 ou 502 sem JSON, `response.json()` falha antes da mensagem com o status, e o erro registrado é só `Unexpected end of JSON input`.
- **M4 — melhoria, média** (CA-04) — `frontend/src/api/reservations.ts:46-47`: a tela não distingue 200 de 201 nem lembra a pendência. Com 5 perdido, 2 confirmado e a página recarregada, o aviso some; quem pede mais 5 lê “Reserva confirmada”, mas recebe a reserva anterior, sem novo débito. O CA exige repetir a chave; falta dizer que a reserva é a anterior.
- **M5 — melhoria, média** (TC-04) — `frontend/src/ReservationScreen.test.tsx:146-176`: duas implementações que reservam em dobro passam nos 28 testes. Apagar todas as chaves quando outra quantidade é confirmada (4 perdido, 2 confirmado, 4 → três 201), porque o teste só intercala uma recusa. Gravar a chave só depois da falha (recarregar durante o envio → dois 201), porque o teste só recarrega depois do aviso. MAN-03 também não cobre essas sequências. Em DOM simulado, deixar de descartar a chave em `KEY_REUSED`, trocar por `localStorage` ou retirar o `console.error` também passa.
- M2 continua aberto e foi reproduzido.

V1, R2, M1 e M3 estão corrigidos. Sem débito repetido: 5 perdido, 999 recusado e 5; 4 perdido, 2 confirmado e 4; duas pendências, recarga e reenvio das duas; recarga durante o envio; `5` e `005`; voltar no histórico; corpo interrompido depois do cabeçalho; pedido que só chega à API depois do reenvio e de outra reserva de 5. Dois envios programáticos no mesmo instante geraram duas requisições com a mesma chave e um só débito.

Verificações, em cópia temporária do mesmo código, com Node 26.15.0 e Java 21.0.12:

- `npm ci`, `npm run lint`, `npm run typecheck` e `npm run build` sem erros; `npm test` com 28 testes, zero falhas, em DOM simulado. `mvn verify`: `BUILD SUCCESS`, 51 testes, zero falhas. `check_traceability.py`, na raiz: 0 erros, 0 avisos.
- Quinze implementações incorretas em DOM simulado: dez reprovadas, entre elas as três citadas em “Correção”, e cinco não detectadas (M5).
- Navegador real: Edge 159 sem janela, build em `vite preview`, API real e um intermediário local que perdia, atrasava ou alterava respostas. O prazo venceu em 10,1 s.
- MAN-02 — PASSOU · repetido por teclado em 360 × 640 e 1280 × 800, nos seis estados, sem rolagem lateral, com contorno de 3 px e foco mantido.

Não verificado: MAN-01 e MAN-03 com os números exatos do roteiro, `npm run dev`, o comando de duplicar aba do navegador, a restauração de aba fechada, leitor de tela, outros navegadores, aparelho físico e outras versões do Node.

### Segunda correção — 2026-12-23

D2, D3, V3, V4, R3, M4 e M5 foram tratados. O limite do CA-04 (V3), garantia só enquanto a API não reiniciar, foi proposto por quem corrigiu, a partir do ADR 0001, e aceito pelo usuário em 2026-12-23. M2 continua aberto.

Mesmo ambiente. Em `example/frontend/`, `npm ci`, `npm run lint`, `npm run typecheck` e `npm run build` sem erros; `npm test` com 34 testes, zero falhas. Na raiz, `mvn -f example/pom.xml -B -ntp verify`: `BUILD SUCCESS`, 51 testes, zero falhas.

- TC-01 (2 testes), TC-02 (4), TC-03 (11), TC-04 (16) e TC-05 (1) — PASSOU, em DOM simulado. Os casos de armazenamento negado, valores fora do contrato e status perdido falharam antes da correção. Seis implementações incorretas, em cópias do código, foram reprovadas, entre elas as duas de M5 que reservavam em dobro.
- MAN-01 — PASSOU · Edge 159 sem janela, build em `vite preview` e API real: 201, 409, 201 com resposta perdida, 200, 409 e 201. Sem resposta, aviso em 10,4 s; com a API parada, aviso de incerteza.
- MAN-02 — PASSOU · seis estados em 360 × 640 e 1280 × 800, por teclado, com o texto mais longo, o de reserva já existente. Respostas simuladas na rede nos estados depois do envio.
- MAN-03 — PASSOU · as duas partes fecharam o saldo exato, sem débito repetido. A cota foi enchida de verdade; o acesso negado foi simulado na página com `SecurityError`.

Esta correção foi verificada por quem a fez. Não verificado: bloqueio de armazenamento pelas configurações do navegador, leitor de tela, outros navegadores, aparelho físico e outras versões do Node.
