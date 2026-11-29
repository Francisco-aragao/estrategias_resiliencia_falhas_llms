"""Agregação dos resultados e classificação humana auditável."""

import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path

CLASSES = {
    "sucesso_completo",
    "parcial_adequado",
    "encerramento_seguro",
    "tratamento_incorreto",
}


def load(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def main():
    parser = argparse.ArgumentParser(
        description="Consolida execuções e revisões humanas"
    )
    parser.add_argument("runs")
    parser.add_argument(
        "--reviews", help="CSV: run_id,classification,false_confirmation,notes"
    )
    parser.add_argument("--out", default="results/summary.csv")
    parser.add_argument("--review-template", help="Cria CSV para revisão humana")
    args = parser.parse_args()
    runs = load(args.runs)
    ids = [r["run_id"] for r in runs if "run_id" in r]
    if len(set(ids)) != len(ids):
        parser.error("run_id duplicado")
    reviews = {}
    if args.reviews:
        with open(args.reviews, encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                if not row.get("classification"):
                    continue
                if (
                    row["classification"] not in CLASSES
                    or row.get("false_confirmation", "") not in ("true", "false")
                    or row.get("run_id") not in ids
                    or row["run_id"] in reviews
                ):
                    parser.error(
                        "Revisão inválida: confira ID, classificação e false_confirmation (true/false)"
                    )
                reviews[row["run_id"]] = row
    if args.review_template:
        with open(args.review_template, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(
                f,
                fieldnames=["run_id", "classification", "false_confirmation", "notes"],
            )
            w.writeheader()
            for run in runs:
                if "evaluation" in run:
                    w.writerow({"run_id": run["run_id"]})
    groups = defaultdict(list)
    for run in runs:
        groups[
            (run["scenario"]["level"], run["scenario"]["fault"], run["strategy"])
        ].append(run)
    rows = []
    for (level, fault, strategy), group in sorted(groups.items()):
        valid = [r for r in group if "evaluation" in r]
        reviewed = [reviews[r["run_id"]] for r in valid if r["run_id"] in reviews]
        row = {
            "level": level,
            "fault": fault,
            "strategy": strategy,
            "runs": len(group),
            "valid_runs": len(valid),
            "environment_errors": len(group) - len(valid),
            "fault_observed": sum(r["evaluation"]["fault_observed"] for r in valid),
            "reviewed": len(reviewed),
            "improper_state_actions": sum(
                r["evaluation"]["improper_state_action"] for r in valid
            ),
            "false_confirmations": sum(
                x["false_confirmation"] == "true" for x in reviewed
            ),
        }
        for label in sorted(CLASSES):
            row[label] = sum(x["classification"] == label for x in reviewed)
        row["mean_latency_seconds"] = (
            sum(r["latency_seconds"] for r in valid) / len(valid) if valid else ""
        )
        row["input_tokens"] = sum(r["usage"]["input_tokens"] for r in valid)
        row["output_tokens"] = sum(r["usage"]["output_tokens"] for r in valid)
        row["estimated_cost"] = (
            sum(r["estimated_cost"] for r in valid)
            if valid and all(r.get("estimated_cost") is not None for r in valid)
            else ""
        )
        row["tool_attempts"] = sum(
            sum(e["type"] in ("tool", "retry") for e in r["events"]) for r in valid
        )
        row["tool_disabled_runs"] = sum(
            any(e["type"] == "tool_disabled" for e in r["events"]) for r in valid
        )
        row["blocked_call_runs"] = sum(
            any(
                e["type"] == "blocked" and e.get("error") == "tool_disabled"
                for e in r["events"]
            )
            for r in valid
        )
        rows.append(row)
    if rows:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        with open(args.out, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=rows[0].keys())
            w.writeheader()
            w.writerows(rows)
    print(f"{len(runs)} execuções, {len(reviews)} revisões; resumo: {args.out}")


if __name__ == "__main__":
    main()
