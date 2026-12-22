# Pre-registration: the random-forest strength model on the same unseen alloys

Written, committed and pushed 2026-12-22 before the forest was applied to these alloys. Known: the
measured values (used in `reports/strength_new_data.md`) and the Maresca-Curtin (MC) result. Not
known: any forest prediction for them.

Model: exactly as in `pipeline/hea_properties.py` (500 trees, seed 42, trained on every single-phase BCC
compression test in the MPEA dataset). None of the nine new compositions is in its training data; this
is checked in code. Same data rules as the MC test.

The forest is the better choice for absolute strength only if all hold:
- (a) mean error at 25 C on the nine alloys <= 196 MPa, its cross-validated error;
- (b) that error is below both MC's (346 MPa) and the constant guess (319 MPa);
- (c) Spearman correlation at 25 C >= 0.60;
- (d) mean error at 1000 C and above (averaged per alloy) below MC's (199 MPa).
If all pass, recommend it to the owner beside MC. If (a) or (c) fails, neither model is reliable for
new compositions at room temperature, and the README says so. No default changes either way.
