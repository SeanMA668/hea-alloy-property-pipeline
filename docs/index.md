# hea-design

Python tools for designing **W-Mo-Ta-Nb-V refractory high-entropy alloys**: surrogates
trained on 50 Thermo-Calc (TCHEA6) calculations, a physics-based strength model, ductility
and creep screens, cost and supply risk, and constrained multi-objective Bayesian
optimization. The scientific write-ups are in
[`reports/`](https://github.com/SeanMA668/hea-alloy-property-pipeline/tree/main/reports)
and the project README; this site documents how to **use** the code.

- [Quickstart](quickstart.md): install, the `hea` command, one-line predictions.
- [Python API](api.md): `pipeline.api.predict(composition)`.
- [Model cards](models/index.md): inputs, validation and limitations of each model.
- [Reproducibility](reproducibility.md): pinned environment, Docker, rebuilding every report.
- Changelog: `CHANGELOG.md` in the repository root.

!!! warning "Calculated, not measured"
    Every number the package produces is a model prediction. Solidus and phase stability
    come from Thermo-Calc's TCHEA6 database via a surrogate, strength from an analytic
    model checked against four measured alloys, and creep is a relative ranking only.
    Read the model card before using a number for a decision.
