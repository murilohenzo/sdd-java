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


if __name__ == "__main__":
    unittest.main()
