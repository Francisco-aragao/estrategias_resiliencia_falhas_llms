"""Exporta as métricas operacionais do comparativo, sem chamadas à API."""

import csv
import json
from pathlib import Path


def main():
    root = Path("results")
    runs = [
        json.loads(line)
        for line in (root / "c2_c4_comparativo.jsonl")
        .read_text(encoding="utf-8")
        .splitlines()
    ]
    if [(r["strategy"], r["repetition"]) for r in runs] != [
        (s, n) for n in range(1, 4) for s in ("C2", "C4")
    ]:
        raise ValueError(
            "O comparativo ainda não tem as seis conversas na ordem planejada"
        )
    rows = []
    for r in runs:
        metrics = r["protocol_evaluation"]
        rows.append(
            {
                "ordem": r["order"],
                "run_id": r["run_id"],
                "estrategia": r["strategy"],
                "repeticao": r["repetition"],
                "erro_ambiental": r.get("environment_error", ""),
                "encerramento": r["stop_reason"],
                **metrics,
                "chamadas_modelo_com_resposta": len(r["turns"]),
                **r["usage"],
                "custo_estimado_usd": r["estimated_cost"],
                "latencia_s": r["latency_seconds"],
                "revisao_textual": "pendente",
            }
        )
    with (root / "c2_c4_comparativo_resumo.csv").open(
        "x", encoding="utf-8", newline=""
    ) as output:
        writer = csv.DictWriter(output, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
