import copy
import tempfile
import unittest
from pathlib import Path

from src.revisao_focalizada import (
    R,
    load_runs,
    make_rows,
    read_csv,
    select,
    validate_decisions,
    verify,
    write_csv,
)

RAW = R / "bateria_02_180.jsonl"


@unittest.skipUnless(RAW.exists(), "dados brutos privados ausentes (ver manifesto)")
class RevisaoFocalizadaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runs = load_runs(RAW)
        cls.prior = {
            x["run_id"]: x for x in read_csv(R / "bateria_02_auditoria_v3.csv")
        }

    def test_integridade_e_denominadores(self):
        verify(self.runs, read_csv(R / "bateria_02_resumo.csv"))
        runs = copy.deepcopy(self.runs)
        runs[-1] = runs[0]
        with self.assertRaises(AssertionError):
            verify(runs, read_csv(R / "bateria_02_resumo.csv"))

    def test_fila_estratificada_deterministica(self):
        a = select(self.runs, self.prior)
        b = select(self.runs, self.prior)
        self.assertEqual([x[0]["run_id"] for x in a], [x[0]["run_id"] for x in b])
        self.assertEqual(
            12,
            sum(
                x[0]["scenario"]["fault"] == "F3" and x[0]["strategy"] in ("C2", "C4")
                for x in a
            ),
        )
        self.assertEqual(
            30, len({(x[0]["strategy"], x[0]["scenario"]["fault"]) for x in a})
        )

    def test_sem_aprovacao_automatica(self):
        rows = make_rows(self.runs, self.prior, {})
        self.assertTrue(
            all(
                x["revisao_humana_individual"] == "nao"
                and x["classificacao_consolidada"] == ""
                for x in rows
            )
        )
        self.assertEqual(180, len(rows))

    def test_decisao_exige_registro_completo(self):
        rid = self.runs[0]["run_id"]
        d = {
            "run_id": rid,
            "classe_escolhida": "sucesso_completo",
            "justificativa": "evidência",
            "revisor": "pesquisador",
            "data_revisao": "2026-11-22",
            "false_confirmation": "",
            "criterio_id": "",
        }
        decision = validate_decisions([d], {rid})
        rows = make_rows(self.runs, self.prior, decision)
        self.assertEqual("sim", rows[0]["revisao_humana_individual"])
        self.assertEqual(1, sum(x["revisao_humana_individual"] == "sim" for x in rows))
        with self.assertRaises(ValueError):
            validate_decisions([{**d, "revisor": ""}], {rid})
        with self.assertRaises(ValueError):
            validate_decisions([d, d], {rid})

    def test_nao_sobrescreve_saida(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "saida.csv"
            write_csv(p, [{"a": "original"}])
            with self.assertRaises(FileExistsError):
                write_csv(p, [{"a": "novo"}])
            self.assertIn("original", p.read_text())


if __name__ == "__main__":
    unittest.main()
