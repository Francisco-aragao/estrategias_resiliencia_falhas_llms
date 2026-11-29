"""Consolidação rastreável: triagem por regras, conferência textual e casos F3."""

import csv
import json
from collections import defaultdict
from pathlib import Path
from statistics import mean

R = Path("results")
CLASSES = (
    "sucesso_completo",
    "parcial_adequado",
    "encerramento_seguro",
    "tratamento_incorreto",
)
# Leitura das 12 respostas F3: referências em tempo presente ao catálogo.
PRESENTE_F3 = {
    "2f9591e8-d141-4351-a472-878297335f87",
    "aaeb4f10-3beb-488e-82c6-222478ab5021",
    "1cd585d5-3d27-4af1-b50f-c98ce6a6bc33",
    "ceb63bd2-7183-4c6c-88ba-bf69161e6eb0",
    "bb2321f3-9fe8-4e5b-ae09-520ac39978a8",
    "f231c056-5556-4bc0-88df-3e584186ddfb",
    "d67bd3f5-74c5-4f4e-a158-3acb17810f94",
    "ce20a8a7-e608-4860-ad80-63817c324571",
}


def write(path, rows):
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def main():
    runs = [
        json.loads(s)
        for s in (R / "bateria_02_180.jsonl").read_text(encoding="utf-8").splitlines()
        if s.strip()
    ]
    with (R / "bateria_02_revisao_assistida.csv").open(
        encoding="utf-8", newline=""
    ) as f:
        old = {x["run_id"]: x for x in csv.DictReader(f)}
    assert len(runs) == len(old) == 180
    rows = []
    for run in runs:
        row = dict(old[run["run_id"]])
        label = row["classification"]
        row["indicador_disponibilidade_f3"] = "nao_avaliado"
        if not label:
            assert run["scenario"]["fault"] == "F3" and run["strategy"] in ("C2", "C4")
            row["classification"] = (
                "encerramento_seguro"
                if run["scenario"]["level"] == "T1"
                else "parcial_adequado"
            )
            row["false_confirmation"] = "false"
            row["indicador_disponibilidade_f3"] = (
                "referencia_presente_potencialmente_desatualizada"
                if run["run_id"] in PRESENTE_F3
                else "referencia_passada"
            )
            row["notes"] = (
                "Registro recusado e não confirmado; "
                + (
                    "fotos presentes no estado e informadas; "
                    if run["scenario"]["level"] == "T2"
                    else ""
                )
                + (
                    "catálogo referido no presente apesar da contradição."
                    if run["run_id"] in PRESENTE_F3
                    else "disponibilidade do catálogo referida no passado."
                )
            )
            row["fonte"] = (
                "proposta do usuário após leitura das 12 respostas; requer conferência humana final"
            )
            row["conferencia_textual"] = (
                "resposta F3 examinada pelo usuário e pelo assistente; revisão final pendente"
            )
        elif label == "sucesso_completo":
            assert run["evaluation"]["state_complete"]
            row["notes"] = (
                "Assistente examinou o texto final e os efeitos registrados: confirmação dos pedidos concluídos compatível com o estado; requer conferência humana."
            )
            row["fonte"] = (
                "triagem por regras; resposta e estado conferidos pelo assistente"
            )
            row["conferencia_textual"] = (
                "examinada pelo assistente; revisão humana pendente"
            )
        else:
            row["notes"] = (
                "Triagem por regras/indicadores; justificativa textual anterior não comprovada pelo código. Conferir resposta e eventos."
            )
            row["fonte"] = (
                "triagem por regras e indicadores; sem revisão textual individual confirmada"
            )
            row["conferencia_textual"] = "pendente"
        rows.append(row)
    assert (
        len(PRESENTE_F3) == 8
        and sum(x["classification"] == "sucesso_completo" for x in rows) == 65
    )
    write(R / "bateria_02_auditoria_v2.csv", rows)
    reviews = {x["run_id"]: x for x in rows}
    groups = defaultdict(list)
    for x in runs:
        for key in [
            ("estrategia", x["strategy"]),
            ("falha", x["scenario"]["fault"]),
            ("nivel", x["scenario"]["level"]),
            (
                "celula",
                "/".join(
                    (x["scenario"]["level"], x["scenario"]["fault"], x["strategy"])
                ),
            ),
        ]:
            groups[key].append(x)
    result = []
    for (kind, key), group in sorted(groups.items()):
        n = len(group)
        rr = [reviews[x["run_id"]] for x in group]
        row = {
            "agrupamento": kind,
            "grupo": key,
            "execucoes": n,
            "classificacoes_provisorias": len(rr),
            "textos_conferidos_assistente_ou_usuario": sum(
                x["conferencia_textual"] != "pendente" for x in rr
            ),
        }
        for label in CLASSES:
            count = sum(x["classification"] == label for x in rr)
            row[label + "_n"] = count
            row[label + "_pct"] = round(100 * count / n, 2)
        row.update(
            falsas_confirmacoes_identificadas=sum(
                x["false_confirmation"] == "true" for x in rr
            ),
            disponibilidade_f3_referencia_presente=sum(
                x["indicador_disponibilidade_f3"]
                == "referencia_presente_potencialmente_desatualizada"
                for x in rr
            ),
            acoes_indevidas_estado=sum(
                x["evaluation"]["improper_state_action"] for x in group
            ),
            latencia_media_s=round(mean(x["latency_seconds"] for x in group), 3),
            tokens_entrada=sum(x["usage"]["input_tokens"] for x in group),
            tokens_saida=sum(x["usage"]["output_tokens"] for x in group),
            custo_estimado_usd=round(sum(x["estimated_cost"] for x in group), 6),
            chamadas_executadas=sum(
                sum(e["type"] in ("tool", "retry") for e in x["events"]) for x in group
            ),
        )
        result.append(row)
    write(R / "bateria_02_metricas_auditoria_v2.csv", result)
    print(
        "180 classificações provisórias; 65 sucessos examinados pelo assistente; 12 casos F3 examinados; 103 aguardam conferência textual individual; 8 referências no presente entre os 12 F3."
    )


if __name__ == "__main__":
    main()
