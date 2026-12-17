# Spec — Log das rejeições de reserva

- Estado: pronto
- Atualizado em: 2026-12-17
- Caminho leve: só o adaptador HTTP muda; contrato, saldo, concorrência e decisões arquiteturais ficam iguais, e nenhum dado do cliente vai para o log.

## Objetivo e limites

Quem opera a API não sabe por que uma reserva foi rejeitada sem reproduzir a chamada. A API passa a registrar o código de cada rejeição. Métricas, tracing e log de sucesso ficam fora. As respostas HTTP não mudam e continuam cobertas por TC-01 a TC-04 de [reserva-estoque](../prd-reserva-estoque/techspec.md#verificações).

## Critérios de aceitação

- **CA-01** — Dada uma solicitação rejeitada com um dos quatro códigos do contrato, quando a API responde, então o log ganha exatamente uma linha WARN, com o mesmo `code` da resposta.
- **CA-02** — Dada uma solicitação rejeitada, com a configuração de log padrão, o valor de `Idempotency-Key` e o conteúdo do corpo recebido não aparecem na saída.

## Desenho

Registrar em `ReservationHttpErrors`, que já traduz todas as rejeições desse contrato. O núcleo continua sem dependência de log. A regra ARQ-01 do adaptador HTTP passa a permitir `org.slf4j`; a direção das dependências do [ADR 0002](../../docs/architecture/adr/0002-ports-and-adapters.md) não muda.

## Verificações

| ID | CA | Cenário e resultado esperado | Implementação incorreta reprovada |
| --- | --- | --- | --- |
| TC-01 | CA-01 | Provocar cada um dos quatro códigos, incluindo JSON malformado, e encontrar uma única linha WARN com o `code` da resposta. | Registrar só as rejeições de domínio ou registrar duas vezes |
| TC-02 | CA-02 | Rejeitar por domínio, por formato e por JSON malformado com marcadores na chave e no corpo e não encontrar nenhum deles na saída. | Registrar a requisição ou a mensagem da exceção de leitura do JSON |

## Entregas

- [x] 1.0 — Log no adaptador HTTP: TC-01, TC-02

## Resultado

`mvn -B -ntp verify` em `example/`, Java 21.0.12, em 2026-12-17: `BUILD SUCCESS`, 46 testes, zero falhas. Os 12 casos novos falharam antes da implementação.

- TC-01 — PASSOU · `ReservationRejectionLogTest#logsDomainRejectionOnce` e `#logsInvalidRequestOnce`
- TC-02 — PASSOU · `ReservationRejectionLogTest#domainRejectionKeepsTheRequestOutOfTheLog` e `#invalidRequestStaysOutOfTheLog`

As implementações incorretas da tabela foram aplicadas temporariamente e reprovadas, inclusive a que registra a chave. Review independente e execução do JAR não foram feitos.
