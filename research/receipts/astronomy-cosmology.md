# Cosmology: flat ΛCDM from DESI DR2 BAO by two code paths, receipt

Run on 2026-12-04, macOS 26.2 arm64, uv 0.13.1, Python 3.12.15, from an empty bench folder with an empty uv cache and no installed Python. Verdict: **pass**, all criteria on both paths.

## Published result

DESI Collaboration, "DESI DR2 Results II: Measurements of Baryon Acoustic Oscillations and Cosmological Constraints", Phys. Rev. D 112, 083515 (2025), https://doi.org/10.1103/tr6y-kpc6 (preprint opened: https://arxiv.org/abs/2503.14738). Equation 17, flat ΛCDM from BAO alone: Ωm = 0.2975 ± 0.0086, h·r_d = 101.54 ± 0.73 Mpc, correlation −0.92.

Data: https://github.com/CobayaSampler/bao_data, folder `desi_bao_dr2`, files `desi_gaussian_bao_ALL_GCcomb_mean.txt` and `_cov.txt` at commit `bb0c1c9009dc76d1391300e169e8df38fd1096db`. Path B uses the `bao_data` v2.6 archive that Cobaya 3.6.2 installs.

## What was run, and how it differs

Path A is this script's own flat ΛCDM distances (Gauss-Legendre quadrature, checked once against `scipy.integrate.quad`), a Gaussian likelihood on the 13 published numbers, flat priors on Ωm and h·r_d, sampled with emcee. Path B is Cobaya with CAMB and the shipped `bao.desi_dr2.desi_bao_all` likelihood, sampling H0 and Ω_c h² with Ω_b h² fixed at 0.02218 and one massive neutrino of 0.06 eV, to R−1 below 0.01. Path A has no neutrinos or radiation in E(z). This reproduces the parameter fit to the published BAO distances, not the measurement of those distances from the galaxy catalogues.

## Pass criteria, written into the script before its first completed run

For each path: posterior mean Ωm within 0.002 of 0.2975; posterior mean h·r_d within 0.18 Mpc of 101.54; both standard deviations within 10 percent of the published ones. And the two paths agree within 0.002 in Ωm.

## Result

| Quantity | Path A (own code, emcee) | Path B (Cobaya, CAMB) | Published |
| --- | --- | --- | --- |
| Ωm | 0.2979 ± 0.0087 | 0.2978 ± 0.0091 | 0.2975 ± 0.0086 |
| h·r_d (Mpc) | 101.51 ± 0.74 | 101.52 ± 0.78 | 101.54 ± 0.73 |
| correlation | −0.93 | −0.94 | −0.92 |

χ² at the best sample of path A: 10.27 for 13 points and 2 parameters. All criteria pass. The path B chain is short (1200 accepted points), so treat its third decimal in Ωm and its widths with that in mind.

## How to rerun

From an empty bench, save the original script below as `work/first-light/cosmology.py` and the full `rework_run.py` under "Bench probe" at the bench root. Use that runner to set the contained caches before uv starts:

```sh
python3 rework_run.py first-result work/first-light/cosmology.py .
```

Set `COBAYA_PACKAGES_PATH` if you want the likelihood data somewhere other than `data/cobaya_packages`.

## Script

```python
# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = [
#     "numpy==2.3.5",
#     "scipy==1.18.1",
#     "requests==2.34.2",
#     "emcee==3.1.6",
#     "matplotlib==3.11.2",
#     "cobaya==3.6.2",
#     "camb==2.0.5",
#     "getdist==1.7.7",
# ]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
"""First light, cosmology: flat LCDM from DESI DR2 BAO alone, by two code paths.

Run from the bench root:  uv run --script work/first-light/cosmology.py

Published value: DESI Collaboration 2025, Phys. Rev. D 112, 083515
(arXiv:2503.14738), equation 17:
    Omega_m = 0.2975 +/- 0.0086,  h r_d = 101.54 +/- 0.73 Mpc,  r = -0.92.

Pass criterion, fixed before the first run, for each path separately:
  1. posterior mean Omega_m within 0.002 of 0.2975 (about a quarter sigma);
  2. posterior mean h r_d within 0.18 Mpc of 101.54 (a quarter sigma);
  3. both standard deviations within 10 percent of the published ones.
And the two paths must agree with each other to 0.002 in Omega_m.

Path A: this file's own flat LCDM distances, the published data vector and
covariance, and emcee. Path B: Cobaya, CAMB and the likelihood shipped with
Cobaya (bao.desi_dr2).
"""
import os
from pathlib import Path

# CAMB is OpenMP code; two threads keep it well behaved on a busy laptop.
os.environ.setdefault("OMP_NUM_THREADS", "2")

import numpy as np
import requests
import emcee
import matplotlib

matplotlib.use("Agg")
import matplotlib as mpl
import matplotlib.pyplot as plt
from scipy.integrate import quad
from cobaya.run import run
from cobaya.install import install

PUB_OM, PUB_OM_E, PUB_HRD, PUB_HRD_E, PUB_R = 0.2975, 0.0086, 101.54, 0.73, -0.92
C_KMS = 299792.458
COMMIT = "bb0c1c9009dc76d1391300e169e8df38fd1096db"
BASE = f"https://raw.githubusercontent.com/CobayaSampler/bao_data/{COMMIT}/desi_bao_dr2/"
STEM = "desi_gaussian_bao_ALL_GCcomb_"

data = Path("data/cosmology")
data.mkdir(parents=True, exist_ok=True)
for kind in ("mean", "cov"):
    f = data / f"{STEM}{kind}.txt"
    if not f.exists():
        r = requests.get(BASE + f.name, timeout=120)
        r.raise_for_status()
        f.write_text(r.text)

rows = [ln.split() for ln in (data / f"{STEM}mean.txt").read_text().splitlines()
        if ln.strip() and not ln.startswith("#")]
z = np.array([float(r[0]) for r in rows])
obs = np.array([float(r[1]) for r in rows])
kind = [r[2] for r in rows]
cov = np.loadtxt(data / f"{STEM}cov.txt")
icov = np.linalg.inv(cov)
print(f"data vector: {len(obs)} numbers at {len(set(z))} effective redshifts")


# ---- path A ---------------------------------------------------------------
nodes, weights = np.polynomial.legendre.leggauss(48)


def model(om, hrd):
    def E(x):
        return np.sqrt(om * (1 + x) ** 3 + 1 - om)

    out = np.empty_like(obs)
    scale = C_KMS / (100.0 * hrd)               # (c / H0) / r_d
    for i, (zi, k) in enumerate(zip(z, kind)):
        x = 0.5 * zi * (nodes + 1)
        dm = scale * 0.5 * zi * np.sum(weights / E(x))
        dh = scale / E(zi)
        out[i] = {"DM_over_rs": dm, "DH_over_rs": dh,
                  "DV_over_rs": (zi * dm**2 * dh) ** (1 / 3)}[k]
    return out


# check the quadrature against scipy once
_x = quad(lambda x: 1 / np.sqrt(0.3 * (1 + x) ** 3 + 0.7), 0, 2.33)[0]
_g = 0.5 * 2.33 * np.sum(weights / np.sqrt(0.3 * (1 + 0.5 * 2.33 * (nodes + 1)) ** 3 + 0.7))
assert abs(_x - _g) < 1e-10


def lnpost(p):
    om, hrd = p
    if not (0.01 < om < 0.99 and 10 < hrd < 1000):
        return -np.inf
    r = obs - model(om, hrd)
    return -0.5 * r @ icov @ r


rng = np.random.default_rng(20261203)
start = np.array([0.30, 101.0]) + rng.normal(0, [0.005, 0.4], (24, 2))
np.random.seed(20261203)
s = emcee.EnsembleSampler(24, 2, lnpost)
s.run_mcmc(start, 6000, progress=False)
tau = s.get_autocorr_time(quiet=True)
chain = s.get_chain(discard=1000, flat=True)
mean_a, std_a = chain.mean(0), chain.std(0)
r_a = np.corrcoef(chain.T)[0, 1]
best = chain[np.argmax(s.get_log_prob(discard=1000, flat=True))]
chi2 = -2 * lnpost(best)
print(f"path A: Omega_m = {mean_a[0]:.4f} +/- {std_a[0]:.4f}, "
      f"h r_d = {mean_a[1]:.2f} +/- {std_a[1]:.2f} Mpc, r = {r_a:.2f}")
print(f"path A: chi2 at best sample {chi2:.2f} for {len(obs)} points and 2 parameters; "
      f"autocorrelation time {tau.max():.0f} steps")

# ---- path B ---------------------------------------------------------------
packages = os.environ.get("COBAYA_PACKAGES_PATH", "data/cobaya_packages")
info = {
    "likelihood": {"bao.desi_dr2.desi_bao_all": None},
    "theory": {"camb": {"extra_args": {"num_massive_neutrinos": 1, "nnu": 3.044}}},
    "params": {
        # With BAO alone only Omega_m and h r_d are constrained. ombh2 is held at
        # a BBN-like value; H0 and omch2 carry the two free directions.
        "ombh2": 0.02218,
        "mnu": 0.06,
        "H0": {"prior": {"min": 40, "max": 100}, "ref": {"dist": "norm", "loc": 68, "scale": 2}, "proposal": 2},
        "omch2": {"prior": {"min": 0.02, "max": 0.3}, "ref": {"dist": "norm", "loc": 0.12, "scale": 0.005}, "proposal": 0.005},
        "omegam": None,
        "rdrag": None,
        "hrd": {"derived": "lambda rdrag, H0: rdrag * H0 / 100"},
    },
    "sampler": {"mcmc": {"Rminus1_stop": 0.01, "max_tries": 1000, "seed": 20261203}},
    "packages_path": packages,
}
# no_set_global keeps Cobaya from writing a config file into your home directory.
install({"likelihood": info["likelihood"]}, path=packages, no_progress_bars=True,
        no_set_global=True)
updated, sampler = run(info)
gd = sampler.products(to_getdist=True, skip_samples=0.3)["sample"]
st = gd.getMargeStats()
om_b, om_be = st.parWithName("omegam").mean, st.parWithName("omegam").err
hr_b, hr_be = st.parWithName("hrd").mean, st.parWithName("hrd").err
r_b = gd.corr(["omegam", "hrd"])[0, 1]
print(f"path B: Omega_m = {om_b:.4f} +/- {om_be:.4f}, h r_d = {hr_b:.2f} +/- {hr_be:.2f} Mpc, r = {r_b:.2f}")
raw = sampler.products(to_getdist=False)["sample"]
print(f"path B: converged = {sampler.converged}; {len(raw)} accepted points")

verdict = True
for name, om, ome, hr, hre in [("A", mean_a[0], std_a[0], mean_a[1], std_a[1]),
                               ("B", om_b, om_be, hr_b, hr_be)]:
    c1 = abs(om - PUB_OM) <= 0.002
    c2 = abs(hr - PUB_HRD) <= 0.18
    c3 = abs(ome / PUB_OM_E - 1) <= 0.10 and abs(hre / PUB_HRD_E - 1) <= 0.10
    print(f"path {name}: dOm = {om - PUB_OM:+.4f} ({'PASS' if c1 else 'FAIL'}), "
          f"d(h r_d) = {hr - PUB_HRD:+.2f} Mpc ({'PASS' if c2 else 'FAIL'}), "
          f"widths {'PASS' if c3 else 'FAIL'}")
    verdict &= c1 and c2 and c3
agree = abs(mean_a[0] - om_b) <= 0.002
print(f"paths A and B differ by {mean_a[0] - om_b:+.4f} in Omega_m ({'PASS' if agree else 'FAIL'})")
print("verdict:", "PASS" if verdict and agree else "FAIL")

# ---- figure ---------------------------------------------------------------
mpl.rcParams.update({
    "figure.figsize": (10, 5.6), "figure.dpi": 120, "savefig.dpi": 120,
    "figure.facecolor": "#fbf9f4", "axes.facecolor": "#fbf9f4", "savefig.facecolor": "#fbf9f4",
    "font.size": 13, "axes.titlesize": 15, "axes.labelsize": 13,
    "axes.edgecolor": "#1c2545", "axes.labelcolor": "#1c2545", "text.color": "#1c2545",
    "xtick.color": "#1c2545", "ytick.color": "#1c2545",
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": False,
    "lines.linewidth": 1.6,
})
NAVY, GOLD, GREY = "#1c2545", "#d49a00", "#8a8f9c"


def ellipses(ax, mean, cov2, **kw):
    """68% and 95% ellipses of a two-dimensional Gaussian with this mean and covariance."""
    val, vec = np.linalg.eigh(cov2)
    th = np.linspace(0, 2 * np.pi, 300)
    for k in (2.30, 6.18):
        e = vec @ (np.sqrt(k * val)[:, None] * np.vstack([np.cos(th), np.sin(th)]))
        ax.plot(mean[0] + e[0], mean[1] + e[1], **kw)


fig, ax = plt.subplots()
cv = np.array([[PUB_OM_E**2, PUB_R * PUB_OM_E * PUB_HRD_E],
               [PUB_R * PUB_OM_E * PUB_HRD_E, PUB_HRD_E**2]])
ellipses(ax, (PUB_OM, PUB_HRD), cv, color=GOLD, lw=5, alpha=0.65)
ax.plot(PUB_OM, PUB_HRD, "+", color=GOLD, ms=15, mew=4, alpha=0.65)
ellipses(ax, mean_a, np.cov(chain.T), color=NAVY, lw=1.6)
ax.plot(*mean_a, "o", color=NAVY, ms=5)
sam_b = np.column_stack([gd["omegam"], gd["hrd"]])
mean_bb = np.average(sam_b, axis=0, weights=gd.weights)
ellipses(ax, mean_bb, np.cov(sam_b.T, aweights=gd.weights), color=GREY, lw=1.8, ls="--")
ax.plot([], [], color=NAVY, label=f"own likelihood + emcee: Ωm = {mean_a[0]:.4f} ± {std_a[0]:.4f}")
ax.plot([], [], color=GREY, ls="--", label=f"Cobaya + CAMB: Ωm = {om_b:.4f} ± {om_be:.4f}")
ax.plot([], [], color=GOLD, label="DESI DR2, eq. 17: Ωm = 0.2975 ± 0.0086 (Gaussian)")
ax.set_xlim(0.267, 0.330)
ax.set_ylim(99.0, 104.4)
ax.set_xlabel("Ωm")
ax.set_ylabel("h r_d (Mpc)")
ax.set_title("Flat ΛCDM from DESI DR2 BAO alone: 68% and 95% ellipses")
ax.legend(frameon=False, fontsize=11, loc="upper right")
fig.tight_layout()
fig.savefig("work/first-light/astronomy-cosmology.png")
print("saved work/first-light/astronomy-cosmology.png")
```

## Installed versions

```text
camb==2.0.5
certifi==2026.11.20
charset-normalizer==3.5.3
cobaya==3.6.2
contourpy==1.4.0
cycler==0.12.1
dill==0.4.1
emcee==3.1.6
fonttools==4.69.1
getdist==1.7.7
idna==3.20
kiwisolver==1.5.1
matplotlib==3.11.2
mpmath==1.3.0
numpy==2.3.5
packaging==26.4
pandas==3.1.2
pillow==13.0.0
portalocker==4.4.2
py-bobyqa==1.5.0
pyparsing==3.3.3
python-dateutil==4.0.0
pyyaml==6.0.4
rapidfuzz==3.14.7
requests==2.34.2
scipy==1.18.1
setuptools==84.2.1
sympy==1.14.0
tqdm==4.70.1
typing-extensions==4.16.0
tzdata==2026.6
urllib3==2.8.0
```

## Output

Run-folder paths are shown relative to the bench.

```text
data vector: 13 numbers at 7 effective redshifts
path A: Omega_m = 0.2979 +/- 0.0087, h r_d = 101.51 +/- 0.74 Mpc, r = -0.93
path A: chi2 at best sample 10.27 for 13 points and 2 parameters; autocorrelation time 33 steps
[install] Installing external packages at 'data/cobaya_packages'

================================================================================
likelihood:bao.desi_dr2.desi_bao_all
================================================================================

[install] Checking if dependencies have already been installed...
[install] Check found no existing installation
[install] (If you expected this to be already installed, re-run `cobaya-install` with --debug to get more verbose output.)
[install] Installing...
[bao.desi_dr2.desi_bao_all] Downloading CobayaSampler/bao_data data...
[bao.desi_dr2.desi_bao_all] Downloaded filename bao_data-2.6.tar.gz
[bao.desi_dr2.desi_bao_all] bao_data v2.6 downloaded and decompressed correctly.
[install] Successfully installed! Let's check it...
[install] Installation check successful.

================================================================================
* Summary * 
================================================================================

[install] All requested components' dependencies correctly installed at data/cobaya_packages
[camb] `camb` module loaded successfully from env/uv-cache/environments-v2/cosmology-fa389e5335307fc3/lib/python3.12/site-packages/camb
[bao.desi_dr2.desi_bao_all] Initialized.
[mcmc] *WARNING* This run has been SEEDED with seed 20261203
[mcmc] Getting initial point... (this may take a few seconds)
[mcmc] Initial point: H0:67.56338, omch2:0.1158328
[model] Measuring speeds... (this may take a few seconds)
[model] Setting measured speeds (per sec): {bao.desi_dr2.desi_bao_all: 2390.0, camb.transfers: 329.0, camb: 11100.0}
[mcmc] Covariance matrix not present. We will start learning the covariance of the proposal earlier: R-1 = 30 (would be 2 if all params loaded).
[mcmc] Sampling!
[mcmc] Progress @ 2026-12-04 02:08:04 : 1 steps taken, and 0 accepted.
[mcmc] Learn + convergence test @ 80 samples accepted.
[mcmc]  - Acceptance rate: 0.096
[mcmc]  - Convergence of means: R-1 = 0.299782 after 64 accepted steps
[mcmc]  - Updated covariance matrix of proposal pdf.
[mcmc] Learn + convergence test @ 160 samples accepted.
[mcmc]  - Acceptance rate: 0.168
[mcmc]  - Convergence of means: R-1 = 0.363666 after 128 accepted steps
[mcmc]  - Updated covariance matrix of proposal pdf.
[mcmc] Learn + convergence test @ 240 samples accepted.
[mcmc]  - Acceptance rate: 0.217
[mcmc]  - Convergence of means: R-1 = 0.085304 after 192 accepted steps
[mcmc]  - Updated covariance matrix of proposal pdf.
[mcmc] Learn + convergence test @ 320 samples accepted.
[mcmc]  - Acceptance rate: 0.274
[mcmc]  - Convergence of means: R-1 = 0.081213 after 256 accepted steps
[mcmc]  - Updated covariance matrix of proposal pdf.
[mcmc] Learn + convergence test @ 400 samples accepted.
[mcmc]  - Acceptance rate: 0.294
[mcmc]  - Convergence of means: R-1 = 0.024222 after 320 accepted steps
[mcmc]  - Updated covariance matrix of proposal pdf.
[mcmc] Learn + convergence test @ 480 samples accepted.
[mcmc]  - Acceptance rate: 0.285
[mcmc]  - Convergence of means: R-1 = 0.030604 after 384 accepted steps
[mcmc]  - Updated covariance matrix of proposal pdf.
[mcmc] Learn + convergence test @ 560 samples accepted.
[mcmc]  - Acceptance rate: 0.282
[mcmc]  - Convergence of means: R-1 = 0.070092 after 448 accepted steps
[mcmc]  - Updated covariance matrix of proposal pdf.
[mcmc] Learn + convergence test @ 640 samples accepted.
[mcmc]  - Acceptance rate: 0.283
[mcmc]  - Convergence of means: R-1 = 0.026521 after 512 accepted steps
[mcmc]  - Updated covariance matrix of proposal pdf.
[mcmc] Learn + convergence test @ 720 samples accepted.
[mcmc]  - Acceptance rate: 0.275
[mcmc]  - Convergence of means: R-1 = 0.032140 after 576 accepted steps
[mcmc]  - Updated covariance matrix of proposal pdf.
[mcmc] Learn + convergence test @ 800 samples accepted.
[mcmc]  - Acceptance rate: 0.277
[mcmc]  - Convergence of means: R-1 = 0.006397 after 640 accepted steps
[mcmc]  - Updated covariance matrix of proposal pdf.
[mcmc] Learn + convergence test @ 880 samples accepted.
[mcmc]  - Acceptance rate: 0.275
[mcmc]  - Convergence of means: R-1 = 0.023249 after 704 accepted steps
[mcmc]  - Updated covariance matrix of proposal pdf.
[mcmc] Learn + convergence test @ 960 samples accepted.
[mcmc]  - Acceptance rate: 0.281
[mcmc]  - Convergence of means: R-1 = 0.032489 after 768 accepted steps
[mcmc]  - Updated covariance matrix of proposal pdf.
[mcmc] Learn + convergence test @ 1040 samples accepted.
[mcmc]  - Acceptance rate: 0.284
[mcmc]  - Convergence of means: R-1 = 0.017961 after 832 accepted steps
[mcmc]  - Updated covariance matrix of proposal pdf.
[mcmc] Learn + convergence test @ 1120 samples accepted.
[mcmc]  - Acceptance rate: 0.282
[mcmc]  - Convergence of means: R-1 = 0.009514 after 896 accepted steps
[mcmc]  - Updated covariance matrix of proposal pdf.
[mcmc] Learn + convergence test @ 1200 samples accepted.
[mcmc]  - Acceptance rate: 0.286
[mcmc]  - Convergence of means: R-1 = 0.004231 after 960 accepted steps
[mcmc]  - Convergence of bounds: R-1 = 0.116709 after 1200 accepted steps
[mcmc] The run has converged!
[mcmc] Sampling complete after 1200 accepted steps.
[root] *WARNING* outlier fraction 0.0988095238095238 
path B: Omega_m = 0.2978 +/- 0.0091, h r_d = 101.52 +/- 0.78 Mpc, r = -0.94
path B: converged = True; 1200 accepted points
path A: dOm = +0.0004 (PASS), d(h r_d) = -0.03 Mpc (PASS), widths PASS
path B: dOm = +0.0003 (PASS), d(h r_d) = -0.02 Mpc (PASS), widths PASS
paths A and B differ by +0.0001 in Omega_m (PASS)
verdict: PASS
saved work/first-light/astronomy-cosmology.png
```

## Time and size

Started 2026-12-04T10:06:25Z. Environment, including the Python download: 26 s. Script, including data downloads: 91 s. Empty folder to result: **117 s**. Downloads: Python and the packages uv listed as over 1 MiB came to 61 MiB (smaller packages not counted); data kept in `data/` afterwards: 60.8 MB. Apparent size of the whole run folder, which counts uv's cloned files more than once: 650 MB. The machine was heavily loaded by other work. Earlier cold runs of earlier revisions of the script (same numbers, different figure code) took 93 to 121 s.

## What did not work

- The first cold run called `cobaya.install` without `no_set_global=True`, and Cobaya wrote a config file pointing at that run folder into the user's application support directory. The file did not exist before; it was moved back into the run folder. The script now passes the flag.
- The first three versions of the figure drew ragged contours from the short Cobaya chain. The figure now draws 68 and 95 percent ellipses from each chain's mean and covariance. No number and no criterion changed.

## Bench checks behind the pack's menu

Run separately on the same day; availability checks, not results.

- Cobaya installed and evaluated together `planck_2018_lowl.TT` (χ² 23.5), `planck_2018_highl_plik.TTTEEE_lite_native` (584.1), `sn.pantheonplus` (1403.7) and `bao.desi_dr2.desi_bao_all` (29.8) at H0 = 67.36, Ω_b h² = 0.02237, Ω_c h² = 0.1200, τ = 0.0544, A_s = 2.1e-9, n_s = 0.9649, w = −1, wa = 0. Likelihood data on disk: 244 MB.
- CAMB 2.0.5 at the same point: r_d = 147.10 Mpc, σ8 = 0.8110, age 13.797 Gyr, H(z = 1) = 120.64 km/s/Mpc.
- `classy` 3.4.4.0 built from source in under a minute (a C compiler is needed). Lensed TT for 30 ≤ ℓ ≤ 2000 against CAMB: median absolute fractional difference 5.7e-4, largest 1.4e-3. r_d 147.11 against 147.10 Mpc.


## Bench probe, 2026-12-04

A single shared probe was run for stars, time-domain, galaxies and cosmology. All twenty direct packages below imported and completed a real call. This proves these calls, not the scientific acceptance of every menu workflow. CLASS built from source without administrator access using the installed compiler. Its installation is the pinned `classy==3.4.4.0` dependency in this script. Lightkurve warns that optional `tpfmodel` needs oktopus/autograd; no menu item here uses that submodule.

Tool versions checked in this session:

```text
uv 0.13.1 (62faed335 2026-10-13 aarch64-apple-darwin)
fd 10.4.2
```

Save the following scripts at the bench root as `rework_run.py` and `bench_probe.py`. The runner creates contained cache, Python, data, config and temporary directories, sets two numerical threads, and uses only the shared sibling `../shared-uv-cache` for uv packages. It also records recursive modification-time inventories for the named home caches before and after each call. `fd` is required for those inventories. Paths in commands and diagnostics below are normalized relative to the run root; no code or output value is changed.

Command from the bench root (the runner invokes `uv run --managed-python --script bench_probe.py`):

```sh
python3 rework_run.py bench-array-input bench_probe.py .
```

Runner, also used unchanged for the first-result reruns below:

```python
"""Run one script with contained caches and retain before/after home inventories."""
import json
import os
from pathlib import Path
import subprocess
import sys
import time

root = Path(__file__).resolve().parent
label, script, cwd = sys.argv[1:]
cwd = Path(cwd).resolve()
logdir = root / "rework-2026-12-04" / label
logdir.mkdir(parents=True, exist_ok=True)
env = os.environ.copy()
for key, relative in {
    "UV_PYTHON_INSTALL_DIR": "env/uv-python", "MPLCONFIGDIR": "env/mpl",
    "XDG_CACHE_HOME": "env/cache", "XDG_CONFIG_HOME": "env/config",
    "XDG_DATA_HOME": "env/share", "ASTROPY_CACHE_DIR": "env/cache/astropy",
    "ASTROPY_CONFIG_DIR": "env/config/astropy", "SNCOSMO_DATA_DIR": "data/sncosmo",
    "COBAYA_PACKAGES_PATH": "data/cobaya_packages", "COBAYA_USER_PATH": "env/config/cobaya",
    "LIGHTKURVE_CACHE_DIR": "env/cache/lightkurve", "TMPDIR": "tmp",
}.items():
    path = cwd / relative
    path.mkdir(parents=True, exist_ok=True)
    env[key] = str(path)
env["UV_CACHE_DIR"] = str(root.parent / "shared-uv-cache")
env["OMP_NUM_THREADS"] = "2"
env["OPENBLAS_NUM_THREADS"] = "2"
for key in ["VIRTUAL_ENV", "PYTHONPATH", "SSL_CERT_FILE"]:
    env.pop(key, None)

def snapshot():
    result = {}
    for relative in [".astropy", ".cache", ".lightkurve", ".lightkurve-cache",
                     "Library/Application Support/cobaya"]:
        base = Path.home() / relative
        entries = [base]
        if base.exists():
            output = subprocess.run(["fd", "-H", "-I", "-t", "f", "-t", "d", ".", str(base)],
                                    capture_output=True, text=True, check=True).stdout
            entries.extend(Path(p) for p in output.splitlines())
        for p in entries:
            key = "~/" + str(p.relative_to(Path.home()))
            result[key] = {"mtime_ns": p.stat().st_mtime_ns, "size": p.stat().st_size} if p.exists() else None
    return dict(sorted(result.items()))

before = snapshot()
(logdir / "home-before.json").write_text(json.dumps(before, indent=2)+"\n")
command = ["uv", "run", "--managed-python", "--script", script]
started = time.monotonic()
with (logdir / "output.log").open("w") as out, (logdir / "stderr.log").open("w") as err:
    try:
        status = subprocess.run(command, cwd=cwd, env=env, stdout=out, stderr=err, timeout=600).returncode
    except subprocess.TimeoutExpired:
        status = 124
elapsed = time.monotonic()-started
after = snapshot()
(logdir / "home-after.json").write_text(json.dumps(after, indent=2)+"\n")
changes = {p: {"before": before.get(p), "after": after.get(p)}
           for p in sorted(before.keys() | after.keys()) if before.get(p) != after.get(p)}
summary = {"date": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "command": command,
           "seconds": round(elapsed, 2), "exit_status": status, "home_changes": changes}
(logdir / "summary.json").write_text(json.dumps(summary, indent=2)+"\n")
print(json.dumps(summary, indent=2))
print((logdir / "output.log").read_text())
print((logdir / "stderr.log").read_text()[-6000:])
sys.exit(status)
```

Probe:

```python
# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = [
#   "numpy==2.3.5", "scipy==1.18.1", "pandas==2.3.3",
#   "matplotlib==3.11.2", "requests==2.34.2", "emcee==3.1.6",
#   "astropy==8.0.3", "astroquery==0.4.12", "gaiadr3-zeropoint==0.1.0",
#   "galpy==1.12.2", "lightkurve==2.6.0", "photutils==3.1.1",
#   "sncosmo==2.13.2", "extinction==0.4.10", "iminuit==2.33.0",
#   "remotezip==0.12.6", "camb==2.0.5", "cobaya==3.6.2",
#   "getdist==1.7.7", "classy==3.4.4.0"
# ]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
"""Small real calls for the four astronomy benches; run from the bench root."""
import sys
sys.stdout.reconfigure(line_buffering=True)
from importlib.metadata import version
from pathlib import Path
import numpy as np
import scipy.integrate
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import requests
import emcee
import astropy.units as u
from astropy.table import Table
from astroquery.vizier import Vizier
from zero_point import zpt
from galpy.orbit import Orbit
from galpy.potential import MWPotential2014
import lightkurve as lk
from photutils.aperture import CircularAperture, aperture_photometry
import sncosmo
import extinction
from iminuit import Minuit
from remotezip import RemoteZip
import camb
from cobaya.model import get_model
from getdist import MCSamples
from classy import Class

Path("work/probe").mkdir(parents=True, exist_ok=True)
print("Python", sys.version.split()[0])
for package in ["numpy", "scipy", "pandas", "matplotlib", "requests", "emcee",
                "astropy", "astroquery", "gaiadr3-zeropoint", "galpy", "lightkurve",
                "photutils", "sncosmo", "extinction", "iminuit", "remotezip",
                "camb", "cobaya", "getdist", "classy"]:
    print(f"{package}=={version(package)}")

print("numpy dot", np.dot([1, 2], [3, 4]))
print("scipy integral", scipy.integrate.quad(lambda x: x*x, 0, 1)[0])
print("pandas sum", pd.DataFrame({"x": [1, 2, 3]}).x.sum())
fig, ax = plt.subplots(); ax.plot([0, 1], [0, 1])
fig.savefig("work/probe/matplotlib.png"); plt.close(fig)
print("matplotlib saved work/probe/matplotlib.png")
response = requests.get("https://ztfcosmo.in2p3.fr/", timeout=60)
response.raise_for_status()
print("requests ZTF release", response.status_code, "bytes", len(response.content))
rng = np.random.default_rng(42)
sampler = emcee.EnsembleSampler(8, 1, lambda x: -0.5*np.dot(x, x))
sampler.run_mcmc(rng.normal(size=(8, 1)), 20)
print("emcee chain", sampler.get_chain().shape)
Table({"x": [1, 2]}).write("work/probe/table.ecsv", overwrite=True)
print("astropy table rows", len(Table.read("work/probe/table.ecsv")), "pc in m", u.pc.to(u.m))
v = Vizier(columns=["Name", "Plx"], row_limit=1, vizier_server="vizier.cfa.harvard.edu")
print("astroquery Vizier row limit", v.ROW_LIMIT)
zpt.load_tables()
print("gaiadr3-zeropoint mas", zpt.get_zpt(np.array([15.]), np.array([1.5]),
      np.array([np.nan]), np.array([24.]), np.array([31])))
orbit = Orbit([1., 0.1, 1.1, 0.1, 0., 0.])
orbit.integrate(np.linspace(0., 1., 11), MWPotential2014)
print("galpy final R", orbit.R(1.))
lc = lk.LightCurve(time=np.arange(5.), flux=[1., 2., 3., 2., 1.])
print("lightkurve normalized median", np.median(lc.normalize().flux.value))
phot = aperture_photometry(np.ones((20, 20)), CircularAperture([(10., 10.)], r=2.))
print("photutils aperture sum", phot["aperture_sum"][0])
phase = np.linspace(-20., 50., 71)
wave = np.linspace(3000., 10000., 71)
flux = np.exp(-0.5*(phase[:, None]/10.)**2)*np.ones((1, len(wave)))*1e-15
model = sncosmo.Model(source=sncosmo.TimeSeriesSource(phase, wave, flux))
times = np.linspace(-10., 20., 20)
values = model.bandflux("bessellb", times, zp=25., zpsys="ab")
data = Table({"time": times, "band": ["bessellb"]*len(times), "flux": values,
              "fluxerr": np.full(len(times), values.max()*0.03),
              "zp": np.full(len(times), 25.), "zpsys": ["ab"]*len(times)})
result, fitted = sncosmo.fit_lc(data, model, ["t0", "amplitude"],
                               bounds={"t0": (-5., 5.)}, guess_t0=False)
print("sncosmo synthetic fit", result.success, "t0", round(fitted.get("t0"), 6))
print("extinction ccm89", extinction.ccm89(np.array([4400., 5500.]), 1., 3.1).tolist())
minimum = Minuit(lambda x: (x-2.)**2, x=0.); minimum.migrad()
print("iminuit minimum", minimum.valid, round(minimum.values["x"], 6))
with RemoteZip("https://ztfcosmo.in2p3.fr/download/data", timeout=120) as archive:
    print("remotezip members", len(archive.namelist()))
pars = camb.set_params(H0=67.4, ombh2=0.0224, omch2=0.12)
background = camb.get_background(pars)
print("CAMB age Gyr", background.get_derived_params()["age"])
with get_model({"params": {"x": {"prior": {"min": -5., "max": 5.}}},
                "likelihood": {"normal": {"external": lambda x: -x*x/2.}}}) as cm:
    print("Cobaya loglike", cm.logposterior({"x": 1.}).loglikes.tolist())
samples = MCSamples(samples=rng.normal(size=(1000, 2)), names=["x", "y"], labels=["x", "y"])
print("getdist means", samples.getMeans().tolist())
cl = Class(); cl.set({"h": 0.674, "omega_b": 0.0224, "omega_cdm": 0.12})
cl.compute()
print("CLASS age Gyr", cl.age(), "r_drag Mpc", cl.rs_drag())
cl.struct_cleanup(); cl.empty()
print("BENCH PROBE PASS")
```

Successful stdout:

```text
../shared-uv-cache/environments-v2/bench-probe-c62a854047b56720/lib/python3.12/site-packages/lightkurve/prf/__init__.py:7: UserWarning: Warning: the tpfmodel submodule is not available without oktopus installed, which requires a current version of autograd. See #1452 for details.
  warnings.warn(

Python 3.12.15
numpy==2.3.5
scipy==1.18.1
pandas==2.3.3
matplotlib==3.11.2
requests==2.34.2
emcee==3.1.6
astropy==8.0.3
astroquery==0.4.12
gaiadr3-zeropoint==0.1.0
galpy==1.12.2
lightkurve==2.6.0
photutils==3.1.1
sncosmo==2.13.2
extinction==0.4.10
iminuit==2.33.0
remotezip==0.12.6
camb==2.0.5
cobaya==3.6.2
getdist==1.7.7
classy==3.4.4.0
numpy dot 11
scipy integral 0.3333333333333333
pandas sum 6
matplotlib saved work/probe/matplotlib.png
requests ZTF release 200 bytes 4784
emcee chain (20, 8, 1)
astropy table rows 2 pc in m 3.085677581491367e+16
astroquery Vizier row limit 1
gaiadr3-zeropoint mas [-0.038853]
galpy final R 1.1713978226867563
lightkurve normalized median 1.0
photutils aperture sum 12.566370614359172
sncosmo synthetic fit True t0 1.2e-05
extinction ccm89 [1.3245212536961641, 0.9988500031135108]
iminuit minimum True 2.0
remotezip members 10846
CAMB age Gyr 13.792468234715555
[normal] Initialized external likelihood.
Cobaya loglike [-0.5]
getdist means [-0.07214569450405844, -0.03755754665814355]
CLASS age Gyr 13.809640638266009 r_drag Mpc 147.08098005070573
BENCH PROBE PASS
```

Run summary:

```json
{
  "date": "2026-12-04T10:52:59Z",
  "command": [
    "uv",
    "run",
    "--managed-python",
    "--script",
    "bench_probe.py"
  ],
  "seconds": 8.67,
  "exit_status": 0,
  "home_changes": {}
}
```

The initial probe installed the environment but stopped at a scalar call to `get_zpt(15., 1.5, np.nan, 24., 31)`: NumPy 2 rejects the package's scalar `can_cast` check. The corrected probe uses arrays, as the original stars first-result script does. This is a probe-input fix, not a first-result method or criterion change. Initial stdout and stderr are retained here; its original source is also retained as `rework-2026-12-04/bench/script.py`.

```text
../shared-uv-cache/environments-v2/bench-probe-c62a854047b56720/lib/python3.12/site-packages/lightkurve/prf/__init__.py:7: UserWarning: Warning: the tpfmodel submodule is not available without oktopus installed, which requires a current version of autograd. See #1452 for details.
  warnings.warn(

Python 3.12.15
numpy==2.3.5
scipy==1.18.1
pandas==2.3.3
matplotlib==3.11.2
requests==2.34.2
emcee==3.1.6
astropy==8.0.3
astroquery==0.4.12
gaiadr3-zeropoint==0.1.0
galpy==1.12.2
lightkurve==2.6.0
photutils==3.1.1
sncosmo==2.13.2
extinction==0.4.10
iminuit==2.33.0
remotezip==0.12.6
camb==2.0.5
cobaya==3.6.2
getdist==1.7.7
classy==3.4.4.0
numpy dot 11
scipy integral 0.3333333333333333
pandas sum 6
matplotlib saved work/probe/matplotlib.png
requests ZTF release 200 bytes 4784
emcee chain (20, 8, 1)
astropy table rows 2 pc in m 3.085677581491367e+16
astroquery Vizier row limit 1
```

```text
Downloading cpython-3.12.15-macos-aarch64-none (download) (23.9MiB)
 Downloaded cpython-3.12.15-macos-aarch64-none (download)
   Building memoization==0.4.0
Downloading pyvo (1.1MiB)
Downloading astroquery (10.7MiB)
   Building fbpca==1.0
Downloading botocore (15.3MiB)
Downloading astropy-iers-data (1.9MiB)
Downloading camb (1.4MiB)
Downloading h5py (2.9MiB)
Downloading bokeh (6.4MiB)
Downloading astropy (6.4MiB)
Downloading photutils (2.7MiB)
Downloading pandas (10.2MiB)
Downloading galpy (9.6MiB)
Downloading numpy (4.9MiB)
Downloading rapidfuzz (1.2MiB)
      Built fbpca==1.0
      Built memoization==0.4.0
 Downloaded pyvo
 Downloaded rapidfuzz
 Downloaded camb
 Downloaded astropy-iers-data
 Downloaded photutils
 Downloaded h5py
 Downloaded numpy
   Building classy==3.4.4.0
 Downloaded astropy
 Downloaded bokeh
 Downloaded galpy
 Downloaded pandas
 Downloaded astroquery
 Downloaded botocore
      Built classy==3.4.4.0
Installed 88 packages in 901ms
Matplotlib is building the font cache; this may take a moment.
Traceback (most recent call last):
  File "./bench_probe.py", line 70, in <module>
    print("gaiadr3-zeropoint mas", zpt.get_zpt(15., 1.5, np.nan, 24., 31))
                                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "../shared-uv-cache/environments-v2/bench-probe-c62a854047b56720/lib/python3.12/site-packages/zero_point/zpt.py", line 161, in get_zpt
    elif not (np.can_cast(inp, float) or np.can_cast(inp, int)):
              ^^^^^^^^^^^^^^^^^^^^^^^
TypeError: can_cast() does not support Python ints, floats, and complex because the result used to depend on the value.
This change was part of adopting NEP 50, we may explicitly allow them again in the future.
```

## Timing interpretation, 2026-12-04

The page's `minutes: 2` is the original empty-folder environment-build-plus-run measurement of 117 seconds, rounded up to a whole minute. The rework runs reuse retained data and the shared package cache; they do not replace that cold measurement.

## First-result rerun and cache containment, 2026-12-04

The script, settings and criteria are unchanged from the recorded source. This rerun uses the retained input data and a shared uv package cache; its elapsed time is not a replacement for the original cold-run time. The original script and output above remain the historical record. The cache setup is the exact `rework_run.py` printed under Bench probe. Commands below are relative to the run root.

```sh
python3 rework_run.py cosmology work/first-light/rework-cosmology.py cold/cosmology-run5
```

The runner sets its working directory to `cold/cosmology-run5` and invokes:

```sh
uv run --managed-python --script work/first-light/rework-cosmology.py
```

Full rerun script:

```python
# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = [
#     "numpy==2.3.5",
#     "scipy==1.18.1",
#     "requests==2.34.2",
#     "emcee==3.1.6",
#     "matplotlib==3.11.2",
#     "cobaya==3.6.2",
#     "camb==2.0.5",
#     "getdist==1.7.7",
# ]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
"""First light, cosmology: flat LCDM from DESI DR2 BAO alone, by two code paths.

Run from the bench root:  uv run --script work/first-light/cosmology.py

Published value: DESI Collaboration 2025, Phys. Rev. D 112, 083515
(arXiv:2503.14738), equation 17:
    Omega_m = 0.2975 +/- 0.0086,  h r_d = 101.54 +/- 0.73 Mpc,  r = -0.92.

Pass criterion, fixed before the first run, for each path separately:
  1. posterior mean Omega_m within 0.002 of 0.2975 (about a quarter sigma);
  2. posterior mean h r_d within 0.18 Mpc of 101.54 (a quarter sigma);
  3. both standard deviations within 10 percent of the published ones.
And the two paths must agree with each other to 0.002 in Omega_m.

Path A: this file's own flat LCDM distances, the published data vector and
covariance, and emcee. Path B: Cobaya, CAMB and the likelihood shipped with
Cobaya (bao.desi_dr2).
"""
import os
from pathlib import Path

# CAMB is OpenMP code; two threads keep it well behaved on a busy laptop.
os.environ.setdefault("OMP_NUM_THREADS", "2")

import numpy as np
import requests
import emcee
import matplotlib

matplotlib.use("Agg")
import matplotlib as mpl
import matplotlib.pyplot as plt
from scipy.integrate import quad
from cobaya.run import run
from cobaya.install import install

PUB_OM, PUB_OM_E, PUB_HRD, PUB_HRD_E, PUB_R = 0.2975, 0.0086, 101.54, 0.73, -0.92
C_KMS = 299792.458
COMMIT = "bb0c1c9009dc76d1391300e169e8df38fd1096db"
BASE = f"https://raw.githubusercontent.com/CobayaSampler/bao_data/{COMMIT}/desi_bao_dr2/"
STEM = "desi_gaussian_bao_ALL_GCcomb_"

data = Path("data/cosmology")
data.mkdir(parents=True, exist_ok=True)
for kind in ("mean", "cov"):
    f = data / f"{STEM}{kind}.txt"
    if not f.exists():
        r = requests.get(BASE + f.name, timeout=120)
        r.raise_for_status()
        f.write_text(r.text)

rows = [ln.split() for ln in (data / f"{STEM}mean.txt").read_text().splitlines()
        if ln.strip() and not ln.startswith("#")]
z = np.array([float(r[0]) for r in rows])
obs = np.array([float(r[1]) for r in rows])
kind = [r[2] for r in rows]
cov = np.loadtxt(data / f"{STEM}cov.txt")
icov = np.linalg.inv(cov)
print(f"data vector: {len(obs)} numbers at {len(set(z))} effective redshifts")


# ---- path A ---------------------------------------------------------------
nodes, weights = np.polynomial.legendre.leggauss(48)


def model(om, hrd):
    def E(x):
        return np.sqrt(om * (1 + x) ** 3 + 1 - om)

    out = np.empty_like(obs)
    scale = C_KMS / (100.0 * hrd)               # (c / H0) / r_d
    for i, (zi, k) in enumerate(zip(z, kind)):
        x = 0.5 * zi * (nodes + 1)
        dm = scale * 0.5 * zi * np.sum(weights / E(x))
        dh = scale / E(zi)
        out[i] = {"DM_over_rs": dm, "DH_over_rs": dh,
                  "DV_over_rs": (zi * dm**2 * dh) ** (1 / 3)}[k]
    return out


# check the quadrature against scipy once
_x = quad(lambda x: 1 / np.sqrt(0.3 * (1 + x) ** 3 + 0.7), 0, 2.33)[0]
_g = 0.5 * 2.33 * np.sum(weights / np.sqrt(0.3 * (1 + 0.5 * 2.33 * (nodes + 1)) ** 3 + 0.7))
assert abs(_x - _g) < 1e-10


def lnpost(p):
    om, hrd = p
    if not (0.01 < om < 0.99 and 10 < hrd < 1000):
        return -np.inf
    r = obs - model(om, hrd)
    return -0.5 * r @ icov @ r


rng = np.random.default_rng(20261203)
start = np.array([0.30, 101.0]) + rng.normal(0, [0.005, 0.4], (24, 2))
np.random.seed(20261203)
s = emcee.EnsembleSampler(24, 2, lnpost)
s.run_mcmc(start, 6000, progress=False)
tau = s.get_autocorr_time(quiet=True)
chain = s.get_chain(discard=1000, flat=True)
mean_a, std_a = chain.mean(0), chain.std(0)
r_a = np.corrcoef(chain.T)[0, 1]
best = chain[np.argmax(s.get_log_prob(discard=1000, flat=True))]
chi2 = -2 * lnpost(best)
print(f"path A: Omega_m = {mean_a[0]:.4f} +/- {std_a[0]:.4f}, "
      f"h r_d = {mean_a[1]:.2f} +/- {std_a[1]:.2f} Mpc, r = {r_a:.2f}")
print(f"path A: chi2 at best sample {chi2:.2f} for {len(obs)} points and 2 parameters; "
      f"autocorrelation time {tau.max():.0f} steps")

# ---- path B ---------------------------------------------------------------
packages = os.environ.get("COBAYA_PACKAGES_PATH", "data/cobaya_packages")
info = {
    "likelihood": {"bao.desi_dr2.desi_bao_all": None},
    "theory": {"camb": {"extra_args": {"num_massive_neutrinos": 1, "nnu": 3.044}}},
    "params": {
        # With BAO alone only Omega_m and h r_d are constrained. ombh2 is held at
        # a BBN-like value; H0 and omch2 carry the two free directions.
        "ombh2": 0.02218,
        "mnu": 0.06,
        "H0": {"prior": {"min": 40, "max": 100}, "ref": {"dist": "norm", "loc": 68, "scale": 2}, "proposal": 2},
        "omch2": {"prior": {"min": 0.02, "max": 0.3}, "ref": {"dist": "norm", "loc": 0.12, "scale": 0.005}, "proposal": 0.005},
        "omegam": None,
        "rdrag": None,
        "hrd": {"derived": "lambda rdrag, H0: rdrag * H0 / 100"},
    },
    "sampler": {"mcmc": {"Rminus1_stop": 0.01, "max_tries": 1000, "seed": 20261203}},
    "packages_path": packages,
}
# no_set_global keeps Cobaya from writing a config file into your home directory.
install({"likelihood": info["likelihood"]}, path=packages, no_progress_bars=True,
        no_set_global=True)
updated, sampler = run(info)
gd = sampler.products(to_getdist=True, skip_samples=0.3)["sample"]
st = gd.getMargeStats()
om_b, om_be = st.parWithName("omegam").mean, st.parWithName("omegam").err
hr_b, hr_be = st.parWithName("hrd").mean, st.parWithName("hrd").err
r_b = gd.corr(["omegam", "hrd"])[0, 1]
print(f"path B: Omega_m = {om_b:.4f} +/- {om_be:.4f}, h r_d = {hr_b:.2f} +/- {hr_be:.2f} Mpc, r = {r_b:.2f}")
raw = sampler.products(to_getdist=False)["sample"]
print(f"path B: converged = {sampler.converged}; {len(raw)} accepted points")

verdict = True
for name, om, ome, hr, hre in [("A", mean_a[0], std_a[0], mean_a[1], std_a[1]),
                               ("B", om_b, om_be, hr_b, hr_be)]:
    c1 = abs(om - PUB_OM) <= 0.002
    c2 = abs(hr - PUB_HRD) <= 0.18
    c3 = abs(ome / PUB_OM_E - 1) <= 0.10 and abs(hre / PUB_HRD_E - 1) <= 0.10
    print(f"path {name}: dOm = {om - PUB_OM:+.4f} ({'PASS' if c1 else 'FAIL'}), "
          f"d(h r_d) = {hr - PUB_HRD:+.2f} Mpc ({'PASS' if c2 else 'FAIL'}), "
          f"widths {'PASS' if c3 else 'FAIL'}")
    verdict &= c1 and c2 and c3
agree = abs(mean_a[0] - om_b) <= 0.002
print(f"paths A and B differ by {mean_a[0] - om_b:+.4f} in Omega_m ({'PASS' if agree else 'FAIL'})")
print("verdict:", "PASS" if verdict and agree else "FAIL")

# ---- figure ---------------------------------------------------------------
mpl.rcParams.update({
    "figure.figsize": (10, 5.6), "figure.dpi": 120, "savefig.dpi": 120,
    "figure.facecolor": "#fbf9f4", "axes.facecolor": "#fbf9f4", "savefig.facecolor": "#fbf9f4",
    "font.size": 13, "axes.titlesize": 15, "axes.labelsize": 13,
    "axes.edgecolor": "#1c2545", "axes.labelcolor": "#1c2545", "text.color": "#1c2545",
    "xtick.color": "#1c2545", "ytick.color": "#1c2545",
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": False,
    "lines.linewidth": 1.6,
})
NAVY, GOLD, GREY = "#1c2545", "#d49a00", "#8a8f9c"


def ellipses(ax, mean, cov2, **kw):
    """68% and 95% ellipses of a two-dimensional Gaussian with this mean and covariance."""
    val, vec = np.linalg.eigh(cov2)
    th = np.linspace(0, 2 * np.pi, 300)
    for k in (2.30, 6.18):
        e = vec @ (np.sqrt(k * val)[:, None] * np.vstack([np.cos(th), np.sin(th)]))
        ax.plot(mean[0] + e[0], mean[1] + e[1], **kw)


fig, ax = plt.subplots()
cv = np.array([[PUB_OM_E**2, PUB_R * PUB_OM_E * PUB_HRD_E],
               [PUB_R * PUB_OM_E * PUB_HRD_E, PUB_HRD_E**2]])
ellipses(ax, (PUB_OM, PUB_HRD), cv, color=GOLD, lw=5, alpha=0.65)
ax.plot(PUB_OM, PUB_HRD, "+", color=GOLD, ms=15, mew=4, alpha=0.65)
ellipses(ax, mean_a, np.cov(chain.T), color=NAVY, lw=1.6)
ax.plot(*mean_a, "o", color=NAVY, ms=5)
sam_b = np.column_stack([gd["omegam"], gd["hrd"]])
mean_bb = np.average(sam_b, axis=0, weights=gd.weights)
ellipses(ax, mean_bb, np.cov(sam_b.T, aweights=gd.weights), color=GREY, lw=1.8, ls="--")
ax.plot([], [], color=NAVY, label=f"own likelihood + emcee: Ωm = {mean_a[0]:.4f} ± {std_a[0]:.4f}")
ax.plot([], [], color=GREY, ls="--", label=f"Cobaya + CAMB: Ωm = {om_b:.4f} ± {om_be:.4f}")
ax.plot([], [], color=GOLD, label="DESI DR2, eq. 17: Ωm = 0.2975 ± 0.0086 (Gaussian)")
ax.set_xlim(0.267, 0.330)
ax.set_ylim(99.0, 104.4)
ax.set_xlabel("Ωm")
ax.set_ylabel("h r_d (Mpc)")
ax.set_title("Flat ΛCDM from DESI DR2 BAO alone: 68% and 95% ellipses")
ax.legend(frameon=False, fontsize=11, loc="upper right")
fig.tight_layout()
fig.savefig("work/first-light/astronomy-cosmology.png")
print("saved work/first-light/astronomy-cosmology.png")
```

Stdout:

```text
data vector: 13 numbers at 7 effective redshifts
path A: Omega_m = 0.2979 +/- 0.0087, h r_d = 101.51 +/- 0.74 Mpc, r = -0.93
path A: chi2 at best sample 10.27 for 13 points and 2 parameters; autocorrelation time 33 steps
[install] Installing external packages at './cold/cosmology-run5/data/cobaya_packages'

================================================================================
likelihood:bao.desi_dr2.desi_bao_all
================================================================================

[install] Checking if dependencies have already been installed...
[install] External dependencies for this component already installed.
[install] Doing nothing.

================================================================================
* Summary * 
================================================================================

[install] All requested components' dependencies correctly installed at ./cold/cosmology-run5/data/cobaya_packages
[camb] `camb` module loaded successfully from ../shared-uv-cache/environments-v2/rework-cosmology-92d7b4c347c357e0/lib/python3.12/site-packages/camb
[bao.desi_dr2.desi_bao_all] Initialized.
[mcmc] *WARNING* This run has been SEEDED with seed 20261203
[mcmc] Getting initial point... (this may take a few seconds)
[mcmc] Initial point: H0:67.56338, omch2:0.1158328
[model] Measuring speeds... (this may take a few seconds)
[model] Setting measured speeds (per sec): {bao.desi_dr2.desi_bao_all: 1630.0, camb.transfers: 219.0, camb: 3590.0}
[mcmc] Covariance matrix not present. We will start learning the covariance of the proposal earlier: R-1 = 30 (would be 2 if all params loaded).
[mcmc] Sampling!
[mcmc] Progress @ 2026-12-04 02:57:39 : 1 steps taken, and 0 accepted.
[mcmc] Learn + convergence test @ 80 samples accepted.
[mcmc]  - Acceptance rate: 0.096
[mcmc]  - Convergence of means: R-1 = 0.299782 after 64 accepted steps
[mcmc]  - Updated covariance matrix of proposal pdf.
[mcmc] Learn + convergence test @ 160 samples accepted.
[mcmc]  - Acceptance rate: 0.168
[mcmc]  - Convergence of means: R-1 = 0.363666 after 128 accepted steps
[mcmc]  - Updated covariance matrix of proposal pdf.
[mcmc] Learn + convergence test @ 240 samples accepted.
[mcmc]  - Acceptance rate: 0.217
[mcmc]  - Convergence of means: R-1 = 0.085304 after 192 accepted steps
[mcmc]  - Updated covariance matrix of proposal pdf.
[mcmc] Learn + convergence test @ 320 samples accepted.
[mcmc]  - Acceptance rate: 0.274
[mcmc]  - Convergence of means: R-1 = 0.081213 after 256 accepted steps
[mcmc]  - Updated covariance matrix of proposal pdf.
[mcmc] Learn + convergence test @ 400 samples accepted.
[mcmc]  - Acceptance rate: 0.294
[mcmc]  - Convergence of means: R-1 = 0.024222 after 320 accepted steps
[mcmc]  - Updated covariance matrix of proposal pdf.
[mcmc] Learn + convergence test @ 480 samples accepted.
[mcmc]  - Acceptance rate: 0.285
[mcmc]  - Convergence of means: R-1 = 0.030604 after 384 accepted steps
[mcmc]  - Updated covariance matrix of proposal pdf.
[mcmc] Learn + convergence test @ 560 samples accepted.
[mcmc]  - Acceptance rate: 0.282
[mcmc]  - Convergence of means: R-1 = 0.070092 after 448 accepted steps
[mcmc]  - Updated covariance matrix of proposal pdf.
[mcmc] Learn + convergence test @ 640 samples accepted.
[mcmc]  - Acceptance rate: 0.283
[mcmc]  - Convergence of means: R-1 = 0.026521 after 512 accepted steps
[mcmc]  - Updated covariance matrix of proposal pdf.
[mcmc] Learn + convergence test @ 720 samples accepted.
[mcmc]  - Acceptance rate: 0.275
[mcmc]  - Convergence of means: R-1 = 0.032140 after 576 accepted steps
[mcmc]  - Updated covariance matrix of proposal pdf.
[mcmc] Learn + convergence test @ 800 samples accepted.
[mcmc]  - Acceptance rate: 0.277
[mcmc]  - Convergence of means: R-1 = 0.006397 after 640 accepted steps
[mcmc]  - Updated covariance matrix of proposal pdf.
[mcmc] Learn + convergence test @ 880 samples accepted.
[mcmc]  - Acceptance rate: 0.275
[mcmc]  - Convergence of means: R-1 = 0.023249 after 704 accepted steps
[mcmc]  - Updated covariance matrix of proposal pdf.
[mcmc] Learn + convergence test @ 960 samples accepted.
[mcmc]  - Acceptance rate: 0.281
[mcmc]  - Convergence of means: R-1 = 0.032489 after 768 accepted steps
[mcmc]  - Updated covariance matrix of proposal pdf.
[mcmc] Learn + convergence test @ 1040 samples accepted.
[mcmc]  - Acceptance rate: 0.284
[mcmc]  - Convergence of means: R-1 = 0.017961 after 832 accepted steps
[mcmc]  - Updated covariance matrix of proposal pdf.
[mcmc] Learn + convergence test @ 1120 samples accepted.
[mcmc]  - Acceptance rate: 0.282
[mcmc]  - Convergence of means: R-1 = 0.009514 after 896 accepted steps
[mcmc]  - Updated covariance matrix of proposal pdf.
[mcmc] Learn + convergence test @ 1200 samples accepted.
[mcmc]  - Acceptance rate: 0.286
[mcmc]  - Convergence of means: R-1 = 0.004231 after 960 accepted steps
[mcmc]  - Convergence of bounds: R-1 = 0.116709 after 1200 accepted steps
[mcmc] The run has converged!
[mcmc] Sampling complete after 1200 accepted steps.
[root] *WARNING* outlier fraction 0.0988095238095238 
path B: Omega_m = 0.2978 +/- 0.0091, h r_d = 101.52 +/- 0.78 Mpc, r = -0.94
path B: converged = True; 1200 accepted points
path A: dOm = +0.0004 (PASS), d(h r_d) = -0.03 Mpc (PASS), widths PASS
path B: dOm = +0.0003 (PASS), d(h r_d) = -0.02 Mpc (PASS), widths PASS
paths A and B differ by +0.0001 in Omega_m (PASS)
verdict: PASS
saved work/first-light/astronomy-cosmology.png
```

Stderr:

```text
Installed 32 packages in 547ms
```

Measured run summary (includes uv environment admission, not the home inventory time):

```json
{
  "date": "2026-12-04T10:58:10Z",
  "command": [
    "uv",
    "run",
    "--managed-python",
    "--script",
    "work/first-light/rework-cosmology.py"
  ],
  "seconds": 76.26,
  "exit_status": 0,
  "home_changes": {}
}
```

Home-path modification times, UTC rounded to seconds:

| Path | Before | After |
| --- | --- | --- |
| ~/.astropy | absent | absent |
| ~/.cache | 2026-12-04T09:14:22Z | 2026-12-04T09:14:22Z |
| ~/.lightkurve | absent | absent |
| ~/.lightkurve-cache | absent | absent |
| ~/Library/Application Support/cobaya | absent | absent |

The complete before/after modification-time inventories (155551 entries before, 155551 after) are retained in `rework-2026-12-04/cosmology/home-before.json` and `home-after.json`. The summary above lists every detected difference. This is a bounded check of the named paths, not an audit of every home-directory write.

## Old uv cache cleanup, 2026-12-04

All 14 old uv cache directories found within depth six of the run root were cleaned with explicit `--cache-dir`. They were already empty. The shared sibling cache was retained, and no scripts, data, logs or outputs were deleted.

```sh
python3 clean_old_caches.py
```

Script:

```python
"""Clean only old uv caches under this run root, retaining source/data/output."""
from pathlib import Path
import subprocess

root = Path(__file__).resolve().parent
listing = subprocess.run(["fd", "-H", "-t", "d", "-d", "6", "^uv-cache$", str(root)],
                         capture_output=True, text=True, check=True)
lines = []
for name in listing.stdout.splitlines():
    cache = Path(name)
    relative = cache.relative_to(root)
    command = ["uv", "cache", "clean", "--cache-dir", str(cache)]
    result = subprocess.run(command, capture_output=True, text=True, check=True)
    lines.append(f"uv cache clean --cache-dir {relative}\n" + result.stdout + result.stderr)
text = "\n".join(lines).replace(str(root), ".")
(root / "rework-2026-12-04/cache-clean.log").write_text(text)
print(text)
print(f"cleaned {len(lines)} old uv cache directories; shared sibling cache retained")
```

Output:

```text
uv cache clean --cache-dir cold/cosmology-run1/env/uv-cache
Clearing cache at: cold/cosmology-run1/env/uv-cache
No cache entries found

uv cache clean --cache-dir cold/cosmology-run2/env/uv-cache
Clearing cache at: cold/cosmology-run2/env/uv-cache
No cache entries found

uv cache clean --cache-dir cold/cosmology-run3/env/uv-cache
Clearing cache at: cold/cosmology-run3/env/uv-cache
No cache entries found

uv cache clean --cache-dir cold/cosmology-run4/env/uv-cache
Clearing cache at: cold/cosmology-run4/env/uv-cache
No cache entries found

uv cache clean --cache-dir cold/cosmology-run5/env/uv-cache
Clearing cache at: cold/cosmology-run5/env/uv-cache
No cache entries found

uv cache clean --cache-dir cold/galaxies-run1/env/uv-cache
Clearing cache at: cold/galaxies-run1/env/uv-cache
No cache entries found

uv cache clean --cache-dir cold/stars-run1/env/uv-cache
Clearing cache at: cold/stars-run1/env/uv-cache
No cache entries found

uv cache clean --cache-dir cold/stars-run2/env/uv-cache
Clearing cache at: cold/stars-run2/env/uv-cache
No cache entries found

uv cache clean --cache-dir cold/time-domain-run1/env/uv-cache
Clearing cache at: cold/time-domain-run1/env/uv-cache
No cache entries found

uv cache clean --cache-dir cold/time-domain-run2/env/uv-cache
Clearing cache at: cold/time-domain-run2/env/uv-cache
No cache entries found

uv cache clean --cache-dir cold/time-domain-run3/env/uv-cache
Clearing cache at: cold/time-domain-run3/env/uv-cache
No cache entries found

uv cache clean --cache-dir cold/time-domain-std-run1/env/uv-cache
Clearing cache at: cold/time-domain-std-run1/env/uv-cache
No cache entries found

uv cache clean --cache-dir cold/time-domain-std-run2/env/uv-cache
Clearing cache at: cold/time-domain-std-run2/env/uv-cache
No cache entries found

uv cache clean --cache-dir dev/uv-cache
Clearing cache at: dev/uv-cache
No cache entries found
cleaned 14 old uv cache directories; shared sibling cache retained
```
