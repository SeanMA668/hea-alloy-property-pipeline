#!/usr/bin/env python3
"""
check_run.py - Was a Thermo-Calc run entered correctly? Check it before starting the next one.

Ten alloys of this study were calculated at the wrong composition (values typed as mass %, or
shifted one element over) and found only later. This compares a new export with what the
Gaussian processes, fitted on every other calculated alloy, predict for
  - the composition as planned,
  - the planned values read as mass %,
  - the planned values shifted by 1-4 element positions,
and says which one fits. Suspect alloys (T3) and the alloy itself are left out of the fit.

Rule: a run is "ok" if both the solidus and the split temperature are within TOL of the
prediction for the planned composition. Otherwise, if one of the entry errors fits within TOL,
that error is reported; if none does, the run is "unexplained" (a real surprise or another
mistake). TOL was fixed before the rule was scored on the study's own history (`--validate`).

Usage: python -m pipeline.check_run BO-2 [path/to/export.csv]   (default data/calphad/hea_<ID>.csv)
       python -m pipeline.check_run T3 new_T3.csv --accept      (the rerun replaces a mass-% run)
       python -m pipeline.check_run --validate                  (score on past runs)

--accept keeps both results: the old export becomes hea_<ID>m.csv at the composition it was
really calculated at (added to calphad_extra_points.csv, like R2-1m...R2-5m), and the new
export becomes hea_<ID>.csv. It refuses unless the new run fits the planned composition and
the old one fits the mass-% reading.
"""
from __future__ import annotations

import argparse
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

from pipeline import active_learning as al
from pipeline import paths as P
from pipeline.calphad_summary import summarise
from pipeline.composition import mass_to_mole

ENTRY_ORDER = ["Mo", "Ta", "Nb", "V", "W"]      # Thermo-Calc's field order, W as balance
TOL = {"solidus_C": 40.0, "split_C": 80.0}      # C
SUSPECT = ("T3",)                              # left out of every fit until it is rerun
SWEEP_MIN = 500.0


def variants(x: np.ndarray) -> dict[str, np.ndarray]:
    """Fractions (al.ELS order) actually calculated under each entry mistake."""
    out = {"as planned": x, "typed as mass %": mass_to_mole(x, al.ELS)}
    v = x[[al.ELS.index(e) for e in ENTRY_ORDER]]
    back = [ENTRY_ORDER.index(e) for e in al.ELS]
    for k in range(1, 5):
        out[f"shifted {k} element(s)"] = np.roll(v, k)[back]
    return out


def judge(x: np.ndarray, solidus: float, split: float, train: pd.DataFrame, seed: int = 0) -> tuple[str, pd.DataFrame]:
    """Verdict and the comparison table for planned fractions x and the calculated result."""
    warnings.filterwarnings("ignore", module="sklearn")
    X = train[al.ELS].to_numpy(float) / 100
    vs = variants(np.asarray(x, float))
    V = np.vstack(list(vs.values()))
    t = pd.DataFrame({"variant": list(vs)})
    for col, got in (("solidus_C", solidus), ("split_C", split)):
        mu = al.gp(seed).fit(X, train[col].to_numpy()).predict(V)
        if col == "split_C":
            mu = np.maximum(mu, SWEEP_MIN)      # nothing below the sweep can be observed
        t[f"pred_{col}"], t[f"err_{col}"] = mu, got - mu
    miss = np.maximum(t["err_solidus_C"].abs() / TOL["solidus_C"], t["err_split_C"].abs() / TOL["split_C"])
    t["fits"], t["miss"] = miss <= 1.0, miss
    if t["fits"].iloc[0]:
        return "ok", t
    err = t.iloc[1:]
    best = err.loc[err["miss"].idxmin()]
    return (str(best["variant"]) if best["fits"] else "unexplained"), t


def _training(alloy: str) -> pd.DataFrame:
    d = pd.read_csv(P.COMPARISON)
    known = set(d["alloy"])
    drop = {alloy, *(s for s in SUSPECT if f"{s}m" not in known)}
    return d[~d["alloy"].isin(drop)]


def planned(alloy: str) -> np.ndarray:
    from pipeline.calphad_vs_ml import compositions
    c = compositions()
    if alloy not in c:
        raise SystemExit(f"no planned composition for {alloy!r}; known: {', '.join(c)}")
    return np.array([c[alloy][e] for e in al.ELS], float)


def check(alloy: str, path=None, seed: int = 0) -> tuple[str, pd.DataFrame, dict]:
    s = summarise(path or P.CALPHAD / f"hea_{alloy}.csv")
    if not s["complete"]:
        return "incomplete sweep", pd.DataFrame(), s
    split = max(s["extra"]["second BCC (A2)"][0], SWEEP_MIN) if s["extra"] else SWEEP_MIN
    verdict, t = judge(planned(alloy), s["solidus"], split, _training(alloy), seed)
    return verdict, t, {**s, "split": split}


def accept_rerun(alloy: str, new_file) -> str:
    """Relabel a mass-% run and put the correct rerun in its place. Returns what was done."""
    new, old = Path(new_file), P.CALPHAD / f"hea_{alloy}.csv"
    extra = P.ROUNDS / "calphad_extra_points.csv"
    moved = P.CALPHAD / f"hea_{alloy}m.csv"
    if moved.exists():
        raise SystemExit(f"{moved.name} already exists; nothing changed")
    v_new, *_ = check(alloy, new)
    v_old, *_ = check(alloy, old)
    if v_new != "ok" or v_old != "typed as mass %":
        raise SystemExit(f"not accepted: new run is {v_new!r}, old run is {v_old!r}; nothing changed")
    x = planned(alloy)
    m = dict(zip(al.ELS, (100 * mass_to_mole(x, al.ELS)).round(2)))
    data = new.read_bytes()
    old.rename(moved)
    if old.with_suffix(".png").exists():
        old.with_suffix(".png").rename(moved.with_suffix(".png"))
    old.write_bytes(data)
    e = pd.read_csv(extra)
    row = {"id": f"{alloy}m", "note": f"{alloy} values entered as mass % in Thermo-Calc; mole % shown", **m}
    pd.concat([e, pd.DataFrame([row])])[e.columns].to_csv(extra, index=False)
    return f"old run kept as {moved.name} at " + " ".join(f"{k}{v:g}" for k, v in m.items()) + \
           f"; {old.name} is now the rerun. Next: hea reports, then review the text of the reports."


def validate(seed: int = 0) -> pd.DataFrame:
    """Score the rule on history. Known entry errors, judged against what was planned:
      R2-1m...R2-5m  R2-1...R2-5 typed as mass %
      R3-1...R3-5    R4-1...R4-5 typed one element over
      T3             presumed mass %
    Every alloy except R2-*m and T3 is also judged at its recorded composition (truth "ok").
    The model never sees the alloy judged, nor the later correct run of the same plan."""
    d = pd.read_csv(P.COMPARISON)
    comp = d.set_index("alloy")
    cases = []                                   # (run, alloy holding the planned values, truth)
    for a in d["alloy"]:
        if a in SUSPECT:
            cases.append((a, a, "typed as mass %"))
        elif a.startswith("R2-") and a.endswith("m"):
            cases.append((a, a[:-1], "typed as mass %"))
        else:
            cases.append((a, a, "ok"))
            if a.startswith("R3-"):
                cases.append((a, "R4-" + a[3:], "shifted 1 element(s)"))
    rows = []
    for a, plan, truth in cases:
        x = comp.loc[plan, al.ELS].to_numpy(float)
        train = d[~d["alloy"].isin([a, plan, *SUSPECT])]
        v, _ = judge(x / x.sum(), comp.loc[a, "solidus_C"], comp.loc[a, "split_C"], train, seed)
        rows.append({"alloy": a, "planned_as": plan, "truth": truth, "verdict": v})
    return pd.DataFrame(rows)


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("alloy", nargs="?")
    ap.add_argument("file", nargs="?")
    ap.add_argument("--accept", action="store_true", help="relabel the old mass-%% run and use this one")
    ap.add_argument("--validate", action="store_true")
    a = ap.parse_args(argv)
    if a.validate:
        v = validate()
        bad, good = v[v["truth"] != "ok"], v[v["truth"] == "ok"]
        print(v[(v["verdict"] != "ok") | (v["truth"] != "ok")].to_string(index=False))
        print(f"entry errors identified: {(bad['verdict'] == bad['truth']).sum()}/{len(bad)}; "
              f"flagged at all: {(bad['verdict'] != 'ok').sum()}/{len(bad)}; "
              f"false alarms: {(good['verdict'] != 'ok').sum()}/{len(good)}")
        return
    if not a.alloy:
        ap.error("give an alloy ID, or --validate")
    if a.accept:
        if not a.file:
            ap.error("--accept needs the new export file")
        print(accept_rerun(a.alloy, a.file))
        return
    verdict, t, s = check(a.alloy, a.file)
    if verdict == "incomplete sweep":
        print(f"{a.alloy}: INCOMPLETE. The sweep covers {s['t_min']:.0f}-{s['t_max']:.0f} C and "
              f"{'melts' if s['melted'] else 'never melts'}; it must run from 500 C to above melting.")
        return
    sp = "none above 500" if s["split"] <= SWEEP_MIN else f"{s['split']:.0f}"
    print(f"{a.alloy}: solidus {s['solidus']:.0f} C, split {sp}\n")
    print(t.drop(columns="miss").round(0).to_string(index=False))
    also = t["variant"].iloc[1:][t["fits"].iloc[1:]].tolist()
    ok = "\nOK: fits the planned composition."
    if also:
        ok += f" So would these mistakes, so check the fields by eye: {', '.join(also)}."
    print({"ok": ok,
           "unexplained": "\nUNEXPLAINED: no entry mistake tested here fits. Check the composition fields and "
                          "units; if they are right, this is a real surprise worth keeping."}.get(
        verdict, f"\nPROBABLE ENTRY ERROR: {verdict}. Check the fields (Mo, Ta, Nb, V; W greyed) and rerun."))


if __name__ == "__main__":
    main()
