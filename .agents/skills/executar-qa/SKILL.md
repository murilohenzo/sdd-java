---
name: executar-qa
description: Valida uma funcionalidade implementada contra os critérios de aceitação, com evidências, regressões e relatório de QA. Abrange API, eventos, jobs ou UI conforme o produto; não é planejamento nem revisão estrutural de código.
---

# Executar QA

## Entrada e leitura

Leia [o contrato SDD](../../rules/spec-driven-development.md), [execução e evidências](../../rules/execution.md) e [o template](references/TEMPLATE.md). Em `tasks/prd-<slug>/`, use PRD, TechSpec e índice de tarefas vigentes. Abra detalhes das tarefas quando necessários para entender a entrega e evidências. No caminho leve, use o `spec.md`, percorra `CA → verificação → entrega → resultado` e registre casos e veredito em “Resultado”, salvo pedido de relatório separado.

## Procedimento

1. Execute `python scripts/check_traceability.py tasks/prd-<slug>` quando disponível; erros do checker são lacunas de rastreabilidade a registrar. Percorra `RF/RNF → CA → verificação → tarefa → evidência` para todas as obrigações vigentes. Confira tarefas necessárias, escopo implementado, revisões de origem, ambiente e pré-requisitos; aceite ausente não pode ser presumido a partir de um checkbox.
2. Prepare somente os serviços necessários e registre código/configuração testados. Para API, mensageria, batch ou biblioteca, valide interfaces e efeitos observáveis com as ferramentas adequadas; não exija uma página inicial.
3. Execute verificações de unidade, integração, contrato, E2E ou manuais previstas, conforme o nível necessário. Para UI, use navegador disponível e inclua acessibilidade, responsividade e estados relevantes quando fizerem parte do aceite. Teste em DOM simulado não comprova layout; sem navegador, o caso fica `BLOQUEADO`. Em mudança full stack, exercite ao menos uma jornada da tela contra o backend real, porque a rede interceptada nos testes não prova a integração.
4. Registre cada CA e caso como `PASSOU`, `FALHOU`, `BLOQUEADO` ou `NÃO EXECUTADO`, com resultado esperado, observado e evidência. Para casos automatizados, a evidência cita `Classe#método`, ou arquivo e título no frontend, do teste que carrega o ID da verificação e o resultado desse teste no relatório do runner; o sucesso agregado da suíte não prova sozinho um caso que nenhum teste identifica. Recurso opcional sem aplicação pode ser `NÃO APLICÁVEL` com justificativa; isso não dispensa um CA vigente.
5. Investigue falhas com logs, respostas, eventos, persistência ou estado da interface pertinentes. Em QA com estabilização autorizada, corrija bugs no escopo e adicione regressão proporcional; se o pedido for somente validar, registre-os sem alterar o produto.
6. Reexecute os casos afetados após correção. Se uma tentativa não gerar nova evidência ou houver impedimento externo, registre o bloqueio e o próximo passo; não repita indefinidamente a mesma ação.
7. Salve `qa.md`, ou a seção “Resultado” do `spec.md` no caminho leve, com defeitos, lacunas de cobertura, correções quando realizadas, testes e evidências em `evidences/` quando necessário. Se a validação mostrar que uma conclusão era incorreta, reabra a tarefa, mesmo em pedido só de validação e mesmo que as verificações previstas passem; se faltar uma entrega, acrescente-a ao plano somente quando o pedido autorizar corrigir/estabilizar, preservando o vínculo ao PRD. Depois revalide os casos afetados.
8. Encerre somente recursos próprios.

## Saída e conclusão

Use `APROVADO` somente com todas as obrigações vigentes rastreadas, tarefas do plano vigente concluídas, CA e checks exigidos atendidos nas revisões avaliadas e sem defeitos bloqueantes; `REPROVADO` quando houver falha bloqueante comprovada; `BLOQUEADO` quando faltar validação obrigatória e não houver falha bloqueante comprovada. Entregue caminho, veredito e limitações; screenshot isolada não comprova o fluxo completo.
