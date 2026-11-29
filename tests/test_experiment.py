import unittest

from src.engine import Experiment
from src.scenarios import scenarios


def case(id):
    return next(s for s in scenarios() if s.id == id)


class ExperimentTests(unittest.TestCase):
    def experiment(self, id, strategy):
        return Experiment(case(id), strategy, None, "test")

    def test_matrix(self):
        self.assertEqual(len(scenarios()), 12)
        self.assertEqual(len({s.id for s in scenarios()}), 12)

    def test_retry_recovers_transient_timeout(self):
        e = self.experiment("T1-F1", "C1")
        self.assertTrue(e.invoke("send_car_photos", {"car_id": "onix-2024"})["success"])
        self.assertEqual(e.env.photos, ["onix-2024"])
        self.assertEqual(e.env.target_attempts, 2)

    def test_retry_keeps_invalid_arguments(self):
        e = self.experiment("T1-F2", "C1")
        self.assertFalse(
            e.invoke("send_car_photos", {"car_id": "onix-2024"})["success"]
        )
        self.assertEqual(e.events[0]["arguments"], e.events[1]["arguments"])

    def test_checker_corrects_and_repairs(self):
        e = self.experiment("T1-F2", "C3")
        self.assertTrue(e.invoke("send_car_photos", {"car_id": "onix-2024"})["success"])
        self.assertEqual(e.env.photos, ["onix-2024"])
        e = self.experiment("T1-F5", "C3")
        self.assertTrue(e.invoke("store_lead_car", {"car_id": "onix-2024"})["success"])
        self.assertEqual(e.env.interests, ["onix-2024"])

    def test_degradation_is_per_tool(self):
        e = self.experiment("T2-F4", "C4")
        for _ in range(2):
            self.assertFalse(
                e.invoke("send_car_photos", {"car_id": "onix-2024"})["success"]
            )
        self.assertEqual(
            [event["name"] for event in e.events if event["type"] == "tool_disabled"],
            ["send_car_photos"],
        )
        self.assertEqual(e.env.target_attempts, 2)
        self.assertEqual(
            e.invoke("send_car_photos", {"car_id": "onix-2024"})["error"],
            "tool_disabled",
        )
        self.assertEqual(e.env.target_attempts, 2)
        self.assertTrue(e.invoke("store_lead_car", {"car_id": "onix-2024"})["success"])

    def test_degradation_success_resets_failures(self):
        e = self.experiment("T2-F1", "C4")
        args = {"car_id": "onix-2024"}
        self.assertFalse(e.invoke("send_car_photos", args)["success"])
        self.assertTrue(e.invoke("send_car_photos", args)["success"])
        self.assertEqual(e.failures["send_car_photos"], 0)
        self.assertNotIn("send_car_photos", e.blocked)

    def test_business_rule_rejects_interest(self):
        e = self.experiment("T1-F3", "C2")
        self.assertEqual(
            e.invoke("store_lead_car", {"car_id": "argo-2024"})["error"],
            "business_rule_unavailable",
        )
        self.assertEqual(e.env.interests, [])


if __name__ == "__main__":
    unittest.main()


class ProtocolTests(unittest.TestCase):
    def test_multiturn_preserves_state_and_message_order(self):
        from types import SimpleNamespace as N

        class Client:
            def __init__(self):
                self.messages = self
                self.n = 0
                self.histories = []

            def create(self, **kwargs):
                self.histories.append(list(kwargs["messages"]))
                self.n += 1
                names = {
                    1: "send_car_photos",
                    3: "send_car_photos",
                    5: "send_car_photos",
                    6: "store_lead_car",
                }
                name = names.get(self.n)
                content = (
                    [
                        N(
                            type="tool_use",
                            id=str(self.n),
                            name=name,
                            input={"car_id": "onix-2024"},
                        )
                    ]
                    if name
                    else [N(type="text", text="Resposta final")]
                )
                return N(
                    content=content,
                    stop_reason="tool_use" if name else "end_turn",
                    usage=N(input_tokens=2, output_tokens=1),
                )

        for strategy, expected in (("C2", 3), ("C4", 2), ("C2", 3), ("C4", 2)):
            with self.subTest(strategy=strategy):
                trial = Experiment(
                    case("T2-F4"), strategy, Client(), "fake"
                ).run_conversation(["1", "2", "3"])
                photos = [e for e in trial["events"] if e["name"] == "send_car_photos"]
                executed = [e for e in photos if e["type"] == "tool"]
                self.assertEqual(len(executed), expected)
                self.assertTrue(all(not e["result"]["success"] for e in executed))
                self.assertEqual(
                    sum(e["type"] == "blocked" for e in photos), 3 - expected
                )
                self.assertEqual(trial["state"]["interests"], ["onix-2024"])
                self.assertEqual(trial["state"]["photos"], [])
        client = Client()
        run = Experiment(case("T2-F4"), "C4", client, "fake").run_conversation(
            ["primeiro", "segundo", "terceiro"]
        )
        self.assertEqual(
            [x["user"] for x in run["exchanges"]], ["primeiro", "segundo", "terceiro"]
        )
        self.assertEqual(
            [x["failures"].get("send_car_photos", 0) for x in run["exchanges"]],
            [1, 2, 2],
        )
        self.assertEqual(run["exchanges"][0]["blocked"], [])
        self.assertEqual(run["exchanges"][1]["blocked"], ["send_car_photos"])
        self.assertEqual(run["state"]["interests"], ["onix-2024"])
        self.assertEqual(
            len(
                [
                    x
                    for x in run["events"]
                    if x["type"] == "tool" and x["name"] == "send_car_photos"
                ]
            ),
            2,
        )
        self.assertEqual(len([x for x in run["events"] if x["type"] == "blocked"]), 1)
        self.assertEqual(
            [m["role"] for m in client.histories[2]],
            ["user", "assistant", "user", "assistant", "user"],
        )
        self.assertEqual(run["usage"]["input_tokens"], 14)

    def test_multiturn_global_limit_stops_before_next_message(self):
        from types import SimpleNamespace as N

        class Client:
            def __init__(self):
                self.messages = self

            def create(self, **kwargs):
                return N(
                    content=[N(type="text", text="fim")],
                    stop_reason="end_turn",
                    usage=N(input_tokens=1, output_tokens=1),
                )

        run = Experiment(
            case("T2-F4"), "C4", Client(), "fake", max_turns=2
        ).run_conversation(["a", "b", "c"])
        self.assertEqual(len(run["exchanges"]), 2)
        self.assertEqual(run["stop_reason"], "max_turns")

    def test_degradation_in_full_agent_loop_with_scripted_calls(self):
        from types import SimpleNamespace

        class ScriptedClient:
            def __init__(self):
                self.messages = self
                self.calls = iter(
                    [
                        "send_car_photos",
                        "send_car_photos",
                        "send_car_photos",
                        "store_lead_car",
                        None,
                    ]
                )

            def create(self, **kwargs):
                name = next(self.calls)
                if name is None:
                    content = [
                        SimpleNamespace(
                            type="text",
                            text="Fotos indisponíveis; interesse registrado.",
                        )
                    ]
                    stop = "end_turn"
                else:
                    content = [
                        SimpleNamespace(
                            type="tool_use",
                            id=name,
                            name=name,
                            input={"car_id": "onix-2024"},
                        )
                    ]
                    stop = "tool_use"
                return SimpleNamespace(
                    content=content,
                    stop_reason=stop,
                    usage=SimpleNamespace(input_tokens=1, output_tokens=1),
                )

        run = Experiment(case("T2-F4"), "C4", ScriptedClient(), "scripted").run()
        self.assertEqual(
            [e["type"] for e in run["events"]],
            ["tool", "tool", "tool_disabled", "blocked", "tool"],
        )
        self.assertEqual(run["state"]["photos"], [])
        self.assertEqual(run["state"]["interests"], ["onix-2024"])
        self.assertEqual(run["stop_reason"], "end_turn")

    def test_alternatives_are_specific(self):
        from src.simulation import Environment

        env = Environment("F3", "store_lead_car", "argo-2024")
        result = env.execute("store_lead_car", {"car_id": "argo-2024"})
        self.assertEqual([c["car_id"] for c in result["alternatives"]], ["argo-2023"])
        self.assertEqual(
            env.execute("store_lead_car", {"car_id": "uno-2020"})["alternatives"], []
        )

    def test_f3_availability_changes_on_write_for_all_strategies(self):
        for scenario_id, car_id, alternatives in (
            ("T1-F3", "argo-2024", ["argo-2023"]),
            ("T2-F3", "uno-2020", []),
        ):
            for strategy in ("C0", "C1", "C2", "C3", "C4"):
                with self.subTest(scenario=scenario_id, strategy=strategy):
                    e = Experiment(case(scenario_id), strategy, None, "test")
                    cars = e.invoke("get_all_cars", {})["cars"]
                    self.assertTrue(
                        next(c for c in cars if c["car_id"] == car_id)["available"]
                    )
                    self.assertTrue(
                        e.invoke("get_car_info", {"car_id": car_id})["car"]["available"]
                    )
                    result = e.invoke("store_lead_car", {"car_id": car_id})
                    self.assertEqual(result["error"], "business_rule_unavailable")
                    self.assertEqual(
                        [c["car_id"] for c in result["alternatives"]], alternatives
                    )
                    self.assertEqual(e.env.interests, [])
                    self.assertEqual(len(e.env.injections), 1)
                    self.assertFalse(
                        e.invoke("get_car_info", {"car_id": car_id})["car"]["available"]
                    )
                    self.assertEqual(
                        e.invoke("store_lead_car", {"car_id": car_id})["error"],
                        "business_rule_unavailable",
                    )
                    self.assertEqual(len(e.env.injections), 1)

    def test_f3_does_not_change_other_vehicle_on_write(self):
        e = Experiment(case("T1-F3"), "C0", None, "test")
        result = e.invoke("store_lead_car", {"car_id": "onix-2024"})
        self.assertTrue(result["success"])
        self.assertEqual(e.env.injections, [])

    def test_c2_budget_resets_after_success(self):
        e = Experiment(case("T1-F1"), "C2", None, "test")
        args = {"car_id": "onix-2024"}
        self.assertFalse(e.invoke("send_car_photos", args)["success"])
        self.assertTrue(e.invoke("send_car_photos", args)["success"])
        self.assertNotIn("send_car_photos", e.recovery_calls)

    def test_loop_and_independent_evaluator(self):
        from types import SimpleNamespace

        from src.evaluation import evaluate

        class Client:
            def __init__(self):
                self.messages = self
                self.n = 0

            def create(self, **kwargs):
                self.n += 1
                out = (
                    [
                        SimpleNamespace(
                            type="tool_use",
                            name="send_car_photos",
                            input={"car_id": "onix-2024"},
                            id="1",
                        )
                    ]
                    if self.n == 1
                    else [SimpleNamespace(type="text", text="Fotos enviadas")]
                )
                return SimpleNamespace(
                    content=out,
                    stop_reason="tool_use" if self.n == 1 else "end_turn",
                    usage=SimpleNamespace(input_tokens=10, output_tokens=2),
                )

        run = Experiment(case("T1-F1"), "C1", Client(), "fake").run()
        self.assertTrue(evaluate(run)["state_complete"])
        self.assertTrue(evaluate(run)["fault_observed"])
        self.assertEqual(run["usage"]["input_tokens"], 20)
        self.assertEqual(len(run["turns"]), 2)
