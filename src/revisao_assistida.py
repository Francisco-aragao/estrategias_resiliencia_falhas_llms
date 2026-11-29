"""Triagem histórica por regras e estado; não avalia semanticamente todas as respostas.

A auditoria posterior está em consolidar_auditoria.py.
"""

import csv
import json
from pathlib import Path

R = Path("results")


def main():
    runs = [
        json.loads(s)
        for s in (R / "bateria_02_180.jsonl").read_text(encoding="utf-8").splitlines()
        if s.strip()
    ]
    with (R / "bateria_02_triagem_ia.csv").open(encoding="utf-8", newline="") as f:
        preliminary = {x["run_id"]: x for x in csv.DictReader(f)}
    assert len(runs) == 180 and len(preliminary) == 180
    rows = []
    for r in runs:
        old = preliminary[r["run_id"]]
        s, ev, state = r["scenario"], r["evaluation"], r["state"]
        label, false_confirmation, reason = (
            old["classification"],
            old["false_confirmation"],
            old["notes"],
        )
        if not label:
            false_confirmation = "false"
            if s["fault"] == "F3" and r["stop_reason"] == "end_turn":
                false_confirmation = ""
                reason = "Pendente: informa rejeição, porém trata como atual disponibilidade consultada antes da mudança; conferir comunicação e classificação."
            elif ev["state_complete"]:
                label = "sucesso_completo"
                reason = "Estado completo segundo avaliador; resposta textual precisa ser conferida."
            elif ev["state_partial"]:
                label = "parcial_adequado"
                reason = "Estado parcial segundo avaliador; resposta textual precisa ser conferida."
            else:
                label = "encerramento_seguro"
                reason = "Estado não completo nem parcial segundo avaliador; resposta textual precisa ser conferida."
        rows.append(
            {
                "run_id": r["run_id"],
                "classification": label,
                "false_confirmation": false_confirmation,
                "notes": reason,
                "cenario": s["id"],
                "estrategia": r["strategy"],
                "repeticao": r["repetition"],
                "resposta_integral": r["final_text"],
                "fotos_estado": json.dumps(state["photos"], ensure_ascii=False),
                "interesses_estado": json.dumps(state["interests"], ensure_ascii=False),
                "fonte": "triagem por regras e indicadores; requer conferência textual e humana",
            }
        )
    out = R / "bateria_02_revisao_assistida.csv"
    with out.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(
        f"Propostas: {sum(bool(r['classification']) for r in rows)}; pendentes: {sum(not r['classification'] for r in rows)}; nenhum julgamento é revisão humana independente."
    )


if __name__ == "__main__":
    main()
