import argparse
import hashlib
import json
import os
import subprocess
import uuid
from dataclasses import asdict
from datetime import UTC, datetime
from pathlib import Path

from .engine import Experiment
from .evaluation import evaluate
from .scenarios import scenarios


def main():
    parser = argparse.ArgumentParser(
        description="Experimentos de resiliência em agentes"
    )
    parser.add_argument(
        "--list", action="store_true", help="Lista cenários sem chamadas à API"
    )
    parser.add_argument(
        "--scenario", action="append", help="ID de cenário; pode ser repetido"
    )
    parser.add_argument(
        "--strategy", action="append", choices=[f"C{i}" for i in range(5)]
    )
    parser.add_argument("--repetitions", type=int, default=1)
    parser.add_argument("--max-turns", type=int, default=12)
    parser.add_argument("--out", default="results/runs.jsonl")
    args = parser.parse_args()
    cases = [s for s in scenarios() if not args.scenario or s.id in args.scenario]
    if args.list:
        print(json.dumps([asdict(s) for s in cases], ensure_ascii=False, indent=2))
        return
    if not cases or args.repetitions < 1 or args.max_turns < 1:
        parser.error("Selecione cenários válidos e limites positivos")
    from anthropic import Anthropic
    from dotenv import load_dotenv

    load_dotenv()
    model = os.getenv("CLAUDE_MODEL")
    api_key = os.getenv("CLAUDE_API_KEY")
    if not model or not api_key:
        parser.error("Configure CLAUDE_MODEL e CLAUDE_API_KEY em .env")
    try:
        max_tokens = int(os.getenv("CLAUDE_MAX_TOKENS", "2048"))
        if max_tokens < 1:
            raise ValueError
    except ValueError:
        parser.error("CLAUDE_MAX_TOKENS deve ser um inteiro positivo")
    client = Anthropic(api_key=api_key, max_retries=0, timeout=60.0)
    try:
        prices = [
            float(os.environ[key]) if os.getenv(key) else None
            for key in ("INPUT_PRICE_PER_MILLION", "OUTPUT_PRICE_PER_MILLION")
        ]
        if any(p is not None and p < 0 for p in prices):
            raise ValueError
    except ValueError:
        parser.error("Preços devem ser números não negativos por milhão de tokens")
    try:
        revision = subprocess.check_output(
            ["git", "rev-parse", "HEAD"], text=True, stderr=subprocess.DEVNULL
        ).strip()
    except (OSError, subprocess.CalledProcessError):
        revision = None
    code_hash = hashlib.sha256()
    source_root = Path(__file__).resolve().parent
    for source in sorted(source_root.glob("*.py")):
        code_hash.update(source.name.encode() + b"\0" + source.read_bytes() + b"\0")
    code_fingerprint = code_hash.hexdigest()
    path = Path(args.out)
    path.parent.mkdir(parents=True, exist_ok=True)
    total = (
        len(cases)
        * len(args.strategy or [f"C{i}" for i in range(5)])
        * args.repetitions
    )
    completed = 0
    with path.open("a", encoding="utf-8") as output:
        for case in cases:
            for strategy in args.strategy or [f"C{i}" for i in range(5)]:
                for repetition in range(1, args.repetitions + 1):
                    experiment = Experiment(
                        case,
                        strategy,
                        client,
                        model,
                        args.max_turns,
                        max_tokens=max_tokens,
                    )
                    run_id = str(uuid.uuid4())
                    timestamp = datetime.now(UTC).isoformat()
                    print(
                        f"Iniciando {completed + 1}/{total}: {case.id} {strategy} repetição {repetition}",
                        flush=True,
                    )
                    try:
                        run = experiment.run()
                        usage = run["usage"]
                        cost = (
                            (
                                usage["input_tokens"] * prices[0]
                                + usage["output_tokens"] * prices[1]
                            )
                            / 1_000_000
                            if all(p is not None for p in prices)
                            else None
                        )
                        run.update(
                            run_id=run_id,
                            timestamp=timestamp,
                            repetition=repetition,
                            revision=revision,
                            code_sha256=code_fingerprint,
                            prices_per_million=prices,
                            estimated_cost=cost,
                            evaluation=evaluate(run),
                        )
                    except Exception as exc:  # noqa: BLE001 - qualquer erro vira erro do ambiente registrado
                        run = {
                            "run_id": run_id,
                            "timestamp": timestamp,
                            "scenario": asdict(case),
                            "strategy": strategy,
                            "model": model,
                            "repetition": repetition,
                            "revision": revision,
                            "code_sha256": code_fingerprint,
                            "environment_error": type(exc).__name__,
                            "usage": experiment.usage,
                            "turns": experiment.turns,
                            "events": experiment.events,
                            "injections": experiment.env.injections,
                            "state": experiment.env.snapshot(),
                        }
                    output.write(json.dumps(run, ensure_ascii=False) + "\n")
                    output.flush()
                    completed += 1
                    print(
                        f"Concluído {completed}/{total}: {case.id} {strategy}: {run.get('stop_reason', 'environment_error')}",
                        flush=True,
                    )
                    if "environment_error" in run:
                        print(
                            f"Bateria interrompida: erro da API/ambiente ({run['environment_error']}).",
                            flush=True,
                        )
                        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
