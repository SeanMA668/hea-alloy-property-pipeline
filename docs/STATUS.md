# Project status

Last updated 2026-12-22. Results are in the [README](https://github.com/SeanMA668/hea-alloy-property-pipeline#readme)
and `reports/`; what changed is in `CHANGELOG.md`; the latest full check is `reports/audit.md`.

## Next in Thermo-Calc (access resumes after 2026-12-30)

1. **Rerun T3 first**, in mole %: Mo 32.1, Ta 28.2, Nb 29.4, V 5.2, W balance (5.1).
   If it was entered correctly the first time, the solidus comes back at 2460 °C and the split at
   668 °C. If it was a mass-% error, expect about 2600 °C and no clear split above 500 °C.
2. **BO-2, BO-3, BO-4, BO-5, BO-7, BO-8** (`data/rounds/mobo_proposal.csv`): worth running either way.
3. **BO-1 and BO-6** only if T3 comes back unchanged.
4. Ti/Cr screen (TiNbMoTaW, TiVNbMoTaW, CrMoNbTaW): needs TCHEA8 or later; the project has TCHEA6.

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
