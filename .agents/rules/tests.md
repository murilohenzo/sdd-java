---
name: tests
description: Princípios comuns e roteamento para escolher testes Java, Spring ou frontend conforme comportamento, dependências e versões reais.
---

# Regras de testes

## Roteamento obrigatório

Use esta regra para decisões compartilhadas. Carregue apenas a skill específica ao contexto:

- [java-junit](../skills/java-junit/SKILL.md): lógica Java sem contexto Spring, com framework e bibliotecas confirmados no build;
- [springboot-test](../skills/springboot-test/SKILL.md): contexto Spring Boot, controllers, MVC/WebFlux, persistência, configuração de beans, segurança, mensageria, Testcontainers ou testes end-to-end;
- [react](../skills/react/SKILL.md), seções “Testes” e “Conferência no navegador”: componentes, hooks e telas React, com a ferramenta configurada no `package.json` do aplicativo.

Se o teste combina lógica pura e Spring, mantenha a lógica pura em testes JUnit e use a skill Spring Boot somente para a integração que realmente precisa do contexto. Antes de sugerir uma anotação ou API, verifique o `pom.xml`, `build.gradle` ou `package.json` do módulo e a versão efetiva das dependências.

## Regras comuns

Todo comportamento relevante deve ter validação proporcional ao risco. Use a meta de cobertura configurada no build ou no perfil local; quando não houver meta, não invente um percentual. Cobertura não substitui cenários críticos, limites e falhas esperadas.

Todo teste deve ser:

- rápido o suficiente para feedback frequente;
- independente de outros testes e da ordem de execução;
- determinístico e repetível;
- autovalidável, com assertions que comprovem o comportamento esperado.

Estruture o cenário como Given/When/Then ou Arrange/Act/Assert. Separe claramente preparação, ação e verificação. Prefira uma razão principal de falha por teste, nomes que expressem comportamento e dados de teste mínimos.

## Estratégia de níveis

Escolha a distribuição da suíte pelo comportamento e risco do módulo, sem impor proporções. Use o menor nível capaz de validar o comportamento:

- lógica pura: JUnit, sem Spring;
- colaboração entre classes: JUnit com doubles apropriados;
- contrato HTTP e serialização: slice web do framework;
- persistência real e migrations: slice de dados com banco controlado;
- fluxo completo: contexto da aplicação e dependências reais isoladas;
- componente de interface: ambiente de DOM simulado, com a rede interceptada na fronteira;
- layout, responsividade, foco e navegação: navegador real, automatizado (`E2E-*`) ou manual (`MAN-*`). O DOM simulado não calcula layout e não serve de prova para esses comportamentos.

Não use um contexto completo para testar uma classe que pode ser testada sem framework. Não use mock para validar justamente a integração que o teste deveria comprovar.

## Vínculo com a especificação

No fluxo SDD, todo teste que executa uma verificação automatizada da TechSpec ou do `spec.md` (`TU-*`, `TI-*`, `TC-*`, `E2E-*`, `ARQ-*`) cita a funcionalidade e o ID no nome visível, por exemplo `@DisplayName("reserva-estoque/TC-01 — CA-01: ...")`, ou em `@Tag("reserva-estoque/TC-01")`. Em JavaScript ou TypeScript, o ID vai no título de `describe`, `it` ou `test`, como `it('reserva-estoque/TC-02 — CA-01: ...')`. O prefixo é o nome da pasta sem `prd-`: os IDs só são únicos dentro da funcionalidade, e sem ele o teste de uma contaria como evidência de outra no mesmo componente. O ID sem prefixo só é aceito pelo checker enquanto nenhuma outra funcionalidade da mesma pasta `tasks/` tiver `techspec.md` ou `spec.md`. Um caso pode ter vários testes; um teste deve verificar um único caso sempre que o cenário permitir. Assim, a evidência de cada caso aponta para o teste que carrega o ID, por `Classe#método` ou por arquivo e título no frontend, e `scripts/check_traceability.py` confere o elo verificação → teste em todos os módulos do componente. Um mesmo CA pode ter verificações no backend e no frontend, com IDs distintos. O relatório XML do Surefire usa o nome do método por padrão; para exibir o `@DisplayName`, configure o reporter JUnit 5 do plugin, se o projeto quiser.

## Fixtures e dados

Mantenha fixtures no código de teste, preferencialmente em `src/test/java/.../testsupport/` nos módulos Java ou no local já adotado pelo frontend. Use builders ou factories nomeadas quando reduzirem ruído e deixarem a intenção evidente. Não compartilhe estado mutável entre testes e não coloque código de produção em fixtures.

## Qualidade e manutenção

- Teste resultados observáveis e regras de negócio, não detalhes internos sem valor comportamental.
- Cubra caminhos felizes, limites, entradas inválidas, falhas esperadas e efeitos relevantes.
- Use parametrização para variações da mesma decisão, evitando copiar testes quase iguais.
- Controle tempo, aleatoriedade, UUIDs e chamadas externas por abstrações ou doubles quando isso for necessário para determinismo.
- Não desabilite, ignore ou afrouxe assertions apenas para fazer a suíte passar.
- Ao corrigir um bug, adicione primeiro um teste que reproduza o comportamento incorreto.
- Trate testes instáveis como defeito de qualidade, investigando concorrência, tempo, estado compartilhado, rede e ordem de execução.

## Entrega

Ao criar ou revisar testes, informe o nível do teste, dependências externas, comando de execução e qualquer limitação de cobertura. Não adicione bibliotecas ou APIs de teste sem confirmar compatibilidade e necessidade no módulo.
