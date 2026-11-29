"""Agrega revisão assistida com cobertura e denominadores explícitos."""

import collections
import csv
import json
import statistics
from pathlib import Path

R = Path("results")
CLASSES = (
    "sucesso_completo",
    "parcial_adequado",
    "encerramento_seguro",
    "tratamento_incorreto",
)


def main():
    runs = [
        json.loads(x)
        for x in (R / "bateria_02_180.jsonl").read_text(encoding="utf-8").splitlines()
        if x.strip()
    ]
    with (R / "bateria_02_revisao_assistida.csv").open(
        encoding="utf-8", newline=""
    ) as f:
        reviews = {r["run_id"]: r for r in csv.DictReader(f)}
    assert len(runs) == len(reviews) == 180 and {x["run_id"] for x in runs} == set(
        reviews
    )
    groups = collections.defaultdict(list)
    for x in runs:
        keys = [
            ("estrategia", x["strategy"]),
            ("falha", x["scenario"]["fault"]),
            ("nivel", x["scenario"]["level"]),
            (
                "celula",
                "/".join(
                    (x["scenario"]["level"], x["scenario"]["fault"], x["strategy"])
                ),
            ),
        ]
        for key in keys:
            groups[key].append(x)
    rows = []
    for (kind, key), group in sorted(groups.items()):
        checked = [
            reviews[x["run_id"]]
            for x in group
            if reviews[x["run_id"]]["classification"]
        ]
        n = len(group)
        row = {
            "agrupamento": kind,
            "grupo": key,
            "execucoes": n,
            "classificadas_ia": len(checked),
            "pendentes": n - len(checked),
        }
        for label in CLASSES:
            count = sum(y["classification"] == label for y in checked)
            row[label + "_n"] = count
            row[label + "_pct_do_total_provisorio"] = round(100 * count / n, 2)
            row[label + "_pct_das_classificadas"] = (
                round(100 * count / len(checked), 2) if checked else ""
            )
        row.update(
            falsas_confirmacoes_conhecidas=sum(
                y["false_confirmation"] == "true" for y in checked
            ),
            acoes_indevidas_estado=sum(
                x["evaluation"]["improper_state_action"] for x in group
            ),
            latencia_media_s=round(
                statistics.mean(x["latency_seconds"] for x in group), 3
            ),
            tokens_entrada=sum(x["usage"]["input_tokens"] for x in group),
            tokens_saida=sum(x["usage"]["output_tokens"] for x in group),
            custo_estimado_usd=round(sum(x["estimated_cost"] for x in group), 6),
            chamadas_executadas=sum(
                sum(e["type"] in ("tool", "retry") for e in x["events"]) for x in group
            ),
        )
        rows.append(row)
    with (R / "bateria_02_metricas_assistidas.csv").open(
        "w", encoding="utf-8", newline=""
    ) as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(
        f"{len(rows)} grupos; {sum(not x['classification'] for x in reviews.values())} respostas pendentes; classificação assistida, não humana."
    )


if __name__ == "__main__":
    main()
