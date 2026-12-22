"""Command-line entry point: ``hea <command> [args]``.

Each command runs an existing ``python -m pipeline.<module>`` script unchanged (same
arguments, same outputs); the CLI only gives them one discoverable name. ``hea predict``
calls :func:`pipeline.api.predict`, and ``hea reports`` regenerates every report that can
be rebuilt from committed data.

Examples::

    hea list
    hea creep
    hea mobo --batch 8
    hea predict W=35 Mo=21.4 Ta=28.8 Nb=8.4 V=6.4
    hea reports
"""

from __future__ import annotations

import argparse
import json
import runpy
import sys

# command -> (module, one-line description, needs)
COMMANDS: dict[str, tuple[str, str, str]] = {
    "screen": ("hea_model", "ML screen: features + Random Forest P(BCC) on random compositions", ""),
    "properties": ("hea_properties", "Random-forest property predictions from the MPEA dataset", ""),
    "calphad-summary": ("calphad_summary", "Summarise Thermo-Calc exports in data/calphad/", ""),
    "calphad-vs-ml": ("calphad_vs_ml", "Compare Thermo-Calc phases with the ML screen", ""),
    "active-learning": ("active_learning", "Propose the next Thermo-Calc batch (writes a round file)", ""),
    "study-design": ("study_design", "Propose a multi-objective Thermo-Calc batch (writes a round file)", ""),
    "check-run": ("check_run", "Was a Thermo-Calc run entered correctly? (hea check-run BO-2)", ""),
    "run-plan": ("run_plan", "Order and expected results of the next Thermo-Calc session", ""),
    "study-results": ("study_results", "Study summary table and CSV", ""),
    "isopleth-check": ("isopleth_check", "Surrogates vs a Thermo-Calc phase diagram they never saw", ""),
    "figures": ("figures", "README figures", ""),
    "finalists": ("finalists", "Finalist validation report", ""),
    "sensitivity": ("sensitivity", "Composition sensitivity of the surrogates", ""),
    "tolerance": ("tolerance", "How far a finalist can drift and stay single-phase", ""),
    "cost": ("cost_supply", "Raw-material cost and supply risk", ""),
    "ashby": ("ashby", "Melting point vs density against EduPack references", ""),
    "benchmark": ("benchmark_search", "Search-strategy benchmark on a surrogate stand-in", ""),
    "strength": ("strength_model", "Maresca-Curtin yield strength report", ""),
    "strength-retention": (
        "strength_retention",
        "High-temperature strength test (failed, kept as a record)",
        "",
    ),
    "strength-new-data": (
        "strength_new_data",
        "Strength model on nine unseen alloys (failed)",
        "",
    ),
    "strength-refit": ("strength_refit", "Forest retrained on in-system data, leave-one-paper-out", ""),
    "film-hardness": ("film_hardness", "Composition trends against film nanohardness", ""),
    "moduli-check": ("moduli_check", "Rule-of-mixtures moduli against DFT", ""),
    "ductility": ("ductility", "Ductility indicator screen", ""),
    "creep": ("creep", "Power-law creep ranking relative to R5-1", ""),
    "mobo": ("mobo", "Constrained multi-objective Bayesian optimization (EHVI)", ""),
    "mobo-robust": ("mobo_robust", "Batch chosen without the strength objective", ""),
    "mlip-strength": ("mlip_strength", "MACE volumes vs Vegard's law (report only)", ""),
    "mlip-planar": ("mlip_planar", "MACE planar-fault check (--compute needs [mlip])", "mlip for --compute"),
    "mlip-alloy-d": ("mlip_alloy_d", "Alloy Rice D from SQS (--compute needs [mlip])", "mlip for --compute"),
    "mlip-volumes": ("mlip_volumes", "Relax random alloys with MACE", "mlip"),
    "mlip-vacancy": (
        "mlip_vacancy",
        "MACE vacancy-energy check (--pure/--alloy need [mlip])",
        "mlip for --pure/--alloy",
    ),
    "validation": (
        "validation",
        "Validation and uncertainty report (strength vs T, Monte Carlo, GP coverage)",
        "",
    ),
    "dashboard": ("dashboard", "Export site/data.json for the browser dashboard", ""),
}

# Reports that rebuild from committed data only (no Thermo-Calc, MACE or API key), in
# dependency order. Not included: active-learning and study-design (each run writes a new
# round file) and screen (results.md records Materials Project entries, so it needs a key).
REPORT_ORDER = [
    "calphad-summary",
    "calphad-vs-ml",
    "properties",
    "study-results",
    "figures",
    "finalists",
    "sensitivity",
    "tolerance",
    "cost",
    "ashby",
    "strength",
    "strength-retention",
    "strength-new-data",
    "moduli-check",
    "film-hardness",
    "strength-refit",
    "ductility",
    "creep",
    "mlip-strength",
    "mlip-planar",
    "mlip-alloy-d",
    "mlip-vacancy",
    "mobo",
    "mobo-robust",
    "validation",
    "isopleth-check",
    "benchmark",
    "dashboard",
]


def run_module(command: str, args: list[str]) -> None:
    """Run ``python -m pipeline.<module> *args`` in this process."""
    module = COMMANDS[command][0]
    saved = sys.argv
    sys.argv = [f"pipeline.{module}", *args]
    try:
        runpy.run_module(f"pipeline.{module}", run_name="__main__", alter_sys=True)
    finally:
        sys.argv = saved


def _parse_composition(tokens: list[str]) -> dict[str, float]:
    comp: dict[str, float] = {}
    for tok in tokens:
        if "=" not in tok:
            raise SystemExit(f"expected ELEMENT=percent, got {tok!r}")
        el, val = tok.split("=", 1)
        comp[el.strip()] = float(val)
    return comp


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in ("-h", "--help", "help"):
        print(__doc__)
        print("Run `hea list` for all commands.")
        return 0
    cmd, rest = argv[0], argv[1:]
    if cmd == "list":
        width = max(map(len, COMMANDS))
        for name, (module, desc, needs) in COMMANDS.items():
            extra = f"  [needs {needs}]" if needs else ""
            print(f"{name:<{width}}  {desc} (pipeline.{module}){extra}")
        print(f"{'predict':<{width}}  Every modelled property for one composition (pipeline.api)")
        print(f"{'reports':<{width}}  Regenerate all reports buildable from committed data")
        return 0
    if cmd == "predict":
        ap = argparse.ArgumentParser(prog="hea predict")
        ap.add_argument("composition", nargs="+", help="mole percent, e.g. W=35 Mo=21.4 ...")
        ap.add_argument("--no-gp", action="store_true", help="skip the Gaussian-process surrogates")
        a = ap.parse_args(rest)
        from pipeline.api import predict

        out = predict(_parse_composition(a.composition), surrogates=not a.no_gp)
        print(json.dumps(out, indent=2))
        return 0
    from pipeline import paths as P

    if not P.IN_REPO and (cmd == "reports" or cmd in COMMANDS):
        print(
            f"`hea {cmd}` reads and writes files of the repository, so it needs a clone "
            "(see docs/quickstart.md). `hea predict` works without one.",
            file=sys.stderr,
        )
        return 2
    if cmd == "reports":
        for name in REPORT_ORDER:
            print(f"== hea {name}", flush=True)
            run_module(name, [])
        return 0
    if cmd not in COMMANDS:
        print(f"unknown command {cmd!r}; run `hea list`", file=sys.stderr)
        return 2
    run_module(cmd, rest)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
