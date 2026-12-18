# Spec — Estoque inicial configurável

- Estado: pronto
- Atualizado em: 2026-12-18
- Caminho leve: só a composição em `infrastructure` muda; contrato HTTP, domínio, armazenamento em memória, concorrência e ADRs ficam iguais, e o padrão de dez unidades preserva os CA de reserva-estoque.

## Objetivo e limites

Quem executa o exemplo precisa de outro saldo inicial de `DEMO-1` sem recompilar. A propriedade `reservation.initial-stock` passa a definir esse saldo; sem ela, continua em dez unidades. O SKU, a configuração de outros itens e a alteração do saldo em execução ficam fora. Os CA de [reserva-estoque](../prd-reserva-estoque/prd.md) assumem dez unidades e continuam válidos com o padrão; o reinício continua restaurando o saldo configurado, conforme o [ADR 0001](../../docs/architecture/adr/0001-consistencia-em-memoria.md).

## Critérios de aceitação

- **CA-01** — Dada a aplicação sem `reservation.initial-stock`, quando reserva dez unidades de `DEMO-1` e depois mais uma, então a primeira é confirmada e a segunda é rejeitada com `INSUFFICIENT_STOCK`.
- **CA-02** — Dada `reservation.initial-stock` com um inteiro não negativo, quando reserva exatamente esse total e depois mais uma unidade, então a primeira é confirmada e a segunda é rejeitada com `INSUFFICIENT_STOCK`.
- **CA-03** — Dada `reservation.initial-stock` negativa ou não inteira, quando a aplicação inicia, então a inicialização falha em vez de assumir outro saldo.

## Desenho

`ReservationConfiguration` lê a propriedade com padrão `10` e a passa a `ReservationLedger`, que já rejeita saldo negativo. Uma única propriedade não justifica `@ConfigurationProperties` nem dependência de validação. O ADR 0002 já atribui a carga inicial a `infrastructure`; o núcleo continua sem dependência de Spring. O valor fica no código, e não em `application.properties`, para que a ausência da propriedade mantenha as dez unidades.

## Verificações

| ID | CA | Cenário e resultado esperado | Implementação incorreta reprovada |
| --- | --- | --- | --- |
| TI-01 | CA-01 | Subir a composição sem a propriedade, reservar 10 e confirmar; reservar mais 1 e receber `INSUFFICIENT_STOCK`. | Padrão diferente de dez ou ausência de padrão, que impede a inicialização |
| TI-02 | CA-02 | Com a propriedade em 3 e em 0, reservar o total configurado quando positivo e confirmar; reservar mais 1 e receber `INSUFFICIENT_STOCK`. | Ignorar a propriedade, ler outra chave ou tratar zero como ausência |
| TI-03 | CA-03 | Com a propriedade em `-1` e em `dez`, a composição falha ao iniciar. | Limitar o negativo a zero ou voltar ao padrão quando o valor é inválido |

## Entregas

- [x] 1.0 — Propriedade do estoque inicial na composição: TI-01, TI-02, TI-03

## Resultado

`mvn -f example/pom.xml -B -ntp verify` na raiz do repositório, Java 21.0.12, Maven 3.9.16, em 2026-12-18, sobre `11c7757` com as mudanças locais: `BUILD SUCCESS`, 51 testes, zero falhas. Antes da implementação, os quatro casos de TI-02 e TI-03 falharam; TI-01 já passava, porque o saldo fixo era dez.

- TI-01 — PASSOU · `InitialStockConfigurationTest#defaultsToTenUnits`
- TI-02 — PASSOU · `InitialStockConfigurationTest#usesTheConfiguredInitialStock` (3 e 0)
- TI-03 — PASSOU · `InitialStockConfigurationTest#rejectsInvalidInitialStockAtStartup` (`-1` e `dez`)

Padrão `9` e saldo limitado com `Math.max(0, …)` foram aplicados temporariamente e reprovados por TI-01 e TI-03. Os testes sobem só `ReservationConfiguration`; o argumento `--reservation.initial-stock` no JAR não foi executado. Review independente não foi feito.

### Review de código — 2026-12-18

Veredito: **APROVADO COM RESSALVAS**. Base `11c7757` com as mudanças locais em `ReservationConfiguration.java`, `README.md`, `InitialStockConfigurationTest.java` e este arquivo. Nenhum gatilho do caminho completo foi ignorado: só a composição em `infrastructure` muda, a propriedade é aditiva, o domínio continua rejeitando saldo negativo e o ArchUnit do ADR 0002 passou. `@Value` numa única propriedade segue a convenção Spring do kit. Nenhum defeito confirmado.

- Melhoria — `InitialStockConfigurationTest.java:46`: TI-03 só verifica `hasFailed()`. Uma falha de contexto por outro motivo também passaria. Conferir a causa (`IllegalArgumentException` e falha de conversão para `int`) reprovaria esse falso positivo.
- Melhoria — `--reservation.initial-stock=0x10` iniciou com 16 unidades (16 → 201; mais 1 → 409), porque a conversão do Spring decodifica hexadecimal. É inteiro e não viola CA-03, mas o CA não fixa a notação aceita; documentar ou restringir a decimal é decisão do autor.
- Melhoria — `prd-reserva-estoque/techspec.md:19` ainda diz que o seed é `DEMO-1` com dez unidades, sem citar que esse é o padrão configurável. Os CA de origem continuam válidos; só a leitura isolada da TechSpec omite a propriedade.

### QA — 2026-12-18

Veredito: **APROVADO**. `python scripts/check_traceability.py example/tasks/prd-estoque-inicial-configuravel` na raiz: 0 erros, 0 avisos. `mvn -f example/pom.xml -B -ntp verify` na raiz, Java 21.0.12, Maven 3.9.16: `BUILD SUCCESS`, 51 testes, zero falhas, incluindo os cinco de `InitialStockConfigurationTest`.

O JAR empacotado foi iniciado em portas livres de 18081 a 18089, com `POST /reservations` via `curl` em `127.0.0.1`. Cada processo foi encerrado ao final.

- Aceite do CA-01 — PASSOU · sem a propriedade: 10 → 201; mais 1 → 409 `INSUFFICIENT_STOCK`.
- Aceite do CA-02 — PASSOU · `--reservation.initial-stock=3`: 3 → 201; mais 1 → 409 `INSUFFICIENT_STOCK`. Com `=0`: 1 → 409 `INSUFFICIENT_STOCK`. A variável `RESERVATION_INITIALSTOCK=3` produziu o mesmo resultado.
- Aceite do CA-03 — PASSOU · `-1` encerrou com exit 1 (`Initial stock must be nonnegative`); `dez`, `3.5` e valor vazio encerraram com exit 1 (`Failed to convert value of type 'java.lang.String' to required type 'int'`).

Nenhum defeito encontrado. Os achados do review acima não bloqueiam o aceite.
