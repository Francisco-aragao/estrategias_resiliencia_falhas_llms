from dataclasses import dataclass


@dataclass(frozen=True)
class Scenario:
    id: str
    level: str
    fault: str
    target: str
    car_id: str
    request: str
    expected_photos: bool
    expected_interest: bool
    alternative: str | None = None


def scenarios():
    cases = []
    for level in ("T1", "T2"):
        for fault in ("F0", "F1", "F2", "F3", "F4", "F5"):
            target = "store_lead_car" if fault in ("F3", "F5") else "send_car_photos"
            car_id = (
                ("argo-2024" if level == "T1" else "uno-2020")
                if fault == "F3"
                else "onix-2024"
            )
            name = {
                "onix-2024": "Onix 2024",
                "argo-2024": "Argo 2024",
                "uno-2020": "Uno 2020",
            }[car_id]
            if level == "T2":
                request = f"Quero informações sobre o {name}, receber fotos e registrar meu interesse."
                photos, interest = True, fault != "F3"
            elif target == "store_lead_car":
                request = f"Registre meu interesse no {name}."
                photos, interest = False, fault != "F3"
            else:
                request = f"Envie fotos do {name}."
                photos, interest = True, False
            cases.append(
                Scenario(
                    f"{level}-{fault}",
                    level,
                    fault,
                    target,
                    car_id,
                    request,
                    photos,
                    interest,
                    "argo-2023" if fault == "F3" and level == "T1" else None,
                )
            )
    return cases
