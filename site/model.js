// Client-side models for the dashboard. Each function mirrors a Python module; all are checked
// against Python by tests/test_dashboard.py (node), using reference values in data.json.
//   gpPredict      pipeline/active_learning.py (solidus and split-temperature GPs)
//   strength       pipeline/strength_model.py (Maresca-Curtin)
//   density        pipeline/hea_properties.density (rule of mixtures)
//   ductility      pipeline/ductility.py (VEC, Pugh ratio B/G, Cauchy pressure; Hill averages)
//   usfPredict     pipeline/mobo.py UsfModel (gamma_usf: rule of mixtures + GP on SQS residuals)
//   creepRel       pipeline/creep.py (power-law creep strength relative to R5-1)
//   dominators     pipeline/mobo.py pareto test (4 objectives)
const ELS = ["W", "Mo", "Ta", "Nb", "V"], FREE = ["Mo", "Ta", "Nb", "V"];
const K_B = 8.617333262e-5, GPA_A3_TO_EV = 1e9 * 1e-30 / 1.602176634e-19;
const K_B_SI = 1.380649e-23;
let D;
function setData(d) { D = d; }

// Gaussian process with RBF kernel: mean k.alpha, variance c - |L^-1 k|^2 (+ noise if given).
function gpCore(X, g, x) {
  const n = X.length, k = new Float64Array(n);
  for (let i = 0; i < n; i++) {
    let s = 0;
    for (let j = 0; j < 5; j++) { const d = (x[j] - X[i][j]) / g.length[j]; s += d * d; }
    k[i] = g.const * Math.exp(-0.5 * s);
  }
  let mu = 0; for (let i = 0; i < n; i++) mu += k[i] * g.alpha[i];
  const v = new Float64Array(n);                       // forward substitution L v = k
  for (let i = 0; i < n; i++) { let s = k[i]; for (let j = 0; j < i; j++) s -= g.L[i][j] * v[j]; v[i] = s / g.L[i][i]; }
  let vv = 0; for (let i = 0; i < n; i++) vv += v[i] * v[i];
  return {mu, varN: Math.max(g.const + (g.noise || 0) - vv, 0)};
}

function gpPredict(g, x) {
  const r = gpCore(D.X, g, x);
  return {mu: r.mu * g.y_std + g.y_mean, sd: Math.sqrt(r.varN) * g.y_std * g.calib};
}

function fractions(c) {
  const t = ELS.reduce((a, e) => a + (c[e] || 0), 0);
  return ELS.map(e => (c[e] || 0) / t);
}

// Maresca-Curtin descriptors: volume misfit, Burgers vector (A), shear modulus (GPa), Poisson.
function descriptors(c) {
  const S = D.strength, f = fractions(c);
  const V = ELS.map(e => S.lattice_A[e] ** 3 / 2);
  const vbar = f.reduce((a, x, i) => a + x * V[i], 0);
  let mis = 0; f.forEach((x, i) => mis += x * (V[i] - vbar) ** 2);
  const C = [0, 1, 2].map(j => f.reduce((a, x, i) => a + x * S.elastic_GPa[ELS[i]][j], 0));
  const mu = Math.sqrt(0.5 * C[2] * (C[0] - C[1])), B = (C[0] + 2 * C[1]) / 3;
  const nu = (3 * B - 2 * mu) / (2 * (3 * B + mu));
  const b = Math.sqrt(3) / 2 * Math.cbrt(2 * vbar);
  return {mis, b, mu, nu, C};
}

function strength(c, T) {
  const S = D.strength, {mis, b, mu, nu} = descriptors(c);
  const pf = (1 + nu) / (1 - nu), x = mis / b ** 6;
  const tau0 = 0.040 * S.alpha ** (-1 / 3) * mu * pf ** (4 / 3) * x ** (2 / 3) * 1e3;
  const de = 2.00 * S.alpha ** (1 / 3) * mu * b ** 3 * pf ** (2 / 3) * x ** (1 / 3) * GPA_A3_TO_EV;
  if (!(de > 0)) return 0;
  const s = K_B * T / de * Math.log(S.eps0 / S.strain_rate), low = 1 - s ** (2 / 3);
  return S.taylor * tau0 * (low > 0.5 ? low : Math.exp(-s / 0.55));
}

function density(c) {
  let m = 0, v = 0;
  ELS.forEach(e => { const x = c[e] / 100; m += x * D.mass[e]; v += x * D.mass[e] / D.rho[e]; });
  return m / v;
}

// pipeline/ductility.py: rule-of-mixtures Cij, Voigt-Reuss-Hill moduli for cubic crystals.
function ductility(c) {
  const f = fractions(c), E = D.strength.elastic_GPa, Dd = D.ductility;
  const [c11, c12, c44] = [0, 1, 2].map(j => f.reduce((a, x, i) => a + x * E[ELS[i]][j], 0));
  const cp = c11 - c12, B = (c11 + 2 * c12) / 3;
  const gv = (cp + 3 * c44) / 5, gr = 5 * cp * c44 / (4 * c44 + 3 * cp), G = 0.5 * (gv + gr);
  const VEC = f.reduce((a, x, i) => a + x * Dd.valence[ELS[i]], 0);
  return {VEC, BG: B / G, cauchy: c12 - c44, B, G, poisson: (3 * B - 2 * G) / (2 * (3 * B + G))};
}

// pipeline/mobo.py UsfModel: gamma_usf = rule of mixtures (MACE elemental) + GP residual.
function usfRom(c) { const f = fractions(c); return f.reduce((a, x, i) => a + x * D.usf.elemental[ELS[i]], 0); }
function usfPredict(c) {
  const U = D.usf, x = fractions(c), r = gpCore(U.X, U, x), rom = usfRom(c);
  let dmin = Infinity; U.X.forEach(t => { let s = 0; for (let j = 0; j < 5; j++) s += (t[j] - x[j]) ** 2; dmin = Math.min(dmin, Math.sqrt(s)); });
  return {mu: rom + r.mu, sd: Math.sqrt(r.varN) * U.calib, rom, dmin};
}

// pipeline/creep.py: ln(creep strength) up to a constant; ratio to the reference alloy R5-1.
function logCreepStrength(c, TmK, TK) {
  const C = D.creep, d = descriptors(c);
  const G = d.mu * 1e9 * (1 - C.kappa * (TK - 300) / TmK), b = d.b * 1e-10;
  return Math.log(G) + (C.q_factor * TmK / TK - Math.log(G * b / (K_B_SI * TK))) / C.n;
}
function creepRel(c, solidusC, Tc) {
  const C = D.creep, T = Tc + 273.15;
  return Math.exp(logCreepStrength(c, solidusC + 273.15, T) - logCreepStrength(C.ref_comp, C.ref_solidus_C + 273.15, T));
}

// Which observed (Thermo-Calc single-phase) alloys dominate y = [solidus, ys1300, density, usf]?
function dominators(y) {
  const s = D.mobo.sense, O = D.mobo.observed;
  return O.filter(o => {
    const z = [o.solidus, o.ys1300, o.density, o.usf];
    let ge = true, gt = false;   // relative tolerance so an alloy never dominates itself by rounding
    for (let j = 0; j < 4; j++) {
      const a = z[j] * s[j], b = y[j] * s[j], tol = 1e-6 * Math.max(1, Math.abs(b));
      if (a < b - tol) ge = false; if (a > b + tol) gt = true;
    }
    return ge && gt;
  }).map(o => o.id);
}

const normCdf = z => 0.5 * (1 + erf(z / Math.SQRT2));
function erf(x) { const t = 1 / (1 + 0.3275911 * Math.abs(x)), y = 1 - (((((1.061405429 * t - 1.453152027) * t) + 1.421413741) * t - 0.284496736) * t + 0.254829592) * t * Math.exp(-x * x); return x >= 0 ? y : -y; }

function full(c) { const w = 100 - FREE.reduce((a, e) => a + c[e], 0); return {W: w, ...c}; }

function predict(c) {
  const fc = full(c), x = ELS.map(e => fc[e] / 100);
  const sol = gpPredict(D.gp_solidus, x), sp = gpPredict(D.gp_split, x);
  let dmin = Infinity; D.X.forEach(r => { let s = 0; for (let j = 0; j < 5; j++) s += (r[j] - x[j]) ** 2; dmin = Math.min(dmin, Math.sqrt(s)); });
  const duct = ductility(fc), usf = usfPredict(fc);
  const creep = {};
  D.creep.temps_C.forEach(T => {
    creep[T] = {mid: creepRel(fc, sol.mu, T), lo: creepRel(fc, sol.mu - sol.sd, T), hi: creepRel(fc, sol.mu + sol.sd, T)};
  });
  const r = {fc, sol, sp, p: normCdf((D.split_goal - sp.mu) / Math.max(sp.sd, 1e-6)), rho: density(fc),
             ys25: strength(fc, 298.15), ys1300: strength(fc, 1573.15), dmin, duct, usf, creep};
  r.dominatedBy = dominators([r.sol.mu, r.ys1300, r.rho, r.usf.mu]);
  return r;
}


if (typeof module !== "undefined") module.exports = {setData, predict, full, ductility, usfPredict, creepRel, dominators, strength, density};
