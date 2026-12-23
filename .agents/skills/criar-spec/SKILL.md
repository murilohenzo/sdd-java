---
name: criar-spec
description: Escolhe o caminho do SDD e cria ou atualiza o spec.md do caminho leve, um único arquivo com critérios, desenho, verificações e entregas. Use em mudança de comportamento localizada em um módulo, aditiva entre backend e frontend ou em piloto local de um frontend novo; com gatilho do caminho completo, encaminhe para criar-prd.
---

# Criar spec do caminho leve

## Entrada e leitura

Leia as seções “Escolha do caminho” e “Caminho leve” do [contrato SDD](../../rules/spec-driven-development.md) e [o template](references/TEMPLATE.md). As demais seções do contrato servem ao caminho completo; consulte-as só se uma dúvida exigir. Confira o perfil local quando existir.

## Procedimento

1. Localize no código o comportamento a mudar, seus chamadores, testes, contratos e ADRs. Escolha o caminho pelo que encontrou, não pelo tamanho do pedido.
2. Percorra os gatilhos do caminho completo. Se algum valer, informe qual e siga com [criar-prd](../criar-prd/SKILL.md). Se o pedido só restaura o comportamento já esperado, corrija direto, sem spec. Respeite o caminho indicado pelo usuário; se houver gatilho contrário, aponte a consequência e aguarde a decisão.
3. Escreva os CA com condição, ação e resultado observável, sem RF/RNF. Não repita comportamento que outra spec já garante; cite-a nos limites. Se a mudança altera um CA vigente de outra funcionalidade, atualize-o na origem, preservando o ID e o motivo.
4. Descreva no desenho só o que o código não mostra: onde mexer, o motivo e a restrição que limita a escolha. Em mudança full stack, comece pelo contrato entre os lados: a operação, o que ele ganha e quem o consome.
5. Ligue cada CA a uma verificação e nomeie uma implementação incorreta plausível que ela reprova. Se nenhuma for reprovada, fortaleça o cenário. Se a mudança afetar layout, responsividade, foco ou navegação, inclua uma verificação em navegador real (`E2E-*` ou `MAN-*`).
6. Liste as entregas na ordem de execução, cada uma com as verificações que a comprovam. Uma entrega basta na maioria dos casos. Detalhe só o que será feito agora; uma mudança seguinte tem seu próprio spec.
7. Salve `tasks/prd-<slug>/spec.md` e execute `python scripts/check_traceability.py tasks/prd-<slug>` quando disponível. Marque `pronto` sem erros no checker e sem dúvida material sobre o aceite.

## Saída e conclusão

Informe o caminho escolhido e o motivo, o arquivo e as pendências. Se o pedido incluir a implementação, siga com [executar-task](../executar-task/SKILL.md); não crie uma pausa de aprovação que ninguém pediu. Se critérios, desenho e verificações passarem de uma página, sem contar “Resultado”, reveja os gatilhos: a mudança pode ser maior do que parecia.
