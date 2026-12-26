"""Small portable experiment interfaces with explicit scopes and exclusive outputs."""

from __future__ import annotations
import argparse
from dataclasses import replace
import json
from pathlib import Path
import sys
from time import perf_counter_ns
import numpy as np
from .resources import RESOURCE_ROOT, config, read, verify_resources
from .io import save, table
from .simulation.mission import ALGORITHMS, run, metrics

COMMANDS = ("demo", "dataset", "train", "load-model", "evaluate", "key", "benchmark", "figures", "animate")


def parser(command=None):
    result = argparse.ArgumentParser(description="Frozen LTR-EACEG V1 research workflows; development only")
    if command is None:
        result.add_argument("command", choices=COMMANDS)
    result.add_argument(
        "--config", type=Path, help="JSON run settings; frozen representative settings are validated"
    )
    result.add_argument("--output-dir", type=Path, default=None)
    result.add_argument("--seed", type=int)
    result.add_argument("--coverage", type=int, choices=[20, 40, 60, 80])
    result.add_argument("--symbol-rate", type=float)
    result.add_argument("--energy-budget-j", type=float)
    result.add_argument("--strategy", choices=ALGORITHMS)
    result.add_argument("--algorithm", choices=ALGORITHMS, help="Alias for a single evaluation strategy")
    result.add_argument("--horizon", type=int)
    result.add_argument("--mode", choices=["demo", "archived", "representative"])
    result.add_argument("--scope", choices=["demo", "development", "publication"], default="development")
    result.add_argument("--evaluate-key", action="store_true")
    result.add_argument("--data-dir", type=Path, help="Training/calibration dataset directory")
    result.add_argument(
        "--training-config", type=Path, help="Exact frozen B_pair_H1 spec JSON; modifications are refused"
    )
    result.add_argument("--repetitions", type=int, default=5)
    result.add_argument("--frames", type=int, default=45)
    result.add_argument("--regenerate-weather", action="store_true")
    result.add_argument("--dry-run", action="store_true")
    return result


def main(argv=None, *, command=None):
    """Execute a bounded workflow; no command opens publication test data."""
    arguments = parser(command).parse_args(argv)
    if command is None:
        command = arguments.command
    supported = {
        "demo": {
            "seed",
            "coverage",
            "symbol_rate",
            "energy_budget_j",
            "strategy",
            "algorithm",
            "horizon",
            "mode",
            "evaluate_key",
        },
        "evaluate": {
            "seed",
            "coverage",
            "symbol_rate",
            "energy_budget_j",
            "strategy",
            "algorithm",
            "horizon",
            "mode",
            "evaluate_key",
        },
        "dataset": {"seed", "coverage", "energy_budget_j", "mode"},
        "train": {"data_dir", "training_config"},
        "load-model": set(),
        "key": {"coverage", "symbol_rate", "algorithm", "strategy"},
        "benchmark": {"coverage", "repetitions"},
        "figures": {"regenerate_weather"},
        "animate": {"coverage", "frames"},
    }
    optional = {
        "seed",
        "coverage",
        "symbol_rate",
        "energy_budget_j",
        "strategy",
        "algorithm",
        "horizon",
        "mode",
        "evaluate_key",
        "data_dir",
        "training_config",
        "regenerate_weather",
    }
    for option in optional - supported[command]:
        value = getattr(arguments, option)
        if (option in {"evaluate_key", "regenerate_weather"} and value) or (
            option not in {"evaluate_key", "regenerate_weather"} and value is not None
        ):
            parser(command).error(f"--{option.replace('_', '-')} is not supported for {command}")
    if arguments.strategy and arguments.algorithm and arguments.strategy != arguments.algorithm:
        parser(command).error("--strategy and --algorithm disagree")
    if arguments.scope == "publication":
        parser(command).error("Publication execution unavailable: NOT_READY_FOR_PUBLICATION_SCALE_RUNS")
    settings = dict(
        seed=20261226, coverage_percent=40, horizon_slots=40, energy_budget_j=359640.0, symbol_rate=1e8
    )
    supplied = {}
    if arguments.config:
        try:
            supplied = read(arguments.config)
        except (OSError, ValueError) as error:
            parser(command).error(f"Cannot read run configuration: {error}")
        if command not in ["demo", "evaluate", "dataset"]:
            parser(command).error(
                "Run config is supported for simulations/dataset generation; use --training-config for the frozen training spec"
            )
        allowed = set(settings) | {"scope", "strategies", "mode"}
        if set(supplied) - allowed:
            parser(command).error(f"Unsupported configuration fields: {sorted(set(supplied) - allowed)}")
        if supplied.get("scope") == "publication":
            parser(command).error("Publication configuration is not authorized")
        settings.update(supplied)
        if command == "dataset" and (
            set(supplied) - {"seed", "coverage_percent", "energy_budget_j", "scope", "mode"}
        ):
            parser(command).error("Dataset config supports seed,coverage,energy,scope and mode only")
    for argument, key in [
        ("seed", "seed"),
        ("coverage", "coverage_percent"),
        ("horizon", "horizon_slots"),
        ("energy_budget_j", "energy_budget_j"),
        ("symbol_rate", "symbol_rate"),
    ]:
        value = getattr(arguments, argument)
        if value is not None:
            settings[key] = value
    if (
        settings["coverage_percent"] not in [20, 40, 60, 80]
        or type(settings["seed"]) is not int
        or settings["seed"] < 0
    ):
        parser(command).error("Supported coverage and nonnegative integer seed required")
    if (
        not np.isfinite(settings["symbol_rate"])
        or settings["symbol_rate"] <= 0
        or not np.isfinite(settings["energy_budget_j"])
        or settings["energy_budget_j"] <= 0
    ):
        parser(command).error("Positive finite energy budget and symbol rate required")
    if type(settings["horizon_slots"]) is not int or not 1 <= settings["horizon_slots"] <= 3000:
        parser(command).error("Integer horizon1..3000 required")
    output = arguments.output_dir or Path("results") / command
    mode = (
        arguments.mode
        or settings.get("mode")
        or ("demo" if command == "demo" else "archived" if command == "dataset" else "representative")
    )
    if command in ["demo", "evaluate"] and mode == "representative" and arguments.horizon is not None:
        parser(command).error(
            "Representative mode preserves the full3000-slot energy-limited mission horizon"
        )
    if command in ["demo", "evaluate"] and mode == "representative":
        if arguments.seed is None and "seed" not in supplied:
            settings["seed"] = 529959808
        settings["horizon_slots"] = 3000
    if (
        command == "dataset"
        and mode == "archived"
        and any(getattr(arguments, n) is not None for n in ["seed", "coverage", "energy_budget_j"])
    ):
        parser(command).error(
            "Archived dataset export preserves all original settings; numeric overrides require demo mode"
        )
    if arguments.dry_run:
        print(
            json.dumps(
                dict(
                    command=command,
                    mode=mode,
                    settings=settings,
                    output_dir=output.as_posix(),
                    scope="development/demo only",
                ),
                indent=2,
            )
        )
        return 0
    try:
        verify_resources()
        if command == "dataset":
            from .learning.dataset import export_archived, generate_demo

            if mode not in ["archived", "demo"]:
                raise ValueError("Dataset mode must be archived or demo")
            result = (
                export_archived(output)
                if mode == "archived"
                else generate_demo(
                    output,
                    seed=settings["seed"],
                    coverage=settings["coverage_percent"],
                    energy_j=settings["energy_budget_j"]
                    if arguments.energy_budget_j is not None or "energy_budget_j" in supplied
                    else 1400.0,
                )
            )
        elif command == "train":
            from .learning.training import train

            if (
                arguments.training_config
                and read(arguments.training_config)
                != read(RESOURCE_ROOT / "models/B_pair_H1/receipt.json")["spec"]
            ):
                raise ValueError(
                    "Training configuration differs from frozen B_pair_H1; no model changes are authorized"
                )
            result = train(output, arguments.data_dir)
        elif command == "load-model":
            from .learning.ranker import load_frozen, frozen_selection

            model = load_frozen()
            scores = model.predict(np.zeros((2, 32), np.float32))
            result = dict(
                status="CURRENTLY_VERIFIED_PASS",
                model_sha256=frozen_selection()["model_sha256"],
                features=model.n_features_in_,
                stored_rounds=model.get_booster().num_boosted_rounds(),
                active_prediction_rounds=model.best_iteration + 1,
                finite_synthetic_scores=bool(np.isfinite(scores).all()),
            )
        elif command in ["demo", "evaluate"]:
            from .cloud.weather import synthetic, representative

            if mode == "representative":
                if settings["energy_budget_j"] != config().energy_j or settings["symbol_rate"] != 1e8:
                    raise ValueError("Representative mode requires frozen budget359640J and symbol_rate1e8")
                seed = settings["seed"]
                masks = representative(settings["coverage_percent"], seed)
                horizon = 3000
            elif mode == "demo":
                seed = settings["seed"]
                horizon = settings["horizon_slots"]
                masks = synthetic(seed, settings["coverage_percent"], horizon)
            else:
                raise ValueError("Simulation mode must be demo or representative")
            cfg = replace(config(), energy_j=settings["energy_budget_j"])
            algorithms = (
                [arguments.strategy or arguments.algorithm]
                if arguments.strategy or arguments.algorithm
                else settings.get("strategies", ALGORITHMS)
            )
            if any(name not in ALGORITHMS for name in algorithms):
                raise ValueError("Only the six frozen comparison algorithms are supported")
            results = []
            output.mkdir(parents=True, exist_ok=True)
            with (output / "clouds.npz").open("xb") as stream:
                np.savez_compressed(stream, masks=masks)
            for name in algorithms:
                arrays, meta = run(name, masks, cfg=cfg, horizon=horizon)
                key = None
                if arguments.evaluate_key:
                    from .qkd import terminal_key

                    key, estimate, exposure = terminal_key(
                        arrays["q"], arrays["actual"], settings["symbol_rate"]
                    )
                    arrays["exposure"] = exposure
                with (output / f"{name}.npz").open("xb") as stream:
                    np.savez_compressed(stream, **arrays)
                results.append(
                    dict(
                        algorithm=name,
                        **metrics(arrays, cfg, key=key),
                        horizon_truncated=meta["horizon_truncated"],
                    )
                )
            result = dict(
                status="CURRENTLY_VERIFIED_PASS",
                mode=mode,
                seed=seed,
                coverage=settings["coverage_percent"],
                settings=settings,
                results=results,
                key_semantics="PE-limited finite-size estimate",
                composable_security_ready=False,
            )
            save(output / "completion.json", result)
        elif command == "key":
            from .qkd import terminal_key

            name = arguments.algorithm or arguments.strategy or "LTR-EACEG"
            with np.load(
                RESOURCE_ROOT / "missions" / f"{name}_p{settings['coverage_percent']}.npz", allow_pickle=False
            ) as archive:
                key, estimate, exposure = terminal_key(
                    archive["q"], archive["actual"], settings["symbol_rate"]
                )
            result = dict(
                status="CURRENTLY_VERIFIED_PASS",
                algorithm=name,
                coverage=settings["coverage_percent"],
                PE_key_estimate_bits=key,
                estimate=estimate,
                scope="Packaged exposed-development full trajectory",
            )
            save(output / "key.json", result)
        elif command == "benchmark":
            result = benchmark(output, settings["coverage_percent"], arguments.repetitions)
        elif command in ["figures", "animate"]:
            from .plotting import figures, animate

            if arguments.regenerate_weather:
                from .cloud.weather import regenerate_representative

                save(output / "weather_regeneration.json", regenerate_representative())
            result = (
                figures(output)
                if command == "figures"
                else animate(output, settings["coverage_percent"], arguments.frames)
            )
        else:
            raise ValueError(command)
    except (ValueError, FileNotFoundError, FileExistsError) as error:
        print(f"{command}: {error}", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, allow_nan=False))
    return 0


def benchmark(output, coverage=40, repetitions=5):
    """Matched-state serial online latency with offline work excluded."""
    from .cloud.weather import representative
    from .cloud.information import BinaryCloudSnapshot
    from .energy import IEEE2019
    from .learning.base_features import Observation
    from .learning.ranker import load_frozen, frozen_selection
    from .learning.rollout import apply_action
    from .planning.baselines import select_candidate
    from .planning.eaceg import select_eaceg
    from .planning.ltr_eaceg import select

    if not 1 <= repetitions <= 100:
        raise ValueError("Benchmark repetitions1..100 required")
    cfg, model, spec = config(), load_frozen(), frozen_selection()["selected_hybrid"]
    refs, masks, records = IEEE2019.references(cfg), representative(coverage), []
    with np.load(RESOURCE_ROOT / "missions" / f"EACEG_p{coverage}.npz", allow_pickle=False) as archive:
        arrays = {k: archive[k] for k in archive.files}

    def decision(observation, current, name):
        if name == "EACEG":
            record = select_eaceg(
                observation.q, observation.remaining_j, observation.heading_rad, current, refs
            )
        elif name == "LTR-EACEG":
            record = select(
                observation,
                current,
                model,
                kind=spec["kind"],
                policy=spec["policy"],
                horizon=1,
                schema=spec["schema"],
                threshold=spec["threshold"],
                references=refs,
            )
        else:
            record = select_candidate(
                observation.q,
                observation.remaining_j,
                observation.heading_rad,
                name,
                current,
                0.03,
                IEEE2019,
                refs,
            )
        if record["selected"] is not None:
            apply_action(observation, record, record["selected"])

    for slot in [0, (len(arrays["q"]) - 1) // 2]:
        heading = 0.0
        for delta in np.diff(arrays["q"][: slot + 1], axis=0):
            if np.linalg.norm(delta) > 1e-10:
                heading = float(np.arctan2(delta[1], delta[0]))
        observation = Observation(
            arrays["q"][slot],
            float(arrays["remaining"][slot]),
            heading,
            slot,
            int(np.sum(arrays["actual"][1 : slot + 1] == 0)),
        )
        for name in ALGORITHMS:
            for _ in range(2):
                decision(
                    observation, BinaryCloudSnapshot(masks[slot], np.zeros((50, 50)), float(slot), cfg), name
                )
        for repetition in range(repetitions):
            for name in ALGORITHMS if repetition % 2 == 0 else ALGORITHMS[::-1]:
                start = perf_counter_ns()
                decision(
                    observation, BinaryCloudSnapshot(masks[slot], np.zeros((50, 50)), float(slot), cfg), name
                )
                records.append(
                    dict(
                        algorithm=name,
                        slot=slot,
                        repetition=repetition,
                        latency_ms=(perf_counter_ns() - start) / 1e6,
                    )
                )
    table(output / "raw_latency.csv", records)
    summary = []
    for name in ALGORITHMS:
        times = np.array([r["latency_ms"] for r in records if r["algorithm"] == name])
        summary.append(
            dict(
                algorithm=name,
                calls=len(times),
                mean_ms=float(times.mean()),
                median_ms=float(np.median(times)),
                p99_ms=float(np.quantile(times, 0.99)),
            )
        )
    result = dict(
        status="CURRENTLY_VERIFIED_PASS",
        serial=True,
        matched_states=2,
        repetitions=repetitions,
        model_loading_and_offline_work_excluded=True,
        not_onboard_or_WCET=True,
        summaries=summary,
    )
    save(output / "completion.json", result)
    return result


if __name__ == "__main__":
    raise SystemExit(main())
