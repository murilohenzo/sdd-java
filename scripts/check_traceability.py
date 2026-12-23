"""Check SDD traceability: RF/RNF -> CA -> verification -> task -> test.

Uses only the standard library. It checks the mechanical part of the chain so
that semantic review (ambiguity, oracle strength, design coherence) can focus
on meaning. It does not judge whether a criterion or a test is good enough.

Recognized formats (see .agents/rules/spec-driven-development.md):

- prd.md: ``- **RF-01** — ...`` and ``- **CA-01 (RF-01)** — Dado ...``.
- techspec.md: table rows ``| TC-01 | CA-01, CA-02 | ... |`` or a line
  starting with ``**ARQ-01** —``. Prefixes: TU, TI, TC, E2E, MAN, ARQ.
- tasks.md: ``- [ ] 1.0 — [Entrega](task_1.md) — estado: pendente; depende de: nenhuma.``
  and coverage lines ``- RF-01 → CA-01 → TC-01 / TU-01 → 1.0.``
- task_<n>.md: ``- Estado: concluida`` (``:`` or ``—``).
- tests: an automated verification of a completed task must have its ID in a
  test source, qualified by the feature slug (folder name without ``prd-``), e.g.
  ``@DisplayName("reserva-estoque/TC-01 — ...")`` or ``@Tag("reserva-estoque/TC-01")``.
  IDs are unique only inside a feature, so a bare ``TC-01`` is accepted only
  while no sibling ``prd-*`` folder has a techspec.md or spec.md. In JavaScript or
  TypeScript, the ID goes in the title: ``it('reserva-estoque/TC-01 — ...')``.
- test locations: by default, every module of the component that owns ``tasks/``:
  JVM sources under ``src/test`` and, below a ``package.json``, ``*.test.*``,
  ``*.spec.*`` and ``__tests__/``. A nested folder with its own ``tasks/prd-*``
  is another component. ``--tests`` replaces this search.
- spec.md (light path, replaces prd.md, techspec.md and tasks.md): a line
  ``- Caminho leve: <motivo>``, criteria ``- **CA-01** — Dado ...`` without RF/RNF,
  the same verification table, deliveries ``- [ ] 1.0 — Entrega: TC-01, TC-02`` and,
  for checked deliveries, ``- TC-01 — PASSOU · ...`` under ``## Resultado``.
- spec-review.md: when a ``## Matriz por CA`` section exists, it must list
  every current CA unless the report declares ``Escopo: parcial``.
"""

import argparse
import os
import re
from dataclasses import dataclass, field
from pathlib import Path


REQ = r"RN?F-\d+"
CA = r"CA-\d+"
VERIFICATION = r"(?:TU|TI|TC|E2E|MAN|ARQ)-\d+"
AUTOMATED = ("TU-", "TI-", "TC-", "E2E-", "ARQ-")
STATES = ("pendente", "em_andamento", "bloqueada", "concluida")
CITATION = re.compile(
    rf"(?:(?<![\w.-])(?!(?:{REQ}|{CA}|{VERIFICATION})/)(\w[\w.-]*)/)?(?<![A-Za-z0-9])({VERIFICATION})(?!\d)"
)
TASK_ID = r"(?<![\w.])\d+\.\d+(?![\d])"
SKIP_DIRS = {".git", "target", "build", "node_modules", ".gradle", ".idea"}
JS_OUTPUT_DIRS = {"dist", "coverage"}
JVM_SUFFIXES = {".java", ".kt", ".groovy", ".scala"}
JS_SOURCE = re.compile(r"\.[cm]?[jt]sx?$")
JS_TEST = re.compile(r"\.(?:test|spec)\.[cm]?[jt]sx?$")

REQ_DEF = re.compile(rf"^\s*[-*]\s+\**({REQ})\b\**\s*(?:—|–|:|-\s)")
CA_DEF = re.compile(rf"^\s*[-*]\s+\**({CA})\b")
CA_REFS_PAREN = re.compile(rf"^\s*[-*]\s+\**{CA}\**\s*\(([^)]*)\)")
CA_REFS_DASH = re.compile(rf"^\s*[-*]\s+\**{CA}\**\s*(?:—|–|-)\s*((?:\**{REQ}\**[\s,/e]*)+)")
VER_ROW = re.compile(rf"^\s*\|\s*\**({VERIFICATION})\**\s*\|([^|]*)\|")
VER_LINE = re.compile(rf"^\s*(?:[-*]\s+)?\*\*({VERIFICATION})\*\*\s*(?:—|–|:)")
VER_LEGACY = re.compile(rf"^\s*[-*]\s+ID:\s*\**({VERIFICATION})\b")
LEGACY_CRITERIA = re.compile(r"^\s*[-*]\s+Crit[ée]rios:", re.I)
TASK_LINE = re.compile(r"^\s*[-*]\s+\[( |x|X)\]\s+(\d+\.\d+)\b(.*)$")
STATE_FIELD = re.compile(r"^\s*[-*]\s+Estado\s*(?:—|–|:|-)\s*\**([\w]+)", re.I)
LIGHT_REASON = re.compile(r"^\s*[-*]\s+\**Caminho leve\**\s*(?:—|–|:|-)\s*(.*)$", re.I)
RESULT_HEADING = re.compile(r"^##\s+Resultado\b", re.I)
RESULT_LINE = re.compile(
    rf"^\s*[-*]\s+\**({VERIFICATION})\**\s*(?:—|–|:|-)\s*\**"
    r"(PASSOU|FALHOU|BLOQUEADO|NÃO EXECUTADO|NÃO APLICÁVEL)\b"
)
FULL_PATH_FILES = ("prd.md", "techspec.md", "tasks.md")
MATRIX_HEADING = re.compile(r"^#{2,}\s+Matriz por CA\b", re.I)


@dataclass
class Report:
    feature: str
    errors: list = field(default_factory=list)
    warnings: list = field(default_factory=list)

    def error(self, where, message):
        self.errors.append(f"{where}: {message}")

    def warn(self, where, message):
        self.warnings.append(f"{where}: {message}")


def lines_of(path):
    return path.read_text(encoding="utf-8-sig").splitlines()


def ids(pattern, text):
    return re.findall(pattern, text)


def parse_prd(path, report, until=None):
    """Read RF/RNF and CA definitions, ignoring lines after `until`."""
    requirements, criteria = {}, {}
    for number, line in enumerate(lines_of(path)[:until], 1):
        where = f"{path.name}:{number}"
        match = REQ_DEF.match(line)
        if match:
            key = match.group(1)
            if key in requirements:
                report.error(where, f"{key} definido mais de uma vez (linha {requirements[key]})")
            requirements.setdefault(key, number)
            continue
        match = CA_DEF.match(line)
        if match:
            key = match.group(1)
            if key in criteria:
                report.error(where, f"{key} definido mais de uma vez (linha {criteria[key][0]})")
                continue
            refs = CA_REFS_PAREN.match(line) or CA_REFS_DASH.match(line)
            criteria[key] = (number, ids(REQ, refs.group(1)) if refs else [])
    return requirements, criteria


def parse_techspec(path, report):
    verifications = {}
    pending_legacy = None
    for number, line in enumerate(lines_of(path), 1):
        where = f"{path.name}:{number}"
        if pending_legacy and LEGACY_CRITERIA.match(line):
            verifications[pending_legacy] = (verifications[pending_legacy][0], ids(CA, line))
            pending_legacy = None
            continue
        key, refs = None, []
        row = VER_ROW.match(line)
        if row:
            key, refs = row.group(1), ids(CA, row.group(2))
        else:
            single = VER_LINE.match(line)
            legacy = VER_LEGACY.match(line)
            if single:
                key, refs = single.group(1), ids(CA, line)
            elif legacy:
                key, pending_legacy = legacy.group(1), legacy.group(1)
        if key is None:
            continue
        if key in verifications:
            report.error(where, f"{key} definido mais de uma vez (linha {verifications[key][0]})")
            continue
        verifications[key] = (number, refs)
    return verifications


def parse_tasks_index(path, report):
    tasks, coverage = {}, []
    for number, line in enumerate(lines_of(path), 1):
        where = f"{path.name}:{number}"
        task = TASK_LINE.match(line)
        if task:
            checked, key, rest = task.group(1).lower() == "x", task.group(2), task.group(3)
            if key in tasks:
                report.error(where, f"tarefa {key} listada mais de uma vez")
                continue
            states = [state for state in STATES if re.search(rf"\b{state}\b", rest)]
            dependencies = []
            depends = re.search(r"depende de:?\s*(.*)$", rest, re.I)
            if depends:
                dependencies = re.findall(TASK_ID, depends.group(1))
            link = re.search(r"\((task_[\w-]+\.md)\)", rest)
            tasks[key] = {
                "line": number, "checked": checked, "states": states,
                "dependencies": dependencies, "file": link.group(1) if link else None,
            }
            continue
        if "→" in line:
            segments = line.split("→")
            coverage.append({
                "line": number,
                "requirements": ids(REQ, line),
                "criteria": ids(CA, line),
                "verifications": ids(VERIFICATION, line),
                "tasks": re.findall(TASK_ID, segments[-1]),
            })
    return tasks, coverage


def find_cycle(tasks):
    state = {}

    def visit(node, trail):
        state[node] = "visiting"
        for dependency in tasks[node]["dependencies"]:
            if dependency not in tasks:
                continue
            if state.get(dependency) == "visiting":
                return trail + [node, dependency]
            if dependency not in state:
                cycle = visit(dependency, trail + [node])
                if cycle:
                    return cycle
        state[node] = "done"
        return None

    for node in tasks:
        if node not in state:
            cycle = visit(node, [])
            if cycle:
                start = cycle.index(cycle[-1])
                return cycle[start:]
    return None


def slug_of(feature):
    return feature.name.removeprefix("prd-")


def walk(directory):
    """Yield (folder, subfolder names, file names), skipping hidden, dependency and output folders."""
    for name, folders, files in os.walk(directory):
        skipped = SKIP_DIRS | JS_OUTPUT_DIRS if "package.json" in files else SKIP_DIRS
        folders[:] = sorted(item for item in folders if item not in skipped and not item.startswith("."))
        yield Path(name), folders, sorted(files)


def is_js_test(path):
    return bool(JS_TEST.search(path.name)) or ("__tests__" in path.parts and bool(JS_SOURCE.search(path.name)))


def tests_in(directories):
    """List the test sources of explicitly given folders."""
    paths = [folder / name for directory in directories for folder, _, files in walk(directory) for name in files]
    return [path for path in paths if path.suffix in JVM_SUFFIXES or is_js_test(path)]


def component_tests(component):
    """List the test sources of every module of a component; None when no module can hold tests."""
    sources, packages, located = [], set(), False
    for folder, folders, files in walk(component):
        if folder != component and any((folder / "tasks").glob("prd-*")):
            folders.clear()
            continue
        if "package.json" in files or folder.parent in packages:
            packages.add(folder)
        in_jvm_tests = ("src", "test") in zip(folder.relative_to(component).parts, folder.relative_to(component).parts[1:])
        located = located or in_jvm_tests or folder in packages
        for path in (folder / name for name in files):
            if (in_jvm_tests and path.suffix in JVM_SUFFIXES) or (folder in packages and is_js_test(path)):
                sources.append(path)
    return sources if located else None


def test_index(sources):
    """Map (slug or None, verification ID) to the test sources that cite it."""
    found = {}
    for path in sources:
        for match in CITATION.finditer(path.read_text(encoding="utf-8", errors="replace")):
            paths = found.setdefault((match.group(1), match.group(2)), [])
            if path not in paths:
                paths.append(path)
    return found


def check_feature(feature, root, test_dirs=None):
    report = Report(feature.relative_to(root).as_posix() if feature.is_relative_to(root) else str(feature))
    if (feature / "spec.md").is_file():
        check_light(feature, root, test_dirs, report)
        return report
    prd_path, spec_path, index_path = feature / "prd.md", feature / "techspec.md", feature / "tasks.md"
    if not prd_path.is_file():
        report.error("prd.md", "arquivo ausente; crie prd.md ou, no caminho leve, spec.md")
        return report
    requirements, criteria = parse_prd(prd_path, report)
    if not criteria:
        report.error("prd.md", "nenhum CA reconhecido; use '- **CA-01 (RF-01)** — Dado ...'")
    covered = {req for _, refs in criteria.values() for req in refs}
    for key, line in requirements.items():
        if key not in covered:
            report.error(f"prd.md:{line}", f"{key} sem critério de aceite")
    for key, (line, refs) in criteria.items():
        if not refs:
            report.error(f"prd.md:{line}", f"{key} não indica RF/RNF de origem")
        for ref in refs:
            if ref not in requirements:
                report.error(f"prd.md:{line}", f"{key} referencia {ref}, que não está definido")

    if not spec_path.is_file():
        report.warn("techspec.md", "ausente; rastreabilidade conferida até o PRD")
        return report
    verifications = parse_techspec(spec_path, report)
    check_verifications(criteria, verifications, "prd.md", "techspec.md", report)

    if not index_path.is_file():
        report.warn("tasks.md", "ausente; rastreabilidade conferida até a TechSpec")
        return report
    tasks, coverage = parse_tasks_index(index_path, report)
    if not tasks:
        report.error("tasks.md", "nenhuma tarefa reconhecida; use '- [ ] 1.0 — [Entrega](task_1.md) — ...'")
    if not coverage:
        report.error("tasks.md", "mapa de cobertura ausente; use '- RF-01 → CA-01 → TC-01 → 1.0'")

    task_states = {}
    for key, task in tasks.items():
        where = f"tasks.md:{task['line']}"
        if len(task["states"]) != 1:
            report.error(where, f"tarefa {key} precisa de exatamente um estado entre {', '.join(STATES)}")
            continue
        state = task["states"][0]
        task_states[key] = state
        if task["checked"] != (state == "concluida"):
            report.error(where, f"tarefa {key}: checkbox incoerente com o estado '{state}'")
        for dependency in task["dependencies"]:
            if dependency not in tasks:
                report.error(where, f"tarefa {key} depende de {dependency}, que não existe")
            elif state == "concluida" and tasks[dependency]["states"] != ["concluida"]:
                report.error(where, f"tarefa {key} concluida com dependência {dependency} aberta")
        if not task["file"]:
            report.error(where, f"tarefa {key} sem link para task_<n>.md")
            continue
        task_file = feature / task["file"]
        if not task_file.is_file():
            report.error(where, f"tarefa {key}: {task['file']} não existe")
            continue
        file_state = next((m.group(1).lower() for m in map(STATE_FIELD.match, lines_of(task_file)) if m), None)
        if file_state != state:
            report.error(task["file"], f"estado '{file_state}' difere do índice ('{state}')")
    cycle = find_cycle(tasks)
    if cycle:
        report.error("tasks.md", "ciclo de dependências: " + " → ".join(cycle))

    verification_tasks = {}
    mapped_criteria = set()
    for entry in coverage:
        where = f"tasks.md:{entry['line']}"
        mapped_criteria.update(entry["criteria"])
        for ref in entry["requirements"]:
            if ref not in requirements:
                report.error(where, f"{ref} não existe no PRD")
        for ref in entry["criteria"]:
            if ref not in criteria:
                report.error(where, f"{ref} não existe no PRD")
        for ref in entry["verifications"]:
            if ref not in verifications:
                report.error(where, f"{ref} não existe na TechSpec")
            verification_tasks.setdefault(ref, set()).update(entry["tasks"])
        if entry["criteria"] and not entry["tasks"]:
            report.error(where, "linha do mapa sem tarefa responsável no último segmento")
        for ref in entry["tasks"]:
            if ref not in tasks:
                report.error(where, f"tarefa {ref} não existe no índice")
    for key, task in tasks.items():
        if task["file"] and (feature / task["file"]).is_file():
            text = (feature / task["file"]).read_text(encoding="utf-8-sig")
            for ref in set(ids(VERIFICATION, text)):
                if ref in verifications:
                    verification_tasks.setdefault(ref, set()).add(key)
    for key, (line, _) in criteria.items():
        if key not in mapped_criteria:
            report.error(f"prd.md:{line}", f"{key} ausente do mapa de cobertura de tasks.md")
    for key, (line, _) in verifications.items():
        if not verification_tasks.get(key):
            report.error(f"techspec.md:{line}", f"{key} sem tarefa responsável")

    done = {key for key, state in task_states.items() if state == "concluida"}
    pending_tests = sorted(
        key for key, owners in verification_tasks.items()
        if key.startswith(AUTOMATED) and key in verifications and owners & done
    )
    check_tests(feature, root, test_dirs, verifications, pending_tests, "techspec.md", report)
    check_review(feature / "spec-review.md", criteria, report)
    return report


def check_light(feature, root, test_dirs, report):
    """Check spec.md: CA -> verification -> delivery -> test and recorded result."""
    path = feature / "spec.md"
    mixed = [name for name in FULL_PATH_FILES if (feature / name).is_file()]
    if mixed:
        report.error("spec.md", f"caminho leve misturado com {', '.join(mixed)}; mantenha um só caminho")
    text = lines_of(path)
    reason = next((m.group(1).strip() for m in map(LIGHT_REASON.match, text) if m), "")
    if not reason or reason.startswith("["):
        report.error("spec.md", "falta o motivo da escolha; use '- Caminho leve: <motivo>'")

    start = next((i for i, line in enumerate(text) if RESULT_HEADING.match(line)), len(text))
    requirements, criteria = parse_prd(path, report, until=start)
    for key, line in requirements.items():
        report.warn(f"spec.md:{line}", f"{key} não é conferido no caminho leve; escreva a obrigação como CA")
    if not criteria:
        report.error("spec.md", "nenhum CA reconhecido; use '- **CA-01** — Dado ...'")
    verifications = parse_techspec(path, report)
    check_verifications(criteria, verifications, "spec.md", "spec.md", report)

    deliveries, _ = parse_tasks_index(path, report)
    if not deliveries:
        report.error("spec.md", "nenhuma entrega reconhecida; use '- [ ] 1.0 — Entrega: TC-01'")
    end = next((i for i in range(start + 1, len(text)) if re.match(r"^#{1,2}\s", text[i])), len(text))
    results = {}
    for number in range(start, end):
        match = RESULT_LINE.match(text[number])
        if match:
            results[match.group(1)] = (number + 1, match.group(2))
            if match.group(1) not in verifications:
                report.error(f"spec.md:{number + 1}", f"resultado cita {match.group(1)}, que não está na tabela")

    owned, done = set(), set()
    for key, delivery in deliveries.items():
        where = f"spec.md:{delivery['line']}"
        refs = set(ids(VERIFICATION, text[delivery["line"] - 1]))
        if not refs:
            report.error(where, f"entrega {key} não cita a verificação que a comprova")
        for ref in sorted(refs - set(verifications)):
            report.error(where, f"entrega {key} cita {ref}, que não está na tabela de verificações")
        owned |= refs
        if not delivery["checked"]:
            continue
        done |= refs & set(verifications)
        for ref in sorted(refs & set(verifications)):
            line, result = results.get(ref, (delivery["line"], None))
            if result is None:
                report.error(where, f"entrega {key} marcada sem '- {ref} — PASSOU' em '## Resultado'")
            elif result != "PASSOU":
                report.error(f"spec.md:{line}", f"entrega {key} marcada, mas {ref} está {result}")
    for key, (line, _) in verifications.items():
        if key not in owned:
            report.error(f"spec.md:{line}", f"{key} sem entrega responsável")

    pending_tests = sorted(key for key in done if key.startswith(AUTOMATED))
    check_tests(feature, root, test_dirs, verifications, pending_tests, "spec.md", report)
    check_review(feature / "spec-review.md", criteria, report)


def check_verifications(criteria, verifications, criteria_file, spec_file, report):
    table = "na TechSpec" if spec_file == "techspec.md" else "na tabela"
    verified = {ca for _, refs in verifications.values() for ca in refs}
    for key, (line, _) in criteria.items():
        if key not in verified:
            report.error(f"{criteria_file}:{line}", f"{key} sem verificação {table}")
    for key, (line, refs) in verifications.items():
        if not refs and not key.startswith("ARQ-"):
            report.error(f"{spec_file}:{line}", f"{key} não indica o CA verificado")
        for ref in refs:
            if ref not in criteria:
                report.error(f"{spec_file}:{line}", f"{key} referencia {ref}, que não existe em {criteria_file}")


def check_tests(feature, root, test_dirs, verifications, pending_tests, spec_file, report):
    sources = tests_in(test_dirs) if test_dirs is not None else component_tests(feature.parent.parent)
    if sources is None:
        if pending_tests:
            report.warn("testes", "nenhum teste encontrado em src/test ou em pacote com package.json; "
                                  "use --tests para conferir verificação → teste")
        return
    found = test_index(sources)
    slug = slug_of(feature)
    siblings = [path for path in feature.parent.glob("prd-*") if path != feature]
    shared = any((path / name).is_file() for path in siblings for name in ("techspec.md", "spec.md"))
    known = {slug_of(path) for path in [feature, *siblings, *discover(root)]}

    def where(path):
        return path.relative_to(root).as_posix() if path.is_relative_to(root) else str(path)

    cited, unqualified = set(), {}
    for (owner, key), paths in sorted(found.items(), key=lambda item: (item[0][0] or "", item[0][1])):
        if owner is None and shared:
            for path in paths:
                unqualified.setdefault(path, []).append(key)
        elif owner in (None, slug):
            cited.add(key)
            if key not in verifications:
                report.error(where(paths[0]), f"teste cita {key}, que não existe em {spec_file} desta funcionalidade")
        elif owner not in known:
            report.error(where(paths[0]), f"teste cita {owner}/{key}, mas não há funcionalidade prd-{owner}")
    for path, keys in sorted(unqualified.items()):
        report.error(where(path), f"teste cita {', '.join(keys)} sem a funcionalidade, e há mais de uma; "
                                  f"use '<slug>/{keys[0]}'")
    for key in pending_tests:
        if key not in cited:
            report.error(f"{spec_file}:{verifications[key][0]}",
                         f"{key} pertence a tarefa concluida, mas nenhum teste cita o ID; use '{slug}/{key}'")


def check_review(path, criteria, report):
    if not path.is_file():
        return
    text = lines_of(path)
    start = next((i for i, line in enumerate(text) if MATRIX_HEADING.match(line)), None)
    if start is None:
        if any(re.search(r"Elephant-Goldfish", line) for line in text[:12]):
            report.warn("spec-review.md", "revisão Elephant-Goldfish sem 'Matriz por CA' (formato anterior)")
        return
    end = next((i for i in range(start + 1, len(text)) if re.match(r"^#{1,2}\s", text[i])), len(text))
    listed = set(ids(CA, "\n".join(text[start:end])))
    partial = any(re.search(r"Escopo\s*(?:—|:|-)\s*\**parcial", line, re.I) for line in text)
    for key in sorted(set(criteria) - listed):
        message = f"Matriz por CA não cobre {key}"
        (report.warn if partial else report.error)(f"spec-review.md:{start + 1}", message)
    for key in sorted(listed - set(criteria)):
        report.error(f"spec-review.md:{start + 1}", f"Matriz por CA cita {key}, que não existe na especificação")


def discover(root):
    return sorted(folder / name for folder, folders, _ in walk(root) if folder.name == "tasks"
                  for name in folders if name.startswith("prd-"))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("features", nargs="*", type=Path, help="pastas tasks/prd-<slug>; padrão: todas sob --root")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--tests", type=Path, action="append",
                        help="diretório de testes (repetível); padrão: testes de todos os módulos do componente")
    args = parser.parse_args(argv)
    root = args.root.resolve()
    features = [path.resolve() for path in args.features] or discover(root)
    if not features:
        print("Nenhuma funcionalidade tasks/prd-* encontrada.")
        return 0
    tests = [path.resolve() for path in args.tests] if args.tests else None
    total_errors = 0
    for feature in features:
        report = check_feature(feature, root, tests)
        for error in report.errors:
            print(f"ERRO {report.feature}/{error}")
        for warning in report.warnings:
            print(f"AVISO {report.feature}/{warning}")
        print(f"{report.feature}: {len(report.errors)} erro(s), {len(report.warnings)} aviso(s).")
        total_errors += len(report.errors)
    return 1 if total_errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
