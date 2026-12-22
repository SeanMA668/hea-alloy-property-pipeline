# Project status

Last updated 2026-12-22. Results are in the [README](https://github.com/SeanMA668/hea-alloy-property-pipeline#readme)
and `reports/`; what changed is in `CHANGELOG.md`; the latest full check is `reports/audit.md`.

## Next in Thermo-Calc (access resumes after 2026-12-30)

**Follow [`reports/run_plan.md`](https://github.com/SeanMA668/hea-alloy-property-pipeline/blob/main/reports/run_plan.md)**:
entry values, order and expected results. In short: T3 first, then BO-11 to BO-18 in order
(stop after BO-15 if time is short). The earlier batch, BO-1 to BO-10, is optional: most of it was chosen
with a strength model that has since failed. Check each run
with `hea check-run <ID>` before starting the next.

Later: a Ti/Cr screen (TiNbMoTaW, TiVNbMoTaW, CrMoNbTaW) needs TCHEA8 or later; the project has TCHEA6.

## Thermo-Calc rules that caused errors before

- **Mole percent and Celsius** every time; the Property Model Calculator defaults to mass percent
  and kelvin (round 2 was entered in mass % by mistake).
- Composition fields are in the order **Mo, Ta, Nb, V, with W as balance**. Give tables in that
  order (round 3 was shifted one element over).
- The Property Model Calculator's balance element depends on the tree. Check which box is greyed,
  and that the exported column headers name the intended elements.
- Sweep 500–3000 °C; export CSV and PNG with the axis in °C; name files `hea_<ID>.csv/.png`
  (Scheil: `hea_<ID>_scheil`).
- No HEA mobility database (MOBHEA), so Homogenization/Diffusion cannot be used.
- Never commit the Materials Project API key; pass it only as `MP_API_KEY`.
