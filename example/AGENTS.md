# Exemplo — Reserva de estoque

Este diretório é a raiz do componente fictício. Aplique o [guia do kit](../AGENTS.md) e as skills em `../.agents/skills/` quando estiver trabalhando neste componente. As specs ficam em [tasks/](tasks/), como a reserva no caminho completo e o log de rejeições no leve. Rode o checker na raiz do repositório com `python scripts/check_traceability.py example/tasks/prd-<slug>`. Os ADRs ficam em [docs/architecture/adr/](docs/architecture/adr/).

Use Java 21 e Maven. Confira versões e dependências no [pom.xml](pom.xml). Execute `mvn -f example/pom.xml -B -ntp verify` na raiz do repositório.

A tela de reserva fica em [frontend/](frontend/), com React, TypeScript, Vite e npm; o Maven não a constrói. Confira versões no [package.json](frontend/package.json). Em `example/frontend/`, instale com `npm ci` e execute `npm run lint`, `npm run typecheck`, `npm test` e `npm run build`. Para conferir no navegador, inicie também a API; o servidor do Vite encaminha `/reservations` para ela.

O escopo do exemplo é local e usa apenas dados fictícios.

O componente adota o [perfil hexagonal](../.agents/rules/architectures/hexagonal.md), conforme o [ADR 0002](docs/architecture/adr/0002-ports-and-adapters.md). Confira a direção das dependências com ArchUnit e revise a responsabilidade de cada componente manualmente.
