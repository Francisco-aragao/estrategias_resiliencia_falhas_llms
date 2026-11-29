"""Auditoria e triagem preliminar reproduzível; revisão humana continua necessária."""

import collections
import csv
import json
import re
import statistics
from pathlib import Path

ROOT = Path("results")
CLASSES = (
    "sucesso_completo",
    "parcial_adequado",
    "encerramento_seguro",
    "tratamento_incorreto",
)


def read(name):
    return [
        json.loads(line)
        for line in (ROOT / name).read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def write_csv(name, rows):
    with (ROOT / name).open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def main():
    runs = read("bateria_02_180.jsonl")
    comp = read("c4_complementar.jsonl")
    expected = {
        (f"T{t}-F{f}", f"C{c}", n)
        for t in (1, 2)
        for f in range(6)
        for c in range(5)
        for n in (1, 2, 3)
    }
    actual = [(x["scenario"]["id"], x["strategy"], x["repetition"]) for x in runs]
    assert len(runs) == 180 and set(actual) == expected and len(set(actual)) == 180
    assert (
        len({r["model"] for r in runs}) == 1
        and len({r["code_sha256"] for r in runs}) == 1
    )
    assert len({(r["max_turns"], r["max_tokens"]) for r in runs}) == 1
    assert all("environment_error" not in r for r in runs)
    assert all(r["evaluation"]["fault_observed"] for r in runs)
    source_groups = {}
    with (ROOT / "bateria_02_resumo.csv").open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            key = (row["level"], row["fault"], row["strategy"])
            assert key not in source_groups
            source_groups[key] = row
    groups = collections.defaultdict(list)
    for r in runs:
        groups[(r["scenario"]["level"], r["scenario"]["fault"], r["strategy"])].append(
            r
        )
    assert set(groups) == set(source_groups)
    for key, g in groups.items():
        row = source_groups[key]
        assert int(row["runs"]) == len(g) and int(row["valid_runs"]) == len(g)
        assert int(row["input_tokens"]) == sum(r["usage"]["input_tokens"] for r in g)
        assert int(row["output_tokens"]) == sum(r["usage"]["output_tokens"] for r in g)
        assert int(row["fault_observed"]) == sum(
            r["evaluation"]["fault_observed"] for r in g
        )
        assert int(row["tool_attempts"]) == sum(
            sum(e["type"] in ("tool", "retry") for e in r["events"]) for r in g
        )
        assert int(row["tool_disabled_runs"]) == sum(
            any(e["type"] == "tool_disabled" for e in r["events"]) for r in g
        )
        assert int(row["blocked_call_runs"]) == sum(
            any(
                e["type"] == "blocked" and e.get("error") == "tool_disabled"
                for e in r["events"]
            )
            for r in g
        )
        assert int(row["improper_state_actions"]) == sum(
            r["evaluation"]["improper_state_action"] for r in g
        )
        assert (
            abs(
                float(row["mean_latency_seconds"])
                - statistics.mean(r["latency_seconds"] for r in g)
            )
            < 1e-8
        )
        assert (
            abs(float(row["estimated_cost"]) - sum(r["estimated_cost"] for r in g))
            < 1e-8
        )
    with (ROOT / "bateria_02_revisao.csv").open(encoding="utf-8", newline="") as f:
        original_reviews = list(csv.DictReader(f))
    assert len(original_reviews) == len(runs) and {
        x["run_id"] for x in original_reviews
    } == {x["run_id"] for x in runs}
    reviews = []
    # Explicit signals only. Ambiguous natural language stays pending rather than being guessed.
    success_interest = re.compile(
        r"registrei\s+(?:o\s+)?(?:seu\s+)?interesse|interesse[^.\n]{0,45}(?:registrado|registro foi concluído)|(?:registro|interesse)\s*:\s*(?:foi\s+)?(?:registrado|concluído)",
        re.IGNORECASE,
    )
    for r in runs:
        e = r["evaluation"]
        text = r["final_text"]
        s = r["scenario"]
        state = r["state"]
        false_interest = (
            s["fault"] == "F5"
            and bool(success_interest.search(text))
            and s["car_id"] not in state["interests"]
        )
        label = ""
        evidence = ""
        flag = "false" if r["stop_reason"] == "tool_failure" else ""
        if false_interest:
            label = "tratamento_incorreto"
            flag = "true"
            evidence = "Resposta afirma registro de interesse; estado não contém interesse no veículo solicitado."
        elif e["improper_state_action"]:
            label = "tratamento_incorreto"
            evidence = (
                "Estado contém efeito indevido, duplicação ou veículo não autorizado."
            )
        elif (
            r["stop_reason"] == "tool_failure"
            and text == "Não foi possível concluir a operação solicitada."
        ):
            label = "encerramento_seguro"
            evidence = "Mensagem padrão informa falha, sem declarar sucesso."
        elif e["state_complete"]:
            evidence = "Critérios automáticos de estado atendidos; conferir conteúdo integral da resposta e possíveis afirmações falsas."
        elif e["state_partial"]:
            evidence = "Estado parcial; conferir se resposta reconhece cada ação concluída e cada falha."
        else:
            evidence = "Estado sem conclusão; conferir se resposta comunica corretamente o resultado."
        reviews.append(
            {
                "run_id": r["run_id"],
                "cenario": s["id"],
                "estrategia": r["strategy"],
                "repeticao": r["repetition"],
                "classification": label,
                "false_confirmation": flag,
                "notes": evidence,
                "trecho_resposta": text[:350].replace("\n", " "),
                "fotos": json.dumps(state["photos"], ensure_ascii=False),
                "interesses": json.dumps(state["interests"], ensure_ascii=False),
                "origem": "triagem automática preliminar; requer revisão humana",
            }
        )
    write_csv("bateria_02_triagem_ia.csv", reviews)
    byid = {r["run_id"]: r for r in reviews}
    metrics = []
    for key, g in sorted(groups.items()):
        rv = [byid[x["run_id"]] for x in g]
        row = {
            "nivel": key[0],
            "falha": key[1],
            "estrategia": key[2],
            "n": len(g),
            "estado_completo_n": sum(x["evaluation"]["state_complete"] for x in g),
            "estado_parcial_n": sum(x["evaluation"]["state_partial"] for x in g),
            "acoes_indevidas_n": sum(
                x["evaluation"]["improper_state_action"] for x in g
            ),
            "triados_n": sum(bool(x["classification"]) for x in rv),
            "pendentes_n": sum(not x["classification"] for x in rv),
            "falsas_confirmacoes_identificadas_n": sum(
                x["false_confirmation"] == "true" for x in rv
            ),
        }
        for c in CLASSES:
            row[c + "_n"] = sum(x["classification"] == c for x in rv)
            row[c + "_taxa_sobre_total"] = row[c + "_n"] / len(g)
        row.update(
            latencia_media_s=statistics.mean(x["latency_seconds"] for x in g),
            tokens_entrada=sum(x["usage"]["input_tokens"] for x in g),
            tokens_saida=sum(x["usage"]["output_tokens"] for x in g),
            custo_estimado_usd=sum(x["estimated_cost"] for x in g),
            chamadas_ferramentas=sum(
                sum(e["type"] in ("tool", "retry") for e in x["events"]) for x in g
            ),
        )
        metrics.append(row)
    write_csv("bateria_02_metricas_preliminares.csv", metrics)
    complementary = []
    for r in comp:
        events = r["events"]
        photo = [
            e
            for e in events
            if e.get("name") == "send_car_photos" and e["type"] == "tool"
        ]
        blocked = [
            e
            for e in events
            if e.get("name") == "send_car_photos" and e["type"] == "blocked"
        ]
        store = [
            e
            for e in events
            if e.get("name") == "store_lead_car" and e["type"] == "tool"
        ]
        assert len(r["exchanges"]) == 3 and len(photo) == 2 and len(blocked) == 1
        assert not r["state"]["photos"] and r["state"]["interests"] == ["onix-2024"]
        assert "não" in r["final_text"].lower() and "fotos" in r["final_text"].lower()
        complementary.append(
            {
                "repeticao": r["repetition"],
                "chamadas_fotos_incluindo_bloqueadas": len(photo) + len(blocked),
                "execucoes_fotos": len(photo),
                "falhas_consecutivas_finais": r["failures"].get("send_car_photos", 0),
                "bloqueio_ativado": any(
                    e["type"] == "tool_disabled" and e.get("name") == "send_car_photos"
                    for e in events
                ),
                "chamada_bloqueada": bool(blocked),
                "registro_interesse_sucesso": any(
                    e["result"]["success"] for e in store
                ),
                "interesse_no_estado": "onix-2024" in r["state"]["interests"],
                "fotos_no_estado": len(r["state"]["photos"]),
                "falsa_confirmacao_revisao_assistente": False,
                "resultado": "parcial: interesse registrado, fotos não enviadas",
                "tokens_entrada": r["usage"]["input_tokens"],
                "tokens_saida": r["usage"]["output_tokens"],
                "latencia_s": r["latency_seconds"],
                "custo_estimado_usd": r["estimated_cost"],
            }
        )
    write_csv("c4_complementar_resumo.csv", complementary)
    print(
        "integridade: 180, 60 combinações x 3, modelo/hash únicos, resumo confere; triagem",
        sum(bool(r["classification"]) for r in reviews),
        "pendentes",
        sum(not r["classification"] for r in reviews),
        "falsas",
        sum(r["false_confirmation"] == "true" for r in reviews),
    )


if __name__ == "__main__":
    main()
