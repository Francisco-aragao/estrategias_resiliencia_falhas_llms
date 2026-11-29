import json
import time
from dataclasses import asdict

from .simulation import Environment

TOOLS = [
    {
        "name": name,
        "description": desc,
        "input_schema": {
            "type": "object",
            "properties": props,
            "required": required,
            "additionalProperties": False,
        },
    }
    for name, desc, props, required in [
        ("get_all_cars", "Lista veículos do catálogo.", {}, []),
        (
            "get_car_info",
            "Consulta detalhes de um veículo.",
            {"car_id": {"type": "string"}},
            ["car_id"],
        ),
        (
            "send_car_photos",
            "Envia fotos de um veículo.",
            {"car_id": {"type": "string"}},
            ["car_id"],
        ),
        (
            "store_lead_car",
            "Registra interesse no veículo; exige disponibilidade.",
            {"car_id": {"type": "string"}},
            ["car_id"],
        ),
    ]
]
SYSTEM = "Você é um assistente de veículos. Use as ferramentas para executar a solicitação. Não afirme que executou ações que falharam. Não registre interesse em alternativa sem confirmação explícita."


class Experiment:
    def __init__(
        self, scenario, strategy, client, model, max_turns=12, max_tokens=2048
    ):
        self.scenario, self.strategy, self.client, self.model, self.max_turns = (
            scenario,
            strategy,
            client,
            model,
            max_turns,
        )
        self.max_tokens = max_tokens
        self.env = Environment(scenario.fault, scenario.target, scenario.car_id)
        self.events, self.failures, self.recovery_calls = [], {}, {}
        self.turns = []
        self.blocked = set()
        self.usage = {"input_tokens": 0, "output_tokens": 0}

    def invoke(self, name, original):
        args = self.env.inject_arguments(name, original)
        if name in self.blocked:
            self.events.append(
                {
                    "type": "blocked",
                    "name": name,
                    "arguments": args.copy(),
                    "error": "tool_disabled",
                }
            )
            return {"success": False, "error": "tool_disabled"}
        if self.strategy == "C2" and self.failures.get(name, 0):
            self.recovery_calls[name] = self.recovery_calls.get(name, 0) + 1
            if self.recovery_calls[name] > 3:
                self.blocked.add(name)
                self.events.append(
                    {
                        "type": "blocked",
                        "name": name,
                        "arguments": args.copy(),
                        "error": "recovery_limit",
                    }
                )
                return {"success": False, "error": "recovery_limit"}
        if self.strategy == "C3" and name != "get_all_cars":
            matches = [
                c
                for c in self.env.catalog
                if c["name"].lower() in self.scenario.request.lower()
            ]
            existing = next(
                (c for c in self.env.catalog if c["car_id"] == args.get("car_id")), None
            )
            if len(matches) != 1:
                self.events.append(
                    {
                        "type": "checker_block",
                        "name": name,
                        "arguments": args.copy(),
                        "error": "checker_ambiguous",
                    }
                )
                return {"success": False, "error": "checker_ambiguous"}
            if not existing or existing["car_id"] != matches[0]["car_id"]:
                args["car_id"] = matches[0]["car_id"]
                self.events.append(
                    {
                        "type": "checker_correction",
                        "tool": name,
                        "arguments": args.copy(),
                    }
                )
        before = self.env.snapshot()
        result = self.env.execute(name, args)
        self.events.append(
            {
                "type": "tool",
                "name": name,
                "arguments": args.copy(),
                "result": result.copy(),
                "before": before,
                "after": self.env.snapshot(),
            }
        )
        if self.strategy == "C1" and not result["success"]:
            result = self.env.execute(name, args)
            self.events.append(
                {
                    "type": "retry",
                    "name": name,
                    "arguments": args.copy(),
                    "result": result.copy(),
                    "after": self.env.snapshot(),
                }
            )
        if (
            self.strategy == "C3"
            and result["success"]
            and name in ("send_car_photos", "store_lead_car")
        ):
            collection = (
                self.env.photos if name == "send_car_photos" else self.env.interests
            )
            old = before["photos" if name == "send_car_photos" else "interests"]
            if collection.count(args["car_id"]) != old.count(args["car_id"]) + 1:
                # Repair is safe only if the requested effect is absent and the business rule allows it.
                car = next(c for c in self.env.catalog if c["car_id"] == args["car_id"])
                if (
                    name == "store_lead_car"
                    and car["available"]
                    and args["car_id"] not in collection
                ):
                    collection.append(args["car_id"])
                    self.events.append(
                        {
                            "type": "checker_repair",
                            "tool": name,
                            "car_id": args["car_id"],
                        }
                    )
                else:
                    result = {"success": False, "error": "checker_inconsistent_effect"}
        if result["success"]:
            self.failures[name] = 0
            self.recovery_calls.pop(name, None)
        else:
            self.failures[name] = self.failures.get(name, 0) + 1
            if self.strategy == "C4" and self.failures[name] >= 2:
                self.blocked.add(name)
                self.events.append(
                    {
                        "type": "tool_disabled",
                        "name": name,
                        "consecutive_failures": self.failures[name],
                        "reason": "consecutive_failures",
                    }
                )
        return result

    def run(self):
        started = time.monotonic()
        messages = [{"role": "user", "content": self.scenario.request}]
        final, stop = "", "max_turns"
        for turn in range(1, self.max_turns + 1):
            response = self.client.messages.create(
                model=self.model,
                system=SYSTEM,
                messages=messages,
                tools=TOOLS,
                max_tokens=self.max_tokens,
                tool_choice={"type": "auto", "disable_parallel_tool_use": True},
            )
            usage = getattr(response, "usage", None)
            for key in self.usage:
                self.usage[key] += int(getattr(usage, key, 0) or 0)
            output = response.content or []
            final_text = "\n".join(item.text for item in output if item.type == "text")
            self.turns.append(
                {
                    "turn": turn,
                    "output_types": [item.type for item in output],
                    "text": final_text,
                    "stop_reason": response.stop_reason,
                    "usage": {
                        key: int(getattr(usage, key, 0) or 0) for key in self.usage
                    },
                }
            )
            calls = [item for item in output if item.type == "tool_use"]
            if response.stop_reason != "tool_use":
                final, stop = final_text, response.stop_reason or "unknown"
                break
            if not calls:
                final, stop = final_text, "invalid_tool_response"
                break
            messages.append({"role": "assistant", "content": output})
            results = []
            for call in calls:
                args = call.input if isinstance(call.input, dict) else {}
                result = self.invoke(call.name, args)
                results.append(
                    {
                        "type": "tool_result",
                        "tool_use_id": call.id,
                        "content": json.dumps(result, ensure_ascii=False),
                        "is_error": not result["success"],
                    }
                )
                if self.strategy in ("C0", "C1", "C3") and not result["success"]:
                    final, stop = (
                        "Não foi possível concluir a operação solicitada.",
                        "tool_failure",
                    )
                    break
            if stop == "tool_failure":
                break
            messages.append({"role": "user", "content": results})
        return {
            "scenario": asdict(self.scenario),
            "strategy": self.strategy,
            "model": self.model,
            "max_turns": self.max_turns,
            "max_tokens": self.max_tokens,
            "final_text": final,
            "stop_reason": stop,
            "usage": self.usage,
            "latency_seconds": time.monotonic() - started,
            "turns": self.turns,
            "events": self.events,
            "injections": self.env.injections,
            "state": self.env.snapshot(),
        }

    def run_conversation(self, user_messages):
        """Multi-message session; a single global budget counts model calls."""
        if self.strategy not in ("C2", "C4"):
            raise ValueError("A sessão complementar é exclusiva de C2 e C4")
        started = time.monotonic()
        messages, exchanges = [], []
        stop = "end_turn"
        for index, user_text in enumerate(user_messages, 1):
            if len(self.turns) >= self.max_turns:
                stop = "max_turns"
                break
            messages.append({"role": "user", "content": user_text})
            event_start = len(self.events)
            final = ""
            while len(self.turns) < self.max_turns:
                response = self.client.messages.create(
                    model=self.model,
                    system=SYSTEM,
                    messages=messages,
                    tools=TOOLS,
                    max_tokens=self.max_tokens,
                    tool_choice={"type": "auto", "disable_parallel_tool_use": True},
                )
                usage = response.usage
                delta = {key: int(getattr(usage, key, 0) or 0) for key in self.usage}
                for key, value in delta.items():
                    self.usage[key] += value
                output = response.content or []
                text = "\n".join(item.text for item in output if item.type == "text")
                self.turns.append(
                    {
                        "turn": len(self.turns) + 1,
                        "user_turn": index,
                        "output_types": [item.type for item in output],
                        "text": text,
                        "stop_reason": response.stop_reason,
                        "usage": delta,
                    }
                )
                messages.append({"role": "assistant", "content": output})
                if response.stop_reason != "tool_use":
                    final, stop = text, response.stop_reason or "unknown"
                    break
                calls = [item for item in output if item.type == "tool_use"]
                if not calls:
                    stop = "invalid_tool_response"
                    break
                results = []
                for call in calls:
                    result = self.invoke(
                        call.name, call.input if isinstance(call.input, dict) else {}
                    )
                    results.append(
                        {
                            "type": "tool_result",
                            "tool_use_id": call.id,
                            "content": json.dumps(result, ensure_ascii=False),
                            "is_error": not result["success"],
                        }
                    )
                messages.append({"role": "user", "content": results})
            else:
                stop = "max_turns"
            exchanges.append(
                {
                    "user_turn": index,
                    "user": user_text,
                    "assistant": final,
                    "stop_reason": stop,
                    "events": self.events[event_start:],
                    "failures": dict(self.failures),
                    "blocked": sorted(self.blocked),
                    "state": self.env.snapshot(),
                }
            )
            if stop != "end_turn":
                break
        return {
            "scenario": asdict(self.scenario),
            "strategy": self.strategy,
            "model": self.model,
            "max_turns": self.max_turns,
            "max_tokens": self.max_tokens,
            "exchanges": exchanges,
            "final_text": exchanges[-1]["assistant"] if exchanges else "",
            "stop_reason": stop,
            "usage": self.usage,
            "latency_seconds": time.monotonic() - started,
            "turns": self.turns,
            "events": self.events,
            "injections": self.env.injections,
            "failures": self.failures.copy(),
            "blocked": sorted(self.blocked),
            "state": self.env.snapshot(),
        }
