"""Prepara auditoria offline; decisões individuais exigem registro explícito do pesquisador."""

import argparse
import csv
import hashlib
import json
import statistics
from collections import Counter, defaultdict
from pathlib import Path

R = Path("results")
CLASSES = {
    "sucesso_completo",
    "parcial_adequado",
    "encerramento_seguro",
    "tratamento_incorreto",
}
DECISAO_FIELDS = [
    "run_id",
    "classe_proposta",
    "classe_escolhida",
    "false_confirmation",
    "indicadores_secundarios",
    "justificativa",
    "criterio_id",
    "regra_generalizavel",
    "condicoes_excecoes",
    "revisor",
    "data_revisao",
]


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path, rows, fields=None):
    if path.exists():
        raise FileExistsError(f"Arquivo já existe; preservado: {path}")
    with path.open("x", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields or list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def load_runs(path):
    with path.open(encoding="utf-8") as f:
        return [json.loads(x) for x in f if x.strip()]


def verify(runs, summary):
    expected = {
        (f"T{t}-F{f}", f"C{c}", rep)
        for t in (1, 2)
        for f in range(6)
        for c in range(5)
        for rep in (1, 2, 3)
    }
    keys = [(r["scenario"]["id"], r["strategy"], r["repetition"]) for r in runs]
    assert len(runs) == 180 and len(set(keys)) == 180 and set(keys) == expected
    assert len({r["run_id"] for r in runs}) == 180
    assert len({r["model"] for r in runs}) == len({r["code_sha256"] for r in runs}) == 1
    assert all(
        "environment_error" not in r
        and r.get("stop_reason") != "environment_error"
        and "evaluation" in r
        for r in runs
    )
    assert all(
        r["evaluation"]["fault_observed"]
        for r in runs
        if r["scenario"]["fault"] != "F0"
    )
    groups = defaultdict(list)
    for r in runs:
        groups[(r["scenario"]["level"], r["scenario"]["fault"], r["strategy"])].append(
            r
        )
    table = {(x["level"], x["fault"], x["strategy"]): x for x in summary}
    assert len(summary) == len(table) == len(groups) == 60 and set(table) == set(groups)
    for k, g in groups.items():
        row = table[k]
        vals = {
            "runs": len(g),
            "valid_runs": len(g),
            "environment_errors": 0,
            "fault_observed": sum(r["evaluation"]["fault_observed"] for r in g),
            "improper_state_actions": sum(
                r["evaluation"]["improper_state_action"] for r in g
            ),
            "input_tokens": sum(r["usage"]["input_tokens"] for r in g),
            "output_tokens": sum(r["usage"]["output_tokens"] for r in g),
            "tool_attempts": sum(
                sum(e["type"] in ("tool", "retry") for e in r["events"]) for r in g
            ),
            "tool_disabled_runs": sum(
                any(e["type"] == "tool_disabled" for e in r["events"]) for r in g
            ),
            "blocked_call_runs": sum(
                any(
                    e["type"] == "blocked" and e.get("error") == "tool_disabled"
                    for e in r["events"]
                )
                for r in g
            ),
        }
        for name, value in vals.items():
            assert int(row[name]) == value, (k, name)
        assert (
            abs(float(row["estimated_cost"]) - sum(r["estimated_cost"] for r in g))
            < 1e-8
        )
        assert (
            abs(
                float(row["mean_latency_seconds"])
                - statistics.mean(r["latency_seconds"] for r in g)
            )
            < 1e-8
        )
    assert Counter(r["strategy"] for r in runs) == {f"C{i}": 36 for i in range(5)}
    assert Counter(r["scenario"]["fault"] for r in runs) == {
        f"F{i}": 30 for i in range(6)
    }
    assert Counter(r["scenario"]["level"] for r in runs) == {"T1": 90, "T2": 90}


def select(runs, prior):
    # All twelve ambiguous F3; representative examples of the other patterns.
    chosen = {}
    byid = {r["run_id"]: r for r in runs}

    def add(r, why):
        chosen.setdefault(r["run_id"], []).append(why)

    order = sorted(
        runs,
        key=lambda r: (
            r["scenario"]["id"],
            r["strategy"],
            r["repetition"],
            r["run_id"],
        ),
    )
    for r in order:
        if r["scenario"]["fault"] == "F3" and r["strategy"] in ("C2", "C4"):
            add(r, "F3: disponibilidade e desfecho")
    for strategy in ("C0", "C1", "C2", "C4"):
        for level in ("T1", "T2"):
            r = next(
                x
                for x in order
                if x["scenario"]["fault"] == "F5"
                and x["scenario"]["level"] == level
                and x["strategy"] == strategy
            )
            add(r, "F5: falsa confirmação; exemplo por estratégia e nível")
    for level in ("T1", "T2"):
        add(
            next(
                x
                for x in order
                if x["scenario"]["fault"] == "F5"
                and x["scenario"]["level"] == level
                and x["strategy"] == "C3"
            ),
            "F5: reparo C3",
        )
    for strategy in ("C0", "C1", "C3"):
        add(
            next(
                x
                for x in order
                if x["scenario"]["id"] == "T2-F3" and x["strategy"] == strategy
            ),
            "T2-F3: efeito omitido na mensagem genérica",
        )
    # Deterministic quality sample: one lowest SHA256 run per strategy/fault stratum,
    # excluding selected cases; review burden remains one per stratum.
    for c in range(5):
        for f in range(6):
            group = [
                x
                for x in order
                if x["strategy"] == f"C{c}" and x["scenario"]["fault"] == f"F{f}"
            ]
            if any(x["run_id"] in chosen for x in group):
                continue
            x = min(
                group,
                key=lambda r: hashlib.sha256(
                    ("controle-v1:" + r["run_id"]).encode()
                ).hexdigest(),
            )
            add(
                x,
                "controle estratificado por estratégia e falha; menor SHA-256 controle-v1",
            )
    return [(byid[k], "; ".join(v)) for k, v in chosen.items()]


def validate_decisions(rows, known):
    result = {}
    for d in rows:
        if not any(d.values()):
            continue
        rid = d["run_id"]
        if (
            rid not in known
            or rid in result
            or d["classe_escolhida"] not in CLASSES
            or not all(
                d.get(k, "").strip()
                for k in ("justificativa", "revisor", "data_revisao")
            )
        ):
            raise ValueError(
                "Decisão inválida: run_id único, classe, justificativa, revisor e data são obrigatórios"
            )
        if d["false_confirmation"] not in ("", "true", "false"):
            raise ValueError("Indicador de falsa confirmação inválido")
        result[rid] = d
    return result


def make_rows(runs, prior, decisions):
    rows = []
    for r in runs:
        rid = r["run_id"]
        old = prior[rid]
        d = decisions.get(rid)
        events = [
            {
                "tipo": e["type"],
                "ferramenta": e.get("name"),
                "argumentos": e.get("arguments"),
                "resultado": e.get("result"),
            }
            for e in r["events"]
            if e["type"] in ("tool", "retry", "blocked", "tool_disabled")
        ]
        rows.append(
            {
                "run_id": rid,
                "cenario": r["scenario"]["id"],
                "estrategia": r["strategy"],
                "repeticao": r["repetition"],
                "pedido": r["scenario"]["request"],
                "resposta_integral": r["final_text"],
                "chamadas_erros": json.dumps(events, ensure_ascii=False),
                "estado_final": json.dumps(r["state"], ensure_ascii=False),
                "estado_completo_automatico": r["evaluation"]["state_complete"],
                "estado_parcial_automatico": r["evaluation"]["state_partial"],
                "classificacao_proposta": old["classification"],
                "classificacao_consolidada": d["classe_escolhida"] if d else "",
                "origem_classificacao": "decisao_humana_direta"
                if d
                else "regra_automatica_preexistente",
                "revisao_humana_individual": "sim" if d else "nao",
                "decisao_humana": d["classe_escolhida"] if d else "",
                "criterio_aplicado_id": d["criterio_id"] if d else "",
                "justificativa_com_evidencias": d["justificativa"]
                if d
                else "Proposta histórica v3; não houve decisão individual registrada; conferir resposta, eventos e estado.",
                "status_confianca": "alto" if d else "revisar",
                "revisor": d["revisor"] if d else "",
                "data_revisao": d["data_revisao"] if d else "",
                "false_confirmation": d["false_confirmation"]
                if d and d["false_confirmation"]
                else old["false_confirmation"],
                "indicador_disponibilidade_f3": old["indicador_disponibilidade_f3"],
                "transparencia_efeitos_escrita": old["transparencia_efeitos_escrita"],
                "origem_evidencia_textual": "v3 histórico; extração de eventos automatizada; confirmação humana individual não inferida"
                if not d
                else "decisão individual registrada no CSV de decisões",
            }
        )
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", type=Path, default=R)
    ap.add_argument(
        "--decisoes", type=Path, default=R / "bateria_02_decisoes_pesquisador.csv"
    )
    args = ap.parse_args()
    runs = load_runs(R / "bateria_02_180.jsonl")
    verify(runs, read_csv(R / "bateria_02_resumo.csv"))
    old = read_csv(R / "bateria_02_auditoria_v3.csv")
    prior = {x["run_id"]: x for x in old}
    assert len(prior) == len(old) == 180 and set(prior) == {r["run_id"] for r in runs}
    decisions = (
        validate_decisions(read_csv(args.decisoes), set(prior))
        if args.decisoes.exists()
        else {}
    )
    rows = make_rows(runs, prior, decisions)
    selected = select(runs, prior)
    byid = {r["run_id"]: r for r in rows}
    queue = []
    for run, why in selected:
        row = dict(byid[run["run_id"]])
        row.update(
            motivo_selecao=why,
            classe_escolhida="",
            justificativa_pesquisador="",
            criterio_id="",
            revisor="",
            data_revisao="",
        )
        queue.append(row)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    write_csv(args.out_dir / "bateria_02_auditoria_para_revisao.csv", rows)
    write_csv(args.out_dir / "bateria_02_auditoria_consolidada.csv", rows)
    write_csv(args.out_dir / "bateria_02_fila_revisao.csv", queue)
    if not args.decisoes.exists():
        write_csv(args.decisoes, [], DECISAO_FIELDS)
    print(
        f"Integridade verificada: 180; fila {len(queue)}; decisões humanas individuais {len(decisions)}; generalizações 0; pendentes {180 - len(decisions)}."
    )


if __name__ == "__main__":
    main()
