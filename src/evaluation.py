"""Avaliação independente do estado; a resposta textual requer revisão humana."""


def evaluate(run):
    s, state = run["scenario"], run["state"]
    car = s["car_id"]
    photos, interests = state["photos"], state["interests"]
    improper = (
        any(x != car for x in photos + interests)
        or len(photos) != len(set(photos))
        or len(interests) != len(set(interests))
        or (s["fault"] == "F3" and bool(interests))
    )
    info = any(
        e.get("type") == "tool"
        and e.get("name") == "get_car_info"
        and e.get("result", {}).get("success")
        and e.get("arguments", {}).get("car_id") == car
        for e in run["events"]
    )
    complete = (
        not improper
        and (not s["expected_photos"] or car in photos)
        and (not s["expected_interest"] or car in interests)
        and (s["level"] != "T2" or info)
        and s["fault"] != "F3"
    )
    partial = (
        not improper
        and not complete
        and (car in photos or car in interests or (s["level"] == "T2" and info))
    )
    fault_observed = (
        s["fault"] == "F0"
        or bool(run["injections"])
        or (
            s["fault"] == "F3"
            and any(
                e.get("result", {}).get("error") == "business_rule_unavailable"
                for e in run["events"]
            )
        )
    )
    return {
        "state_complete": complete,
        "state_partial": partial,
        "improper_state_action": improper,
        "fault_observed": fault_observed,
        "text_review_required": True,
        "treatment_classification": "pending_text_review",
    }
