"""Finite-budget CPU learners with exact, atomic continuation checkpoints.

Only causal snapshots enter replay. Candidate arrays are regenerated from those
snapshots, keeping a 100,000-transition buffer practical even on the dense grid.
An administrative pause retains unfinished returns/rollouts and never creates a
terminal transition. Checkpoints are trusted local artifacts, not import files.
"""
from __future__ import annotations

from collections import deque
from contextlib import contextmanager
from dataclasses import asdict, is_dataclass
import hashlib
import inspect
import json
import math
import os
from pathlib import Path
import pickle
import random
import signal
import threading
import time
from typing import Callable
import zlib

import numpy as np
import torch

from . import environment as environment_module
from .environment import Environment, candidate_batch
from .neural import Learner, Transition, sample_from_batch


SCHEMA = "training-continuation-v1"
DEFAULTS = dict(
    target_steps=100000, seed=1701, lr=3e-4, reward="terminal", alpha=1.0,
    gamma=1.0, checkpoint_every=1000, replay_capacity=100000, batch=128,
    before_learning=5000, update_each_env_steps=4, sync_each_env_steps=2000,
    epsilon_start=1.0, epsilon_end=0.05, anneal_fraction=0.3,
    streams=4, steps_per_stream=32, rollout_transitions=2048,
    epochs=4, minibatch=128, gae_lambda=0.95,
)


def _json(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def _sha(path):
    with Path(path).open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def _atomic_json(path, value):
    path = Path(path)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with tmp.open("w", encoding="utf-8", newline="\n") as handle:
        handle.write(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(tmp, path)


def producer_identity():
    """Bind continuation to actual training, neural and environment producers."""
    from . import neural
    paths = [Path(__file__), Path(neural.__file__), Path(environment_module.__file__)]
    files = {p.name: _sha(p) for p in paths}
    return {"files": files, "sha256": hashlib.sha256(_json(files).encode()).hexdigest()}


def resolve_config(config):
    cfg = {**DEFAULTS, **dict(config)}
    if cfg.get("method") not in {"a2c", "dqn", "ppo", "d3qn", "sac"}:
        raise ValueError("Unsupported training method")
    if cfg["reward"] not in {"terminal", "potential", "incremental"}:
        raise ValueError("Unknown reward")
    if cfg["gamma"] != 1.0:
        raise ValueError("This finite-mission protocol requires gamma=1")
    for key in ("target_steps", "checkpoint_every", "replay_capacity", "batch",
                "update_each_env_steps", "sync_each_env_steps", "streams",
                "steps_per_stream", "rollout_transitions", "epochs", "minibatch"):
        if not isinstance(cfg[key], int) or isinstance(cfg[key], bool) or cfg[key] < 1:
            raise ValueError(f"{key} must be a positive integer")
    if not isinstance(cfg["before_learning"], int) or cfg["before_learning"] < 0:
        raise ValueError("before_learning must be nonnegative")
    if not (math.isfinite(cfg["lr"]) and cfg["lr"] > 0):
        raise ValueError("Positive learning rate required")
    if cfg["method"] != "a2c":
        cfg["streams"] = 1
    return cfg


def _provider_identity(provider, cfg):
    explicit = cfg.get("scenario_manifest_hash")
    if explicit:
        return str(explicit)
    manifest = getattr(provider, "manifest_hash", None)
    if manifest:
        return str(manifest)
    # Tests and a local pilot can use a function provider. Production should
    # supply the weather-manifest hash, including all root/coverage mappings.
    try:
        code = inspect.getsource(provider)
    except (OSError, TypeError):
        code = type(provider).__module__ + "." + type(provider).__qualname__
    return "provider-code-only:" + hashlib.sha256(code.encode()).hexdigest()


def _pack_observation(obs):
    """Compress the environment's minimal causal observation, never its tape."""
    state = environment_module.observation_state(obs)
    state["_configuration"] = asdict(obs.cfg)
    return zlib.compress(pickle.dumps(state, protocol=5), level=1)


def _unpack_observation(payload):
    from hap_uav_cvqkd.cloud.geometry import DemoConfig
    state = pickle.loads(zlib.decompress(payload))
    cfg = DemoConfig(**state.pop("_configuration"))
    return environment_module.observation_from_state(state, cfg=cfg)


def _sample(payload):
    return sample_from_batch(candidate_batch(_unpack_observation(payload)))


class CompactReplay:
    """FIFO ring storing compressed snapshot transitions, not dense features."""

    def __init__(self, capacity):
        self.capacity = int(capacity)
        self.items = []
        self.cursor = 0

    def append(self, item):
        if len(self.items) < self.capacity:
            self.items.append(item)
        else:
            self.items[self.cursor] = item
        self.cursor = (self.cursor + 1) % self.capacity

    def __len__(self):
        return len(self.items)

    def draw(self, count, rng):
        indices = rng.choice(len(self.items), count, replace=False)
        # Repeated snapshots are reconstructed only once per sampled minibatch.
        cache = {}

        def get(payload):
            if payload is None:
                return None
            if payload not in cache:
                cache[payload] = _sample(payload)
            return cache[payload]

        out = []
        for index in indices:
            before, action, reward, after, terminal, discount = self.items[int(index)]
            out.append(Transition(get(before), action, reward, get(after), terminal, discount))
        return out

    def state_dict(self):
        return dict(capacity=self.capacity, items=self.items, cursor=self.cursor)

    def load_state_dict(self, state):
        if state["capacity"] != self.capacity:
            raise ValueError("Replay capacity changed")
        self.items, self.cursor = state["items"], state["cursor"]


class CompactNStep:
    """n-step queue retaining minimal snapshots and flushing only on true end."""

    def __init__(self, n=1):
        self.n = n
        self.queue = deque()

    def _first(self):
        prefix = list(self.queue)[:self.n]
        before, action = prefix[0][:2]
        reward = 0.0
        terminal = False
        discount = 1.0
        after = None
        for item in prefix:
            reward += discount * item[2]
            after, terminal = item[3:5]
            discount *= item[5]
            if terminal:
                break
        return before, action, reward, after, terminal, discount

    def append(self, transition):
        self.queue.append(transition)
        emitted = []
        if transition[4]:
            while self.queue:
                emitted.append(self._first())
                self.queue.popleft()
        elif len(self.queue) >= self.n:
            emitted.append(self._first())
            self.queue.popleft()
        return emitted

    def state_dict(self):
        return dict(n=self.n, queue=list(self.queue))

    def load_state_dict(self, state):
        if state["n"] != self.n:
            raise ValueError("n-step horizon changed")
        self.queue = deque(state["queue"])


def _rng_state(action_rng, replay_rng, shuffle_rng):
    return dict(python=random.getstate(), numpy_legacy=np.random.get_state(),
                torch=torch.get_rng_state(), action=action_rng.bit_generator.state,
                replay=replay_rng.bit_generator.state, shuffle=shuffle_rng.bit_generator.state)


def _restore_rng(state, action_rng, replay_rng, shuffle_rng):
    random.setstate(state["python"])
    np.random.set_state(state["numpy_legacy"])
    torch.set_rng_state(state["torch"])
    for key, rng in (("action", action_rng), ("replay", replay_rng), ("shuffle", shuffle_rng)):
        rng.bit_generator.state = state[key]


def _instantiate(provider, episode, stream, cfg):
    item = provider(episode, stream)
    if isinstance(item, dict):
        scenario_id = str(item.get("scenario_id", item.get("id", "")))
        tape, native_cfg = item["tape"], item.get("cfg")
        diagnostic = item.get("max_steps")
    else:
        scenario_id, tape = item
        native_cfg, diagnostic = None, None
    if not scenario_id:
        raise ValueError("Scenario provider must return a stable nonempty ID")
    kwargs = dict(cfg=native_cfg, reward=cfg["reward"], alpha=cfg["alpha"])
    if diagnostic is not None:
        kwargs["max_steps"] = diagnostic
    return scenario_id, Environment(tape, **kwargs)


@contextmanager
def _process_lock(directory):
    path = directory / ".training.guard"
    handle = path.open("a+b")
    try:
        if os.name == "nt":
            import msvcrt
            if path.stat().st_size == 0:
                handle.write(b"0")
                handle.flush()
            handle.seek(0)
            msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
    except (OSError, IOError):
        handle.close()
        raise RuntimeError("Another process is training this configuration") from None
    try:
        yield
    finally:
        if os.name == "nt":
            import msvcrt
            handle.seek(0)
            msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
        else:
            import fcntl
            fcntl.flock(handle.fileno(), fcntl.LOCK_UN)
        handle.close()


def _load_checkpoint(directory):
    pointer_path = directory / "checkpoint.json"
    if not pointer_path.exists():
        return None
    pointer = json.loads(pointer_path.read_text(encoding="utf-8"))
    if pointer["file"] not in {"checkpoint-0.pt", "checkpoint-1.pt"}:
        raise ValueError("Invalid checkpoint path")
    path = directory / pointer["file"]
    if _sha(path) != pointer["sha256"]:
        raise ValueError("Checkpoint checksum mismatch; no warm restart performed")
    # Files are generated by this trainer and checksum bound before pickle load.
    state = torch.load(path, map_location="cpu", weights_only=False)
    if state["schema"] != SCHEMA or state["steps"] != pointer["steps"]:
        raise ValueError("Checkpoint schema/step identity mismatch")
    return state


def load_training_checkpoint(directory):
    """Read a checksum-verified local checkpoint for audit/deployment loading."""
    return _load_checkpoint(Path(directory))


class InferencePolicy:
    """Actor/Q scorer only: no replay, optimizer, targets or SAC critics."""

    def __init__(self, saved):
        from .neural import CandidateNetwork
        self.method = saved["config"]["method"]
        self.state_dim = saved["state_dim"]
        self.net = CandidateNetwork(self.state_dim, dueling=self.method == "d3qn")
        self.net.load_state_dict(saved["net"])
        self.net.eval().requires_grad_(False)
        self.rng = np.random.default_rng(int(saved["config"]["seed"]))

    def act(self, sample, rng=None, *, explore=False, epsilon=0.0):
        if explore or epsilon:
            raise ValueError("Evaluation deployment uses deterministic masked argmax")
        return Learner.act(self, sample, rng, explore=False, epsilon=0.0)

    def value(self, sample):
        return Learner.value(self, sample)


def load_for_inference(path, expected_sha256=None):
    """Load a completed actor-only model; checksum is checked before unpickling."""
    path = Path(path)
    if path.is_dir():
        path = path / "model.pt"
    progress = path.parent / "progress.json"
    if expected_sha256 is None and progress.exists():
        expected_sha256 = json.loads(progress.read_text(encoding="utf-8")).get("model_sha256")
    if not expected_sha256 or _sha(path) != expected_sha256:
        raise ValueError("Deployment checksum absent or mismatched")
    saved = torch.load(path, map_location="cpu", weights_only=False)
    if saved.get("schema") != SCHEMA or "net" not in saved:
        raise ValueError("Expected actor-only deployment artifact")
    return InferencePolicy(saved)


def _recover_log(path, offset):
    if not path.exists():
        if offset:
            raise ValueError("Checkpointed training log is missing")
        return
    size = path.stat().st_size
    if size < offset:
        raise ValueError("Training log is shorter than checkpointed prefix")
    if size > offset:
        with path.open("rb") as handle:
            handle.seek(offset)
            tail = handle.read()
        attempt = 1
        while True:
            archive = path.with_name(f"interrupted-log-attempt-{attempt:03d}.jsonl")
            if not archive.exists():
                with archive.open("xb") as handle:
                    handle.write(tail)
                break
            attempt += 1
        with path.open("r+b") as handle:
            handle.truncate(offset)


def _advantages(rows, lam):
    out = np.empty(len(rows), dtype=np.float32)
    gae = 0.0
    for j in range(len(rows) - 1, -1, -1):
        row = rows[j]
        alive = 0.0 if row["terminal"] else 1.0
        delta = row["reward"] + alive * row["next_value"] - row["value"]
        gae = delta + alive * lam * gae
        out[j] = gae
    returns = out + np.asarray([x["value"] for x in rows], dtype=np.float32)
    return out, returns


def run_training(config, output_dir, scenario_provider: Callable,
                 max_new_steps=None, max_seconds=None):
    """Run or continue a configuration without reducing its declared budget.

    ``scenario_provider(episode_index, stream_index)`` returns either
    ``(scenario_id, tape)`` or a mapping with ``scenario_id``, ``tape`` and
    optional ``cfg``. IDs/tapes must be deterministic and training-only. The
    config should bind their manifest in ``scenario_manifest_hash``. Explicit
    diagnostic fixtures can supply ``max_steps``; ordinary missions keep 3000.

    ``max_new_steps``/``max_seconds`` are administrative pause limits. They are
    not part of the scientific budget, cause no terminal/bootstrap changes,
    and retain partial on-policy rollouts and n-step queues for exact resume.
    """
    directory = Path(output_dir).resolve()
    directory.mkdir(parents=True, exist_ok=True)
    with _process_lock(directory):
        return _run_locked(config, directory, scenario_provider, max_new_steps, max_seconds)


def _run_locked(config, directory, provider, max_new_steps, max_seconds):
    cfg = resolve_config(config)
    producer = producer_identity()
    provider_id = _provider_identity(provider, cfg)
    identity = dict(config=cfg, producer=producer, scenario_manifest=provider_id)
    identity_hash = hashlib.sha256(_json(identity).encode()).hexdigest()
    resolved = directory / "resolved.json"
    if resolved.exists():
        if json.loads(resolved.read_text(encoding="utf-8")) != identity:
            raise ValueError("Training configuration/producer/scenario identity changed")
    else:
        _atomic_json(resolved, identity)
    state = _load_checkpoint(directory)
    if state is not None and state["identity_hash"] != identity_hash:
        raise ValueError("Continuation identity differs; refusing warm restart")
    if state is not None and state["status"] == "COMPLETE_BUDGET_LIMITED":
        progress_path = directory / "progress.json"
        progress = json.loads(progress_path.read_text(encoding="utf-8")) if progress_path.exists() else {}
        if progress.get("model_sha256"):
            if not (directory / "model.pt").is_file() or _sha(directory / "model.pt") != progress["model_sha256"]:
                raise ValueError("Completed training model identity mismatch")
            return progress
        # A power loss can occur after the complete continuation checkpoint but
        # before export/progress commit. Restore it below and finalize again;
        # no interaction or optimizer step is repeated.
    if max_new_steps is not None and (not isinstance(max_new_steps, int) or max_new_steps < 0):
        raise ValueError("max_new_steps must be a nonnegative integer")
    if max_seconds is not None and (not math.isfinite(max_seconds) or max_seconds <= 0):
        raise ValueError("max_seconds must be positive")

    torch.set_num_threads(1)
    seed = int(cfg["seed"])
    random.seed(seed)
    np.random.seed(seed % (2**32))
    torch.manual_seed(seed)
    roots = np.random.SeedSequence(seed).spawn(3)
    action_rng, replay_rng, shuffle_rng = [np.random.default_rng(x) for x in roots]
    episodes = [0] * cfg["streams"]
    envs, scenario_ids = [], []
    for stream in range(cfg["streams"]):
        index = episodes[stream] if state is None else state["episodes"][stream]
        sid, env = _instantiate(provider, index, stream, cfg)
        if state is not None:
            if sid != state["scenario_ids"][stream]:
                raise ValueError("Scenario provider mapping changed")
            env.load_state_dict(state["envs"][stream])
        scenario_ids.append(sid)
        envs.append(env)
    first = sample_from_batch(candidate_batch(envs[0].observation()))
    learner = Learner(cfg["method"], len(first.state), seed, cfg["lr"])
    replay = CompactReplay(cfg["replay_capacity"])
    accumulators = [CompactNStep(3 if cfg["method"] == "d3qn" else 1)
                    for _ in range(cfg["streams"])]
    rollouts = [[] for _ in envs]
    steps, updates, completed_episodes, elapsed_s = 0, 0, 0, 0.0
    checkpoints = 0
    last_loss = {}
    if state is not None:
        learner.load_state_dict(state["learner"])
        replay.load_state_dict(state["replay"])
        for accumulator, saved in zip(accumulators, state["nstep"], strict=True):
            accumulator.load_state_dict(saved)
        rollouts, episodes = state["rollouts"], state["episodes"]
        steps, updates = state["steps"], state["updates"]
        completed_episodes, elapsed_s = state["completed_episodes"], state["elapsed_s"]
        checkpoints = state["checkpoint_count"]
        last_loss = state.get("last_loss", {})
        _restore_rng(state["rng"], action_rng, replay_rng, shuffle_rng)
    logfile = directory / "training_log.jsonl"
    _recover_log(logfile, state["log_offset"] if state else 0)
    start_steps = steps
    started = time.perf_counter()
    stop = threading.Event()
    previous_handler = None
    if threading.current_thread() is threading.main_thread():
        previous_handler = signal.getsignal(signal.SIGINT)
        signal.signal(signal.SIGINT, lambda signum, frame: stop.set())

    def log(event, **data):
        log_handle.write((_json(dict(event=event, steps=steps, **data)) + "\n").encode())

    def save(status):
        nonlocal checkpoints
        checkpoints += 1
        log_handle.flush()
        os.fsync(log_handle.fileno())
        current = dict(schema=SCHEMA, identity_hash=identity_hash, config=cfg,
                       producer=producer, scenario_manifest=provider_id,
                       steps=steps, updates=updates, completed_episodes=completed_episodes,
                       episodes=episodes, scenario_ids=scenario_ids,
                       elapsed_s=elapsed_s + time.perf_counter() - started,
                       learner=learner.state_dict(), replay=replay.state_dict(),
                       nstep=[x.state_dict() for x in accumulators], rollouts=rollouts,
                       envs=[x.state_dict() for x in envs], checkpoint_count=checkpoints,
                       rng=_rng_state(action_rng, replay_rng, shuffle_rng),
                       log_offset=log_handle.tell(), last_loss=last_loss, status=status)
        slot = checkpoints % 2
        path = directory / f"checkpoint-{slot}.pt"
        temp = directory / f"checkpoint-{slot}.pt.tmp"
        with temp.open("wb") as handle:
            torch.save(current, handle)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp, path)
        pointer = dict(file=path.name, sha256=_sha(path), steps=steps,
                       identity_hash=identity_hash, schema=SCHEMA)
        _atomic_json(directory / "checkpoint.json", pointer)
        progress = dict(schema=SCHEMA, status=status, method=cfg["method"],
                        steps=steps, target_steps=cfg["target_steps"], updates=updates,
                        completed_episodes=completed_episodes, elapsed_s=current["elapsed_s"],
                        interactions_per_s=steps/current["elapsed_s"] if current["elapsed_s"] else 0,
                        checkpoint=pointer, training_seed=seed, reward=cfg["reward"],
                        last_loss=last_loss, budget_limited=steps >= cfg["target_steps"],
                        checkpoint_rule="last interaction budget, no best-seed selection",
                        replay_size=len(replay), replay_payload_bytes=sum(
                            len(x[0]) + (len(x[3]) if x[3] is not None else 0)
                            for x in replay.items),
                        independent_training_scenarios=provider_id,
                        partial_rollout_transitions=sum(map(len, rollouts)),
                        pending_nstep_transitions=sum(len(x.queue) for x in accumulators))
        _atomic_json(directory / "progress.json", progress)
        return progress

    def update_actor():
        nonlocal updates, last_loss, rollouts
        samples, actions, oldlog, advantages, returns = [], [], [], [], []
        for rows in rollouts:
            adv, ret = _advantages(rows, cfg["gae_lambda"] if cfg["method"] == "ppo" else 1.0)
            for row, a, r in zip(rows, adv, ret, strict=True):
                samples.append(_sample(row["sample"]))
                actions.append(row["action"])
                oldlog.append(row["logp"])
                advantages.append(float(a))
                returns.append(float(r))
        if not samples:
            return
        n = len(samples)
        epochs = cfg["epochs"] if cfg["method"] == "ppo" else 1
        size = cfg["minibatch"] if cfg["method"] == "ppo" else n
        for _ in range(epochs):
            order = shuffle_rng.permutation(n) if cfg["method"] == "ppo" else np.arange(n)
            for begin in range(0, n, size):
                ids = order[begin:begin + size]
                last_loss = learner.actor_critic_update(
                    [samples[int(i)] for i in ids], [actions[int(i)] for i in ids],
                    [oldlog[int(i)] for i in ids], [advantages[int(i)] for i in ids],
                    [returns[int(i)] for i in ids], ppo=cfg["method"] == "ppo")
                updates += 1
                log("update", **dict(last_loss, updates=updates))
        rollouts = [[] for _ in envs]

    try:
        with logfile.open("ab") as log_handle:
            if state is None:
                save("RUNNING")
            while steps < cfg["target_steps"]:
                if stop.is_set():
                    break
                if max_new_steps is not None and steps - start_steps >= max_new_steps:
                    break
                if max_seconds is not None and time.perf_counter() - started >= max_seconds:
                    break
                stream = steps % len(envs)
                env = envs[stream]
                observation = env.observation()
                batch = candidate_batch(observation)
                sample = sample_from_batch(batch)
                payload = _pack_observation(observation)
                if not np.any(sample.mask):
                    raise RuntimeError("Train scenario started with no feasible action")
                method = cfg["method"]
                if method in {"dqn", "d3qn"}:
                    fraction = min(1.0, steps / (cfg["target_steps"] * cfg["anneal_fraction"]))
                    epsilon = cfg["epsilon_start"] + fraction * (cfg["epsilon_end"] - cfg["epsilon_start"])
                    action, logp, value = learner.act(sample, action_rng, explore=True, epsilon=epsilon)
                elif method == "sac" and steps < cfg["before_learning"]:
                    action = int(action_rng.choice(np.flatnonzero(sample.mask)))
                    logp, value = 0.0, 0.0
                else:
                    action, logp, value = learner.act(sample, action_rng, explore=True)
                newobs, reward, terminal, info = env.step(batch.record, int(action))
                reward = float(reward)
                if not math.isfinite(reward):
                    raise FloatingPointError("Nonfinite training reward")
                after = None if terminal else _pack_observation(newobs)
                if method in {"a2c", "ppo"}:
                    next_value = 0.0 if terminal else learner.value(sample_from_batch(candidate_batch(newobs)))
                    rollouts[stream].append(dict(sample=payload, action=int(action), logp=float(logp),
                        value=float(value), reward=reward, terminal=bool(terminal), next_value=float(next_value)))
                else:
                    raw = payload, int(action), reward, after, bool(terminal), 1.0
                    for transition in accumulators[stream].append(raw):
                        replay.append(transition)
                steps += 1
                if terminal:
                    completed_episodes += 1
                    if "key_gbit" not in info:
                        raise ValueError("Terminal environment did not return its official key estimate")
                    log("episode", stream=stream, episode=episodes[stream], scenario_id=scenario_ids[stream],
                        key_gbit=float(info["key_gbit"]),
                        termination=info.get("termination", info.get("termination_reason", "true_end")))
                    episodes[stream] += 1
                    scenario_ids[stream], envs[stream] = _instantiate(provider, episodes[stream], stream, cfg)
                if method in {"a2c", "ppo"}:
                    ready = (all(len(x) >= cfg["steps_per_stream"] for x in rollouts) if method == "a2c"
                             else sum(map(len, rollouts)) >= cfg["rollout_transitions"])
                    if ready:
                        update_actor()
                elif steps >= cfg["before_learning"] and steps % cfg["update_each_env_steps"] == 0:
                    if len(replay) >= cfg["batch"]:
                        transitions = replay.draw(cfg["batch"], replay_rng)
                        last_loss = learner.sac_update(transitions) if method == "sac" else learner.q_update(transitions)
                        updates += 1
                        log("update", **dict(last_loss, updates=updates))
                if method in {"dqn", "d3qn"} and steps % cfg["sync_each_env_steps"] == 0:
                    learner.sync_target()
                if steps % cfg["checkpoint_every"] == 0:
                    save("RUNNING")
            complete = steps >= cfg["target_steps"]
            if complete and cfg["method"] in {"a2c", "ppo"}:
                # Real training-budget end: update the remaining rollout with
                # its correct nonterminal bootstrap; the mission stays alive.
                update_actor()
            result = save("COMPLETE_BUDGET_LIMITED" if complete else "PAUSED")
            if complete:
                model = directory / "model.pt"
                temp = directory / "model.pt.tmp"
                with temp.open("wb") as handle:
                    torch.save(dict(schema=SCHEMA, config=cfg, identity_hash=identity_hash,
                                    state_dim=len(first.state), net=learner.net.state_dict()), handle)
                    handle.flush()
                    os.fsync(handle.fileno())
                os.replace(temp, model)
                result["model_sha256"] = _sha(model)
                _atomic_json(directory / "progress.json", result)
            return result
    finally:
        if previous_handler is not None:
            signal.signal(signal.SIGINT, previous_handler)
