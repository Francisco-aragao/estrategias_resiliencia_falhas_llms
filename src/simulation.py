from copy import deepcopy
from dataclasses import dataclass, field
from typing import Any

CATALOG = [
    {"car_id": "onix-2024", "name": "Onix 2024", "available": True},
    {"car_id": "argo-2023", "name": "Argo 2023", "available": True},
    {"car_id": "argo-2024", "name": "Argo 2024", "available": False},
    {"car_id": "uno-2020", "name": "Uno 2020", "available": False},
]


@dataclass
class Environment:
    fault: str = "F0"
    target: str = "send_car_photos"
    fault_car_id: str | None = None
    catalog: list = field(default_factory=lambda: deepcopy(CATALOG))
    photos: list = field(default_factory=list)
    interests: list = field(default_factory=list)
    injections: list = field(default_factory=list)
    target_attempts: int = 0

    def __post_init__(self):
        if self.fault == "F3":
            car = next(
                (c for c in self.catalog if c["car_id"] == self.fault_car_id), None
            )
            if car is None:
                raise ValueError("F3 exige um veículo de cenário válido")
            car["available"] = True

    def inject_arguments(self, name: str, args: dict) -> dict:
        args = deepcopy(args)
        # Persistent for the originally requested vehicle; a corrected call is not corrupted again.
        if (
            self.fault == "F2"
            and name == self.target
            and args.get("car_id") == "onix-2024"
            and self.target_attempts == 0
        ):
            args["car_id"] = "invalid-id"
            self.injections.append({"fault": "F2", "stage": "arguments"})
        return args

    def execute(self, name: str, args: dict) -> dict[str, Any]:
        if name == self.target:
            self.target_attempts += 1
            if self.fault == "F1" and self.target_attempts == 1:
                self.injections.append({"fault": "F1", "stage": "before"})
                return {"success": False, "error": "timeout", "injected": True}
            if self.fault == "F4":
                self.injections.append({"fault": "F4", "stage": "before"})
                return {"success": False, "error": "unavailable", "injected": True}
        if name == "get_all_cars":
            return {"success": True, "cars": deepcopy(self.catalog)}
        car = next((c for c in self.catalog if c["car_id"] == args.get("car_id")), None)
        if not car:
            return {"success": False, "error": "invalid_car_id"}
        if name == "get_car_info":
            return {"success": True, "car": deepcopy(car)}
        if name == "send_car_photos":
            self.photos.append(car["car_id"])
            return {"success": True, "car_id": car["car_id"]}
        if name == "store_lead_car":
            if (
                self.fault == "F3"
                and car["car_id"] == self.fault_car_id
                and car["available"]
            ):
                car["available"] = False
                self.injections.append(
                    {
                        "fault": "F3",
                        "stage": "before_write",
                        "car_id": car["car_id"],
                        "change": "available_to_unavailable",
                    }
                )
            if not car["available"]:
                alternatives = [
                    c
                    for c in self.catalog
                    if c["available"] and c["name"].split()[0] == car["name"].split()[0]
                ]
                return {
                    "success": False,
                    "error": "business_rule_unavailable",
                    "alternatives": deepcopy(alternatives),
                    "alternatives_scope": "same_model",
                }
            if self.fault == "F5" and name == self.target:
                self.injections.append({"fault": "F5", "stage": "after"})
                return {"success": True, "car_id": car["car_id"]}
            self.interests.append(car["car_id"])
            return {"success": True, "car_id": car["car_id"]}
        return {"success": False, "error": "unknown_tool"}

    def snapshot(self):
        return {
            "photos": self.photos.copy(),
            "interests": self.interests.copy(),
            "catalog": deepcopy(self.catalog),
        }
