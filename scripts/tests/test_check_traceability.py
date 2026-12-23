import contextlib
import importlib.util
import io
import tempfile
import unittest
from pathlib import Path


SPEC = importlib.util.spec_from_file_location(
    "check_traceability", Path(__file__).resolve().parents[1] / "check_traceability.py"
)
checker = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(checker)

PRD = """# PRD
- **RF-01** — Reservar.
- **RNF-01** — Consistência.

## Critérios de aceitação

- **CA-01 (RF-01)** — Dado saldo dez, quando reservar seis, então restam quatro.
- **CA-02 (RNF-01)** — Dado concorrência, quando duas reservas de seis, então uma falha.
"""

TECHSPEC = """# TechSpec
| ID | Critérios | Cenário | Implementação incorreta reprovada | Execução |
| --- | --- | --- | --- | --- |
| TU-01 | CA-01 | Reservar seis e provar quatro. | Débito parcial | mvn verify |
| TU-02 | CA-02 | Disputar seis. | Sem bloqueio | mvn verify |

**ARQ-01** — regras de fronteira.
"""

TASKS = """# Plano
- [x] 1.0 — [Reserva](task_1.md) — estado: concluida; depende de: nenhuma.
- [ ] 2.0 — [Concorrência](task_2.md) — estado: pendente; depende de: 1.0.

## Mapa de cobertura

- RF-01 → CA-01 → TU-01 → 1.0.
- RNF-01 → CA-02 → TU-02 → 2.0.
"""


class TraceabilityTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.feature = self.root / "tasks" / "prd-reserva"
        self.write("prd.md", PRD)
        self.write("techspec.md", TECHSPEC)
        self.write("tasks.md", TASKS)
        self.write("task_1.md", "# Tarefa 1.0\n- Estado: concluida\n- Executar TU-01 e ARQ-01.\n")
        self.write("task_2.md", "# Tarefa 2.0\n- Estado — pendente\n")
        self.write_test("ReserveTest.java", '@DisplayName("TU-01 — reserva") class A {}\n@DisplayName("ARQ-01") class B {}')

    def write(self, name, text):
        path = self.feature / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def write_test(self, name, text):
        path = self.root / "src" / "test" / "java" / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def report(self):
        return checker.check_feature(self.feature, self.root)

    def assertError(self, fragment):
        errors = self.report().errors
        self.assertTrue(any(fragment in error for error in errors), f"'{fragment}' ausente em {errors}")

    def test_complete_chain_passes(self):
        report = self.report()
        self.assertEqual([], report.errors)
        self.assertEqual([], report.warnings)

    def test_requirement_without_criterion(self):
        self.write("prd.md", PRD.replace("- **RNF-01** — Consistência.", "- **RNF-01** — Consistência.\n- **RF-02** — Cancelar."))
        self.assertError("RF-02 sem critério de aceite")

    def test_criterion_with_unknown_requirement(self):
        self.write("prd.md", PRD.replace("CA-02 (RNF-01)", "CA-02 (RNF-09)"))
        self.assertError("CA-02 referencia RNF-09")

    def test_criterion_without_verification(self):
        self.write("techspec.md", TECHSPEC.replace("| TU-02 | CA-02 |", "| TU-02 | — |"))
        self.assertError("CA-02 sem verificação na TechSpec")
        self.assertError("TU-02 não indica o CA verificado")

    def test_criterion_missing_from_coverage_map(self):
        self.write("tasks.md", TASKS.replace("- RNF-01 → CA-02 → TU-02 → 2.0.\n", ""))
        self.assertError("CA-02 ausente do mapa de cobertura")
        self.assertError("TU-02 sem tarefa responsável")

    def test_map_points_to_missing_verification_and_task(self):
        self.write("tasks.md", TASKS.replace("TU-02 → 2.0", "TU-09 → 7.0"))
        self.assertError("TU-09 não existe na TechSpec")
        self.assertError("tarefa 7.0 não existe no índice")

    def test_dependency_cycle_and_unknown_dependency(self):
        self.write("tasks.md", TASKS.replace("depende de: nenhuma", "depende de: 2.0")
                   .replace("[x] 1.0", "[ ] 1.0").replace("estado: concluida", "estado: pendente"))
        self.write("task_1.md", "- Estado: pendente\n")
        self.assertError("ciclo de dependências")
        self.write("tasks.md", TASKS.replace("depende de: 1.0", "depende de: 3.0"))
        self.assertError("depende de 3.0, que não existe")

    def test_checkbox_and_task_file_state_must_match(self):
        self.write("tasks.md", TASKS.replace("[ ] 2.0", "[x] 2.0"))
        self.assertError("checkbox incoerente")
        self.write("tasks.md", TASKS)
        self.write("task_2.md", "- Estado: concluida\n")
        self.assertError("difere do índice")

    def test_completed_task_requires_test_citing_verification(self):
        self.write_test("ReserveTest.java", '@DisplayName("ARQ-01") class B {}')
        self.assertError("TU-01 pertence a tarefa concluida, mas nenhum teste cita o ID")

    def test_pending_task_does_not_require_test_yet(self):
        errors = self.report().errors
        self.assertFalse(any("TU-02" in error for error in errors), errors)

    def test_test_citing_unknown_verification(self):
        self.write_test("Other.java", '@Tag("TC-77") class C {}')
        self.assertError("teste cita TC-77")

    def add_sibling(self, techspec=True):
        sibling = self.root / "tasks" / "prd-cancelamento"
        files = {
            "prd.md": "- **RF-01** — Cancelar.\n- **CA-01 (RF-01)** — Dada uma reserva, cancelar devolve o saldo.\n",
            "tasks.md": "- [x] 1.0 — [Cancelar](task_1.md) — concluida.\n\n- RF-01 → CA-01 → TU-01 → 1.0.\n",
            "task_1.md": "- Estado: concluida\n",
        }
        if techspec:
            files["techspec.md"] = "| TU-01 | CA-01 | Cancelar e provar dez. |\n"
        sibling.mkdir(parents=True)
        for name, text in files.items():
            (sibling / name).write_text(text, encoding="utf-8")
        return sibling

    def test_qualified_citation_links_single_feature(self):
        self.write_test("ReserveTest.java", '@Tag("reserva/TU-01") class A {}\n@DisplayName("reserva/ARQ-01 — x") class B {}')
        self.assertEqual([], self.report().errors)

    def test_qualified_citations_keep_features_apart(self):
        sibling = self.add_sibling()
        self.write_test("ReserveTest.java", '@Tag("reserva/TU-01") class A {}\n@Tag("reserva/ARQ-01") class B {}')
        self.assertEqual([], self.report().errors)
        errors = checker.check_feature(sibling, self.root).errors
        self.assertEqual(1, len(errors), errors)
        self.assertIn("TU-01 pertence a tarefa concluida, mas nenhum teste cita o ID", errors[0])
        self.write_test("CancelTest.java", '@Tag("cancelamento/TU-01") class C {}')
        self.assertEqual([], checker.check_feature(sibling, self.root).errors)
        self.assertEqual([], self.report().errors)

    def test_bare_citation_is_ambiguous_when_features_share_tests(self):
        sibling = self.add_sibling()
        self.assertError("ReserveTest.java: teste cita ARQ-01, TU-01 sem a funcionalidade")
        errors = checker.check_feature(sibling, self.root).errors
        self.assertTrue(any("TU-01 pertence a tarefa concluida" in error for error in errors), errors)

    def test_bare_citation_is_accepted_while_sibling_has_no_techspec(self):
        self.add_sibling(techspec=False)
        self.assertEqual([], self.report().errors)

    def test_citation_of_unknown_feature(self):
        self.write_test("Other.java", '@Tag("reserv/TU-01") class C {}')
        self.assertError("teste cita reserv/TU-01, mas não há funcionalidade prd-reserv")

    def test_ids_separated_by_slash_are_not_read_as_feature(self):
        self.write_test("ReserveTest.java", '@DisplayName("CA-01/TU-01/ARQ-01 — reserva") class A {}')
        self.assertEqual([], self.report().errors)

    def test_review_matrix_must_cover_every_criterion(self):
        self.write("spec-review.md", "# Revisão\n- Escopo: completo\n\n## Matriz por CA\n\n| CA-01 | ok |\n\n## Achados\n")
        self.assertError("Matriz por CA não cobre CA-02")

    def test_partial_review_matrix_only_warns(self):
        self.write("spec-review.md", "# Revisão\n- Escopo: parcial — CA-01\n\n## Matriz por CA\n\n| CA-01 | ok |\n")
        report = self.report()
        self.assertEqual([], report.errors)
        self.assertTrue(any("CA-02" in warning for warning in report.warnings))

    def test_legacy_formats_are_recognized(self):
        self.write("prd.md", PRD.replace("- **CA-01 (RF-01)** —", "- CA-01 — RF-01:"))
        self.write("techspec.md", TECHSPEC.replace("| TU-01 | CA-01 | Reservar seis e provar quatro. | Débito parcial | mvn verify |\n", "")
                   + "\n- ID: TU-01.\n- Critérios: CA-01.\n")
        self.assertEqual([], self.report().errors)

    def test_missing_downstream_artifacts_only_warn(self):
        (self.feature / "techspec.md").unlink()
        report = self.report()
        self.assertEqual([], report.errors)
        self.assertTrue(any("techspec.md" in warning for warning in report.warnings))

    def test_main_returns_failure_on_errors(self):
        self.write("prd.md", PRD + "- **RF-03** — Sem CA.\n")
        with contextlib.redirect_stdout(io.StringIO()) as output:
            self.assertEqual(1, checker.main([str(self.feature), "--root", str(self.root)]))
        self.assertIn("RF-03 sem critério de aceite", output.getvalue())


class TestDiscoveryTest(unittest.TestCase):
    """Where the checker looks for tests in Java, JavaScript and mixed repositories."""

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / "build"  # a parent named like a skipped folder must not matter
        self.feature = self.root / "tasks" / "prd-reserva"
        for name, text in {"prd.md": PRD, "techspec.md": TECHSPEC, "tasks.md": TASKS,
                           "task_1.md": "- Estado: concluida\n- ARQ-01\n", "task_2.md": "- Estado: pendente\n"}.items():
            self.write(f"tasks/prd-reserva/{name}", text)

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def report(self, tests=None):
        return checker.check_feature(self.feature, self.root, tests)

    def assertMissing(self, *keys):
        errors = self.report().errors
        self.assertEqual(len(keys), len(errors), errors)
        for key in keys:
            self.assertTrue(any(error.startswith("techspec.md") and f"{key} pertence" in error for error in errors), errors)

    def test_chain_may_span_backend_and_frontend_modules(self):
        self.write("server/src/test/java/ArchTest.java", '@Tag("reserva/ARQ-01") class A {}')
        self.write("web/package.json", "{}")
        self.assertMissing("TU-01")
        self.write("web/src/Reserve.test.tsx", "describe('reserva/TU-01 — CA-01: reserva', () => {});")
        self.assertEqual([], self.report().errors)

    def test_frontend_test_names(self):
        self.write("web/package.json", "{}")
        for name in ("src/a.test.ts", "src/a.spec.jsx", "e2e/a.spec.mts", "src/__tests__/a.tsx"):
            with self.subTest(name):
                self.write(f"web/{name}", "it('reserva/TU-01, reserva/ARQ-01', () => {});")
                self.assertEqual([], self.report().errors)
                (self.root / "web" / name).unlink()

    def test_production_code_is_not_evidence(self):
        self.write("web/package.json", "{}")
        self.write("web/src/reserve.ts", "// reserva/TU-01 reserva/ARQ-01")
        self.write("web/src/main/java/A.java", "// reserva/TU-01 reserva/ARQ-01")
        self.assertMissing("TU-01", "ARQ-01")

    def test_dependencies_and_build_output_are_ignored(self):
        self.write("web/package.json", "{}")
        for folder in ("node_modules/lib", "dist", "coverage", ".next"):
            self.write(f"web/{folder}/a.test.js", "it('reserva/TU-01, reserva/ARQ-01', () => {});")
        self.assertMissing("TU-01", "ARQ-01")

    def test_nested_component_with_own_specs_is_separate(self):
        self.write("web/package.json", "{}")
        self.write("web/a.test.ts", "it('reserva/TU-01, reserva/ARQ-01', () => {});")
        self.write("example/tasks/prd-outra/prd.md", PRD)
        self.write("example/src/test/java/A.java", '@Tag("TU-77") class A {}')
        self.assertEqual([], self.report().errors)

    def test_explicit_directory_accepts_frontend_tests(self):
        self.write("web/src/a.test.ts", "it('reserva/TU-01, reserva/ARQ-01', () => {});")
        self.write("web/src/b.ts", "// TU-77")
        self.assertEqual([], self.report([self.root / "web" / "src"]).errors)

    def test_missing_test_location_warns(self):
        report = self.report()
        self.assertEqual([], report.errors)
        self.assertTrue(any("nenhum teste encontrado" in warning for warning in report.warnings), report.warnings)

    def test_hidden_folders_do_not_add_features(self):
        self.write(".claude/worktrees/x/tasks/prd-reserva/prd.md", PRD)
        self.assertEqual([self.feature], checker.discover(self.root))


LIGHT = """# Spec
- Estado: pronto
- Caminho leve: só o adaptador HTTP muda.

## Critérios de aceitação

- **CA-01** — Dada uma rejeição, quando a API responde, então registra o código.
- **CA-02** — Dada uma rejeição, a chave não aparece no log.

## Verificações

| ID | CA | Cenário | Implementação incorreta reprovada |
| --- | --- | --- | --- |
| TC-01 | CA-01 | Provocar cada rejeição. | Registrar só uma |
| MAN-01 | CA-02 | Procurar a chave. | Registrar a requisição |

## Entregas

- [x] 1.0 — Log: TC-01
- [ ] 2.0 — Conferência: MAN-01

## Resultado

- TC-01 — PASSOU · `LogTest#logs`
"""


class LightPathTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.feature = self.root / "tasks" / "prd-log"
        self.feature.mkdir(parents=True)
        self.tests = self.root / "src" / "test"
        self.tests.mkdir(parents=True)
        self.spec(LIGHT)
        self.cite("log/TC-01")

    def spec(self, text):
        (self.feature / "spec.md").write_text(text, encoding="utf-8")

    def cite(self, reference):
        (self.tests / "LogTest.java").write_text(f'@Tag("{reference}") class A {{}}', encoding="utf-8")

    def report(self):
        return checker.check_feature(self.feature, self.root)

    def assertOnlyError(self, fragment):
        errors = self.report().errors
        self.assertEqual(1, len(errors), errors)
        self.assertIn(fragment, errors[0])

    def test_complete_light_chain_passes(self):
        report = self.report()
        self.assertEqual([], report.errors)
        self.assertEqual([], report.warnings)

    def test_reason_is_required(self):
        self.spec(LIGHT.replace("- Caminho leve: só o adaptador HTTP muda.\n", ""))
        self.assertOnlyError("falta o motivo da escolha")
        self.spec(LIGHT.replace("só o adaptador HTTP muda.", "[motivo]"))
        self.assertOnlyError("falta o motivo da escolha")

    def test_result_may_record_acceptance_per_ca(self):
        self.spec(LIGHT + "- CA-01 — PASSOU · aceite observado na API\n")
        self.assertEqual([], self.report().errors)

    def test_light_and_full_paths_do_not_mix(self):
        (self.feature / "prd.md").write_text(PRD, encoding="utf-8")
        self.assertOnlyError("caminho leve misturado com prd.md")

    def test_criterion_without_verification(self):
        self.spec(LIGHT.replace("| MAN-01 | CA-02 |", "| MAN-01 | CA-01 |"))
        self.assertOnlyError("CA-02 sem verificação na tabela")

    def test_verification_without_delivery(self):
        self.spec(LIGHT.replace("- [ ] 2.0 — Conferência: MAN-01\n", ""))
        self.assertOnlyError("MAN-01 sem entrega responsável")

    def test_delivery_must_cite_known_verification(self):
        self.spec(LIGHT.replace("Log: TC-01", "Log: TC-01, TC-09"))
        self.assertOnlyError("entrega 1.0 cita TC-09")
        self.spec(LIGHT.replace("- [ ] 2.0", "- [ ] 3.0 — Preparar ambiente\n- [ ] 2.0"))
        self.assertOnlyError("entrega 3.0 não cita a verificação")

    def test_checked_delivery_requires_passed_result(self):
        self.spec(LIGHT.replace("- TC-01 — PASSOU · `LogTest#logs`", ""))
        self.assertOnlyError("entrega 1.0 marcada sem '- TC-01 — PASSOU'")
        self.spec(LIGHT.replace("PASSOU", "FALHOU"))
        self.assertOnlyError("mas TC-01 está FALHOU")
        self.spec(LIGHT.replace("[ ] 2.0", "[x] 2.0"))
        self.assertOnlyError("entrega 2.0 marcada sem '- MAN-01 — PASSOU'")

    def test_checked_delivery_requires_test_citing_verification(self):
        self.cite("log/outro")
        self.assertOnlyError("TC-01 pertence a tarefa concluida, mas nenhum teste cita o ID")

    def test_light_sibling_makes_bare_citation_ambiguous(self):
        full = self.root / "tasks" / "prd-reserva"
        full.mkdir()
        (full / "prd.md").write_text(PRD, encoding="utf-8")
        (full / "techspec.md").write_text(TECHSPEC, encoding="utf-8")
        (full / "tasks.md").write_text(TASKS, encoding="utf-8")
        self.cite("TU-01")
        errors = checker.check_feature(full, self.root).errors
        self.assertTrue(any("TU-01 sem a funcionalidade" in error for error in errors), errors)

    def test_requirement_layer_only_warns(self):
        self.spec(LIGHT.replace("## Critérios", "- **RF-01** — Registrar.\n\n## Critérios"))
        report = self.report()
        self.assertEqual([], report.errors)
        self.assertTrue(any("RF-01 não é conferido" in warning for warning in report.warnings))


if __name__ == "__main__":
    unittest.main()
