"""Ayrıştırma döngüsü: önce bloklarda yerel ayrıştırıcılar, sonra bütün veride küresel ayrıştırıcılar.
Her adım korunum denetiminden geçer; geçmeyen geri alınır, hata yutulmaz, başarısız deneme tekrarlanmaz,
bütçe ve durma kuralı gürültüden "hikâye uydurmayı" sınırlar. Bağlı: çekirdeğin tüm diğer parçaları.
"""
from __future__ import annotations

import dataclasses
import json
import math
from dataclasses import dataclass
from datetime import datetime
from functools import partial
from typing import Any

import numpy as np

from cekirdek import __version__ as CODE_VERSION
from cekirdek import ayarlar
from cekirdek.bloklama import Block, make_blocks, run_blocks
from cekirdek.gunluk import RunLog, StepRecord
from cekirdek.korunum import check_step
from cekirdek.kovalar import BucketStore, Candidate
from cekirdek.modul_arayuzu import Component, Decomposer, Module, Provenance
from cekirdek.puanlayici import Scorer
from cekirdek.zarf import Envelope, Identity, Payload, lock_payload, loss_digest, payload_digest


@dataclass(frozen=True)
class LoopConfig:
    budget: int = ayarlar.BUDGET
    master_seed: int = 0
    block_size: int | None = None
    overlap: int = 0
    parallel: bool = False
    library_version: str = "0"


@dataclass
class RunResult:
    components: list[Component]
    residual: Payload
    store: BucketStore
    log: RunLog


def residual_is_noise(module: Module, residual: Payload) -> bool:
    """Kalıntı gürültüden ayırt edilemiyor mu? (en büyük sapma, örnek sayısına göre büyüyen bir sigma eşiğinin altında)"""
    karar = module.kalinti_gurultu_mu(residual)
    if karar is not None:
        return bool(karar)
    if module.kind == "partition":
        return module.item_ids(residual).size == 0
    x = module.as_array(residual).astype(np.float64)
    x = x[np.isfinite(x)]
    if x.size == 0:
        return True
    k = max(ayarlar.NOISE_SIGMA_MIN, math.sqrt(2.0 * math.log(max(x.size, 2))) + 1.0)
    level = module.noise_model(residual).level
    return float(np.max(np.abs(x - np.median(x)))) <= k * level


def _key(d: Decomposer, params: dict) -> tuple[str, str]:
    return d.name, json.dumps(params, sort_keys=True, default=str)


def _conservation_summary(report) -> dict:
    return {
        "passed": report.passed,
        "failed": report.failed_names(),
        "checks": [
            {"name": c.name, "passed": c.passed, "value": c.value, "tolerance": c.tolerance, "detail": c.detail}
            for c in report.checks
        ],
    }


def _pass_loop(
    module: Module,
    orig_env: Envelope,
    prior: list[Component],
    residual: Payload,
    decomposers: list[Decomposer],
    budget: int,
    layer: str,
    block_id: int | None,
) -> tuple[list[Component], Payload, list[dict], int, str]:
    """Tek bir katman/blok için ayrıştır → denetle → kabul/geri al döngüsü."""
    orig_digest = payload_digest(orig_env.payload)
    loss_before = loss_digest(orig_env.loss_record)
    residual = lock_payload(residual)
    comps: list[Component] = []
    events: list[dict] = []
    failed: set[tuple[str, str]] = set()
    trials = 0
    order = 0
    while True:
        if residual_is_noise(module, residual):
            return comps, residual, events, trials, "residual_is_noise"
        accepted_this_pass = False
        for d in decomposers:
            for params in d.param_grid():
                key = _key(d, params)
                if key in failed:
                    continue
                if trials >= budget:
                    return comps, residual, events, trials, "budget"
                if residual_is_noise(module, residual):
                    return comps, residual, events, trials, "residual_is_noise"
                base: dict[str, Any] = dict(
                    block_id=block_id, layer=layer, decomposer=d.name, params=dict(params), order=order,
                    conservation=None, error=None, comp_local=None,
                )
                try:
                    ok, _why = d.applicable(residual)
                except Exception as e:
                    ok = False
                    trials += 1
                    order += 1
                    failed.add(key)
                    events.append({**base, "outcome": "error", "error": f"applicable: {type(e).__name__}: {e}"})
                    continue
                if not ok:
                    continue
                trials += 1
                order += 1
                try:
                    raw = d.extract(residual, params)
                    c = dataclasses.replace(
                        raw, provenance=Provenance(d.name, trials, base["order"], block_id)
                    )
                    new_res = lock_payload(module.subtract(residual, c))
                except Exception as e:
                    failed.add(key)
                    events.append({**base, "outcome": "error", "error": f"{type(e).__name__}: {e}"})
                    continue
                if module.kind == "additive":
                    onem = module.bilesen_onemi(c, residual)
                    if onem is None:
                        amp_arr = np.abs(module.as_array(c.materialize()))
                        amp = float(np.max(amp_arr[np.isfinite(amp_arr)], initial=0.0))
                        level = module.noise_model(residual).level
                        onem = amp / level if level > 0 else (np.inf if amp > 0 else 0.0)
                    if onem < 1.0:
                        failed.add(key)
                        events.append({**base, "outcome": "below_noise"})
                        continue
                report = check_step(module, orig_env, orig_digest, loss_before,
                                    prior + comps + [c], residual, new_res, c)
                summary = _conservation_summary(report)
                if not report.passed:
                    failed.add(key)
                    events.append({**base, "outcome": "rolled_back", "conservation": summary})
                    continue
                residual = new_res
                comps.append(c)
                events.append({**base, "outcome": "accepted", "conservation": summary, "comp_local": len(comps) - 1})
                accepted_this_pass = True
        if not accepted_this_pass:
            return comps, residual, events, trials, "no_progress"


def _to_spec(c: Component) -> dict:
    """İşçi süreçten dönebilmesi için bileşeni düz (pickle edilebilir) veriye çevirir."""
    data = c.materialize()
    if isinstance(data, dict) or hasattr(data, "items"):
        data = {k: np.array(v) for k, v in data.items()}
    return {"data": data, "params": dict(c.params), "prov": dataclasses.asdict(c.provenance),
            "unc": c.uncertainty}


def _from_spec(s: dict, data: Payload | None = None) -> Component:
    return Component(params=s["params"], provenance=Provenance(**s["prov"]),
                     data=s["data"] if data is None else data, uncertainty=s["unc"])


def _block_worker(module: Module, payload: Payload, budget: int, whole: bool, block: Block) -> dict:
    ctx = payload if whole else module.take(payload, block.context)
    env = Envelope(ctx, Identity("blok", "", "", module.name, module.version))
    local = [d for d in module.decomposers() if d.scope == "local"]
    comps, residual, events, trials, stop = _pass_loop(module, env, [], env.payload, local, budget,
                                                       "block", block.block_id)
    res = {k: np.array(v) for k, v in residual.items()} if hasattr(residual, "items") else np.array(residual)
    return {"comps": [_to_spec(c) for c in comps], "residual": res, "events": events,
            "trials": trials, "stop": stop}


def run(module: Module, envelope: Envelope, scorer: Scorer, config: LoopConfig) -> RunResult:
    payload = envelope.payload
    additive = module.kind == "additive"

    # --- Blok katmanı ---
    if additive:
        n = module.length(payload)
        blocks = make_blocks(n, config.block_size or n, config.overlap if config.block_size else 0)
        whole = False
    else:
        n = None
        blocks = [Block(0, slice(0, 0), slice(0, 0))]
        whole = True
    worker = partial(_block_worker, module, payload, config.budget, whole)
    outs = run_blocks(worker, blocks, parallel=config.parallel)

    components: list[Component] = []
    residual_parts: list[Payload] = []
    loops: list[tuple[list[dict], int]] = []   # (olaylar, bu döngünün components içindeki başlangıç indeksi)
    stop_reasons: dict[str, str] = {}
    total_trials = 0
    for blk, out in zip(blocks, outs):
        stop_reasons[f"block:{blk.block_id}"] = out["stop"]
        total_trials += out["trials"]
        loops.append((out["events"], len(components)))
        if additive:
            rel = slice(blk.core.start - blk.context.start, blk.core.stop - blk.context.start)
            for s in out["comps"]:
                core_part = module.take(s["data"], rel)
                components.append(_from_spec(s, module.place(core_part, blk.core, n)))
            residual_parts.append(module.take(out["residual"], rel))
        else:
            components.extend(_from_spec(s) for s in out["comps"])
            residual_parts.append(out["residual"])
    residual = module.concat(residual_parts) if additive else residual_parts[0]

    # --- Bütün katmanı ---
    glob = [d for d in module.decomposers() if d.scope == "global"]
    g_comps, residual, g_events, g_trials, g_stop = _pass_loop(
        module, envelope, list(components), residual, glob, config.budget, "global", None
    )
    stop_reasons["global"] = g_stop
    total_trials += g_trials
    loops.append((g_events, len(components)))
    components.extend(g_comps)

    # --- Son korunum denetimi (tüm veri) ---
    final = check_step(module, envelope, payload_digest(envelope.payload), loss_digest(envelope.loss_record),
                       components, residual, residual, None)
    if not final.passed:
        raise RuntimeError(f"son korunum denetimi başarısız: {final.failed_names()}")

    # --- Kovalar ve günlük (block_id sırasıyla, deterministik) ---
    store = BucketStore()
    signatures = module.signatures()
    steps: list[StepRecord] = []
    tick = 0
    for li, (events, offset) in enumerate(loops):
        layer_tag = "g" if li == len(loops) - 1 else f"b{blocks[li].block_id}"
        for ev in events:
            moves: list[dict] = []
            if ev["outcome"] == "accepted":
                idx = offset + ev["comp_local"]
                cid = f"{layer_tag}-{ev['comp_local']}"
                cand = Candidate(id=cid, component_index=idx,
                                 distribution=scorer.score(components[idx], signatures))
                store.add(cand, f"ayrıştırıldı: {ev['decomposer']}", config.library_version, tick)
                moves.append({"id": cid, "new": cand.bucket.value})
            steps.append(StepRecord(
                tick=tick, block_id=ev["block_id"], layer=ev["layer"], decomposer=ev["decomposer"],
                params=ev["params"], order=ev["order"], outcome=ev["outcome"],
                conservation=ev["conservation"], bucket_moves=moves, error=ev["error"],
            ))
            tick += 1

    log = RunLog(
        input_digest=payload_digest(envelope.payload), code_version=CODE_VERSION,
        module_name=module.name, module_version=module.version, library_version=config.library_version,
        master_seed=config.master_seed, started_at=datetime.now().isoformat(timespec="seconds"),
        steps=steps, total_trials=total_trials, stop_reasons=stop_reasons,
    )
    return RunResult(components, residual, store, log)
