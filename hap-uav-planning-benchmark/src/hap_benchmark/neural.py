"""Masked, variable-candidate RL components for the independent benchmark.

No simulator or future weather reaches this module. Padding is excluded from
pooling, exploration, policy normalization, the dueling mean and all targets.
Large ragged batches use token-limited gradient accumulation; each transition
still has exactly weight 1 / batch_size in the optimization objective.
"""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass
import copy
from typing import Sequence

import numpy as np
import torch
from torch import nn
from torch.nn import functional as F


@dataclass(frozen=True)
class TrainingSample:
    state: np.ndarray
    candidates: np.ndarray
    mask: np.ndarray
    canonical_ids: np.ndarray | None = None

    def __post_init__(self):
        state = np.array(self.state, dtype=np.float32, copy=True)
        candidates = np.array(self.candidates, dtype=np.float32, copy=True)
        mask = np.array(self.mask, dtype=bool, copy=True)
        canonical_ids = (np.arange(len(mask), dtype=np.int64) if self.canonical_ids is None
                         else np.array(self.canonical_ids, dtype=np.int64, copy=True))
        if state.ndim != 1 or candidates.ndim != 2 or mask.shape != (len(candidates),):
            raise ValueError("Invalid candidate sample dimensions")
        if not np.isfinite(state).all() or not np.isfinite(candidates).all():
            raise ValueError("Nonfinite neural input")
        if canonical_ids.shape != mask.shape or len(np.unique(canonical_ids)) != len(mask):
            raise ValueError("Unique canonical candidate identifiers required")
        for value in (state, candidates, mask, canonical_ids):
            value.setflags(write=False)
        object.__setattr__(self, "state", state)
        object.__setattr__(self, "candidates", candidates)
        object.__setattr__(self, "mask", mask)
        object.__setattr__(self, "canonical_ids", canonical_ids)


def sample_from_batch(batch) -> TrainingSample:
    return TrainingSample(batch.state, batch.features, batch.record["feasible"], batch.record.get("canonical_id"))


def _canonical_argmax(scores: torch.Tensor, samples: Sequence[TrainingSample]):
    """Exact score ties follow source generation ID, even after row permutation."""
    out = []
    for row, sample in zip(scores, samples, strict=True):
        values = row[:len(sample.mask)].detach().numpy()
        tied = np.flatnonzero(sample.mask & (values == np.max(values)))
        if not len(tied):
            raise ValueError("No feasible argmax")
        out.append(int(tied[np.argmin(sample.canonical_ids[tied])]))
    return torch.tensor(out, dtype=torch.long)


def collate(samples: Sequence[TrainingSample]):
    if not samples:
        raise ValueError("Cannot collate an empty batch")
    state = np.stack([sample.state for sample in samples])
    size = max(len(sample.mask) for sample in samples)
    dim = samples[0].candidates.shape[1]
    features = np.zeros((len(samples), size, dim), dtype=np.float32)
    mask = np.zeros((len(samples), size), dtype=bool)
    for i, sample in enumerate(samples):
        n = len(sample.mask)
        features[i, :n] = sample.candidates
        mask[i, :n] = sample.mask
    return torch.from_numpy(state), torch.from_numpy(features), torch.from_numpy(mask)


class CandidateNetwork(nn.Module):
    """Shared 128--64 candidate encoder with feasible-set mean pooling."""

    def __init__(self, state_dim: int, feature_dim: int = 8, dueling: bool = False):
        super().__init__()
        self.state_dim, self.feature_dim, self.dueling = state_dim, feature_dim, dueling
        self.candidate_encoder = nn.Sequential(nn.Linear(feature_dim, 128), nn.ReLU(), nn.Linear(128, 64), nn.ReLU())
        self.state_encoder = nn.Sequential(nn.Linear(state_dim, 128), nn.ReLU(), nn.Linear(128, 64), nn.ReLU())
        self.score_head = nn.Sequential(nn.Linear(192, 64), nn.ReLU(), nn.Linear(64, 1))
        self.value_head = nn.Sequential(nn.Linear(128, 64), nn.ReLU(), nn.Linear(64, 1))

    def forward(self, state: torch.Tensor, candidates: torch.Tensor, mask: torch.Tensor):
        if state.ndim != 2 or candidates.ndim != 3 or mask.shape != candidates.shape[:2]:
            raise ValueError("Expected batched state, candidate features and mask")
        if state.shape[0] != candidates.shape[0] or mask.dtype != torch.bool:
            raise ValueError("Batch mismatch or non-boolean mask")
        embed = self.candidate_encoder(candidates)
        denom = mask.sum(dim=1, keepdim=True).clamp_min(1)
        pooled = (embed * mask.unsqueeze(-1)).sum(dim=1) / denom
        global_embed = self.state_encoder(state)
        shared = torch.cat((global_embed, pooled), dim=-1)
        values = self.value_head(shared).squeeze(-1)
        scores = self.score_head(torch.cat((embed, shared[:, None, :].expand(-1, embed.shape[1], -1)), dim=-1)).squeeze(-1)
        if self.dueling:
            advantage_mean = (scores * mask).sum(dim=1, keepdim=True) / denom
            scores = values[:, None] + scores - advantage_mean
        return scores.masked_fill(~mask, -torch.inf), values


def masked_distribution(scores: torch.Tensor, mask: torch.Tensor):
    """Return probabilities, finite supported log-probs and entropy.

    Empty rows are rejected at a policy boundary, rather than interpreted as a
    fictitious hover. Invalid entries have probability and log-probability 0;
    this avoids 0 * -infinity in exact categorical SAC expectations.
    """
    if scores.shape != mask.shape or not mask.any(dim=-1).all():
        raise ValueError("Categorical distribution requires a feasible action in each row")
    logp = F.log_softmax(scores.masked_fill(~mask, -torch.inf), dim=-1)
    logp = torch.where(mask, logp, torch.zeros_like(logp))
    probabilities = torch.where(mask, logp.exp(), torch.zeros_like(logp))
    entropy = -(probabilities * logp).sum(dim=-1)
    return probabilities, logp, entropy


@dataclass(frozen=True)
class Transition:
    sample: TrainingSample
    action: int
    reward: float
    next_sample: TrainingSample | None
    terminated: bool
    discount: float = 1.0


class NStepAccumulator:
    """Episode-local n-step returns; administrative truncation never flushes."""

    def __init__(self, n: int = 3, gamma: float = 1.0):
        if n < 1 or not 0 <= gamma <= 1:
            raise ValueError("Invalid n-step settings")
        self.n, self.gamma = int(n), float(gamma)
        self.pending = deque()

    def _emit(self):
        reward, discount = 0.0, 1.0
        last = None
        for item in list(self.pending)[:self.n]:
            reward += discount * float(item.reward)
            discount *= self.gamma * item.discount
            last = item
            if item.terminated:
                break
        first = self.pending.popleft()
        return Transition(first.sample, first.action, reward, last.next_sample, last.terminated, discount)

    def append(self, item: Transition):
        if self.pending and self.pending[-1].terminated:
            raise ValueError("A terminal queue must already have been flushed")
        self.pending.append(item)
        output = []
        if len(self.pending) >= self.n:
            output.append(self._emit())
        if item.terminated:
            while self.pending:
                output.append(self._emit())
        return output

    def state_dict(self):
        return {"n": self.n, "gamma": self.gamma, "pending": list(self.pending)}

    def load_state_dict(self, state):
        if state["n"] != self.n or state["gamma"] != self.gamma:
            raise ValueError("n-step checkpoint config mismatch")
        self.pending = deque(state["pending"])


def generalized_advantage(rewards, values, next_values, terminated, *, gamma=1.0, lam=0.95):
    """GAE for one contiguous stream, retaining cutoff bootstrap values."""
    rewards, values, next_values = (np.asarray(x, dtype=np.float64) for x in (rewards, values, next_values))
    terminated = np.asarray(terminated, dtype=bool)
    if rewards.shape != values.shape or values.shape != next_values.shape or values.shape != terminated.shape:
        raise ValueError("GAE array shape mismatch")
    advantage = np.zeros_like(rewards)
    tail = 0.0
    for t in range(len(rewards) - 1, -1, -1):
        alive = 1.0 - float(terminated[t])
        delta = rewards[t] + gamma * alive * next_values[t] - values[t]
        tail = delta + gamma * lam * alive * tail
        advantage[t] = tail
    return advantage, advantage + values


def nstep_advantage(rewards, values, bootstrap, terminated, *, gamma=1.0):
    """A2C rollout return for one stream; bootstrap at live minibatch boundary."""
    rewards, values = (np.asarray(x, dtype=np.float64) for x in (rewards, values))
    terminated = np.asarray(terminated, dtype=bool)
    returns = np.empty_like(rewards)
    tail = float(bootstrap)
    for t in range(len(rewards) - 1, -1, -1):
        tail = rewards[t] + gamma * (not terminated[t]) * tail
        returns[t] = tail
    return returns - values, returns


def _chunks(samples: Sequence[TrainingSample], token_limit: int):
    """Contiguous microbatches whose padded candidate count fits a token cap."""
    yield from _length_chunks([len(sample.mask) for sample in samples], token_limit)


def _length_chunks(lengths, token_limit):
    begin, maximum = 0, 0
    for end, length in enumerate(lengths):
        proposed = max(maximum, length)
        if end > begin and proposed * (end - begin + 1) > token_limit:
            yield begin, end
            begin, maximum = end, length
        else:
            maximum = proposed
    if begin < len(lengths):
        yield begin, len(lengths)


def _transition_chunks(transitions, token_limit):
    lengths = [max(len(item.sample.mask), len(item.next_sample.mask) if item.next_sample is not None else 0)
               for item in transitions]
    yield from _length_chunks(lengths, token_limit)


class Learner:
    """CPU learner and deployment actor; all optimizer/target state is resumable."""

    METHODS = {"a2c", "ppo", "dqn", "d3qn", "sac"}

    def __init__(self, method: str, state_dim: int, seed: int, lr: float = 3e-4,
                 feature_dim: int = 8, token_limit: int = 32768,
                 entropy_weight: float = 0.01, critic_weight: float = 0.5):
        if method not in self.METHODS:
            raise ValueError("Unknown learner method")
        torch.set_num_threads(1)
        self.method, self.state_dim, self.feature_dim = method, int(state_dim), int(feature_dim)
        self.seed, self.lr, self.token_limit = int(seed), float(lr), int(token_limit)
        self.entropy_weight, self.critic_weight = float(entropy_weight), float(critic_weight)
        # Isolate initialization from other concurrently constructed policies.
        with torch.random.fork_rng(devices=[]):
            torch.manual_seed(self.seed)
            self.net = CandidateNetwork(self.state_dim, self.feature_dim, dueling=(method == "d3qn"))
            if method == "sac":
                self.q1 = CandidateNetwork(self.state_dim, self.feature_dim)
                self.q2 = CandidateNetwork(self.state_dim, self.feature_dim)
        self.optimizer = torch.optim.Adam(self.net.parameters(), lr=self.lr)
        self.target = copy.deepcopy(self.net).requires_grad_(False) if method in {"dqn", "d3qn"} else None
        self.q_optimizer = self.alpha_optimizer = None
        self.log_alpha = None
        if method == "sac":
            self.target_q1, self.target_q2 = copy.deepcopy(self.q1).requires_grad_(False), copy.deepcopy(self.q2).requires_grad_(False)
            self.q_optimizer = torch.optim.Adam(list(self.q1.parameters()) + list(self.q2.parameters()), lr=self.lr)
            self.log_alpha = torch.tensor(float(np.log(0.1)), dtype=torch.float32, requires_grad=True)
            self.alpha_optimizer = torch.optim.Adam([self.log_alpha], lr=self.lr)
        self.updates = 0
        self.rng = np.random.default_rng(self.seed)

    @property
    def alpha(self):
        return self.log_alpha.exp() if self.log_alpha is not None else torch.tensor(0.0)

    def act(self, sample: TrainingSample, rng=None, *, explore: bool = False, epsilon: float = 0.0):
        """Argmax ties follow canonical input order; stochastic RNG is explicit."""
        if not sample.mask.any():
            return None, 0.0, 0.0
        rng = self.rng if rng is None else rng
        with torch.no_grad():
            scores, value = self.net(*collate([sample]))
            if self.method in {"dqn", "d3qn"}:
                ids = np.flatnonzero(sample.mask)
                action = int(rng.choice(ids)) if explore and rng.random() < epsilon else int(_canonical_argmax(scores, [sample])[0])
                return action, 0.0, float(value[0])
            probabilities, logp, _ = masked_distribution(scores, torch.tensor(sample.mask[None].copy()))
            if explore:
                probs = probabilities[0].numpy().astype(np.float64)
                probs /= probs.sum()
                action = int(rng.choice(len(probs), p=probs))
            else:
                action = int(_canonical_argmax(scores, [sample])[0])
            return action, float(logp[0, action]), float(value[0])

    def value(self, sample: TrainingSample | None):
        if sample is None or not sample.mask.any():
            return 0.0
        with torch.no_grad():
            return float(self.net(*collate([sample]))[1][0])

    def _check_loss(self, loss):
        if not torch.isfinite(loss):
            raise FloatingPointError("Nonfinite optimization objective")

    def _step(self, optimizer, parameters):
        torch.nn.utils.clip_grad_norm_(parameters, 1.0, error_if_nonfinite=True)
        optimizer.step()

    def sync_target(self):
        if self.target is None:
            raise ValueError("No hard target for this method")
        self.target.load_state_dict(self.net.state_dict())

    def soft_update(self, tau=0.005):
        if self.method != "sac":
            raise ValueError("No SAC targets for this method")
        with torch.no_grad():
            for source, target in ((self.q1, self.target_q1), (self.q2, self.target_q2)):
                for parameter, target_parameter in zip(source.parameters(), target.parameters(), strict=True):
                    target_parameter.lerp_(parameter, float(tau))

    def _q_targets(self, transitions):
        targets = torch.tensor([float(item.reward) for item in transitions], dtype=torch.float32)
        live = [i for i, item in enumerate(transitions) if not item.terminated]
        for i in live:
            sample = transitions[i].next_sample
            if sample is None or not sample.mask.any():
                raise ValueError("Nonterminal replay transition has no feasible next action")
        if live:
            samples = [transitions[i].next_sample for i in live]
            with torch.no_grad():
                inputs = collate(samples)
                target_q = self.target(*inputs)[0]
                if self.method == "d3qn":
                    selected = _canonical_argmax(self.net(*inputs)[0], samples)
                    future = target_q.gather(1, selected[:, None]).squeeze(1)
                else:
                    future = target_q.max(dim=1).values
                targets[live] += torch.tensor([transitions[i].discount for i in live], dtype=torch.float32) * future
        return targets

    def q_update(self, transitions: Sequence[Transition]):
        if self.method not in {"dqn", "d3qn"} or not transitions:
            raise ValueError("Q update requires nonempty DQN replay batch")
        self.optimizer.zero_grad(set_to_none=True)
        samples = [item.sample for item in transitions]
        # Bound both current and next padded batches, including dense next nodes.
        loss_sum = 0.0
        for begin, end in _transition_chunks(transitions, self.token_limit):
            items = transitions[begin:end]
            inputs = collate(samples[begin:end])
            selected = torch.tensor([item.action for item in items], dtype=torch.long)
            if not inputs[2].gather(1, selected[:, None]).all():
                raise ValueError("Replay contains an infeasible action")
            predicted = self.net(*inputs)[0].gather(1, selected[:, None]).squeeze(1)
            target = self._q_targets(items)
            loss = F.smooth_l1_loss(predicted, target, reduction="sum") / len(transitions)
            self._check_loss(loss)
            loss.backward()
            loss_sum += float(loss.detach())
        self._step(self.optimizer, self.net.parameters())
        self.updates += 1
        return {"q_loss": loss_sum, "batch": len(transitions), "updates": self.updates}

    def actor_critic_update(self, samples, actions, old_logps, advantages, returns, ppo=True):
        if self.method not in {"a2c", "ppo"} or not samples:
            raise ValueError("Actor critic update requires nonempty on-policy rollout")
        if not all(len(x) == len(samples) for x in (actions, old_logps, advantages, returns)):
            raise ValueError("On-policy batch length mismatch")
        self.optimizer.zero_grad(set_to_none=True)
        metrics = {"policy_loss": 0.0, "value_loss": 0.0, "entropy": 0.0}
        for begin, end in _chunks(samples, self.token_limit):
            inputs = collate(samples[begin:end])
            scores, values = self.net(*inputs)
            _, logp, entropy = masked_distribution(scores, inputs[2])
            chosen = torch.tensor(np.asarray(actions[begin:end]).copy(), dtype=torch.long)
            if not inputs[2].gather(1, chosen[:, None]).all():
                raise ValueError("On-policy rollout contains an infeasible action")
            selected_logp = logp.gather(1, chosen[:, None]).squeeze(1)
            adv = torch.tensor(np.asarray(advantages[begin:end]).copy(), dtype=torch.float32)
            ret = torch.tensor(np.asarray(returns[begin:end]).copy(), dtype=torch.float32)
            old = torch.tensor(np.asarray(old_logps[begin:end]).copy(), dtype=torch.float32)
            if ppo:
                ratio = (selected_logp - old).exp()
                policy_loss = -torch.minimum(ratio * adv, ratio.clamp(0.8, 1.2) * adv).sum() / len(samples)
            else:
                policy_loss = -(selected_logp * adv).sum() / len(samples)
            value_loss = (values - ret).square().sum() / len(samples)
            ent = entropy.sum() / len(samples)
            loss = policy_loss + self.critic_weight * value_loss - self.entropy_weight * ent
            self._check_loss(loss)
            loss.backward()
            for name, value in (("policy_loss", policy_loss), ("value_loss", value_loss), ("entropy", ent)):
                metrics[name] += float(value.detach())
        self._step(self.optimizer, self.net.parameters())
        self.updates += 1
        return dict(metrics, batch=len(samples), updates=self.updates)

    def sac_update(self, transitions: Sequence[Transition], tau=0.005):
        if self.method != "sac" or not transitions:
            raise ValueError("SAC update requires nonempty replay batch")
        samples = [item.sample for item in transitions]
        self.q_optimizer.zero_grad(set_to_none=True)
        critic_sum = 0.0
        for begin, end in _transition_chunks(transitions, self.token_limit):
            items = transitions[begin:end]
            target = torch.tensor([item.reward for item in items], dtype=torch.float32)
            live = [i for i, item in enumerate(items) if not item.terminated]
            if live:
                future_samples = [items[i].next_sample for i in live]
                if any(sample is None or not sample.mask.any() for sample in future_samples):
                    raise ValueError("Nonterminal SAC transition lacks a feasible next action")
                with torch.no_grad():
                    nxt = collate(future_samples)
                    scores = self.net(*nxt)[0]
                    prob, logp, _ = masked_distribution(scores, nxt[2])
                    qmin = torch.minimum(self.target_q1(*nxt)[0], self.target_q2(*nxt)[0])
                    qmin = torch.where(nxt[2], qmin, torch.zeros_like(qmin))
                    expected = (prob * (qmin - self.alpha.detach() * logp)).sum(dim=1)
                    target[live] += torch.tensor([items[i].discount for i in live], dtype=torch.float32) * expected
            inputs = collate(samples[begin:end])
            actions = torch.tensor([item.action for item in items], dtype=torch.long)
            if not inputs[2].gather(1, actions[:, None]).all():
                raise ValueError("SAC replay contains an infeasible action")
            q1 = self.q1(*inputs)[0].gather(1, actions[:, None]).squeeze(1)
            q2 = self.q2(*inputs)[0].gather(1, actions[:, None]).squeeze(1)
            loss = ((q1 - target).square().sum() + (q2 - target).square().sum()) / len(transitions)
            self._check_loss(loss)
            loss.backward()
            critic_sum += float(loss.detach())
        self._step(self.q_optimizer, list(self.q1.parameters()) + list(self.q2.parameters()))
        self.optimizer.zero_grad(set_to_none=True)
        self.alpha_optimizer.zero_grad(set_to_none=True)
        actor_sum = alpha_sum = entropy_sum = target_entropy_sum = 0.0
        for begin, end in _chunks(samples, self.token_limit):
            inputs = collate(samples[begin:end])
            scores = self.net(*inputs)[0]
            prob, logp, entropy = masked_distribution(scores, inputs[2])
            with torch.no_grad():
                qmin = torch.minimum(self.q1(*inputs)[0], self.q2(*inputs)[0])
                qmin = torch.where(inputs[2], qmin, torch.zeros_like(qmin))
            actor_loss = (prob * (self.alpha.detach() * logp - qmin)).sum() / len(transitions)
            target_entropy = 0.8 * inputs[2].sum(dim=1).float().log()
            alpha_loss = (self.log_alpha * (entropy.detach() - target_entropy)).sum() / len(transitions)
            self._check_loss(actor_loss + alpha_loss)
            actor_loss.backward()
            alpha_loss.backward()
            actor_sum += float(actor_loss.detach())
            alpha_sum += float(alpha_loss.detach())
            entropy_sum += float(entropy.detach().sum()) / len(transitions)
            target_entropy_sum += float(target_entropy.sum()) / len(transitions)
        self._step(self.optimizer, self.net.parameters())
        self._step(self.alpha_optimizer, [self.log_alpha])
        self.soft_update(tau)
        self.updates += 1
        return {"critic_loss": critic_sum, "actor_loss": actor_sum, "alpha_loss": alpha_sum,
                "alpha": float(self.alpha.detach()), "entropy": entropy_sum,
                "target_entropy": target_entropy_sum, "batch": len(transitions), "updates": self.updates}

    def state_dict(self):
        state = {"schema": 1, "method": self.method, "state_dim": self.state_dim,
                 "feature_dim": self.feature_dim, "seed": self.seed, "lr": self.lr,
                 "token_limit": self.token_limit, "entropy_weight": self.entropy_weight,
                 "critic_weight": self.critic_weight, "net": self.net.state_dict(),
                 "optimizer": self.optimizer.state_dict(), "updates": self.updates,
                 "rng": self.rng.bit_generator.state}
        if self.target is not None:
            state["target"] = self.target.state_dict()
        if self.method == "sac":
            for name in ("q1", "q2", "target_q1", "target_q2"):
                state[name] = getattr(self, name).state_dict()
            state.update(log_alpha=self.log_alpha.detach().clone(), q_optimizer=self.q_optimizer.state_dict(),
                         alpha_optimizer=self.alpha_optimizer.state_dict())
        return copy.deepcopy(state)

    def load_state_dict(self, state):
        for name in ("method", "state_dim", "feature_dim", "seed", "lr", "token_limit", "entropy_weight", "critic_weight"):
            if state[name] != getattr(self, name):
                raise ValueError(f"Learner checkpoint configuration mismatch: {name}")
        if state["schema"] != 1:
            raise ValueError("Unsupported learner checkpoint schema")
        self.net.load_state_dict(state["net"])
        self.optimizer.load_state_dict(state["optimizer"])
        self.updates = state["updates"]
        self.rng.bit_generator.state = state["rng"]
        if self.target is not None:
            self.target.load_state_dict(state["target"])
        if self.method == "sac":
            for name in ("q1", "q2", "target_q1", "target_q2"):
                getattr(self, name).load_state_dict(state[name])
            with torch.no_grad():
                self.log_alpha.copy_(state["log_alpha"])
            self.q_optimizer.load_state_dict(state["q_optimizer"])
            self.alpha_optimizer.load_state_dict(state["alpha_optimizer"])


def deployment_actor(learner: Learner):
    """Return actor/Q only; critics, targets, replay and optimizers stay offline."""
    return {"schema": 1, "method": learner.method, "state_dim": learner.state_dim,
            "feature_dim": learner.feature_dim, "net": copy.deepcopy(learner.net.state_dict())}
