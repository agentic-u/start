# Transients and time-domain astronomy: standardising the ZTF DR2 Type Ia supernovae, receipt

Run on 2026-12-04, macOS 26.2 arm64, uv 0.13.1, Python 3.12.15, from an empty bench folder with an empty uv cache and no installed Python. Verdict: **partial**. The recorded run of the final script meets all four of its criteria, but one of them was met only after a fix made when its number had been seen, and the first result tried for this subfield missed one of its criteria. Both records are below.

## Published results

- Rigault M. et al. 2025, A&A 694, A1, "ZTF SN Ia DR2: Overview", https://doi.org/10.1051/0004-6361/202450388 (preprint: https://arxiv.org/abs/2409.04346): 2667 SNe Ia pass the basic cuts, 2629 of them non-peculiar; Hubble residual scatter 0.33 mag (nMAD) and 0.46 mag (std) before standardisation, 0.165 and 0.209 after it, using α = −0.16, β = 3.05, γ = 0.145 mag with the local colour step. During review the publisher returned 403; the published PDF was opened at https://researchonline.ljmu.ac.uk/id/eprint/25817/1/ZTF%20SN%20Ia%20DR2%20Overview.pdf, page 1 for the citation and section 4.7 for the scatter.
- Ginolin M. et al. 2025, A&A 695, A140, https://arxiv.org/abs/2405.20965 (stretch and steps) and A&A 694, A4, https://arxiv.org/abs/2406.02072 (colour): volume-limited sample of 938, total chi-square fit, α = 0.161 ± 0.010, β = 3.05 ± 0.06, γ = 0.143 ± 0.025.
- Solar dipole: Planck Collaboration 2018 I, https://arxiv.org/abs/1807.06205.
- Data: the ZTF SN Ia DR2 release, https://ztfcosmo.in2p3.fr/, tables `snia_data.csv` and `localhost_data.csv`.

## What was run, and how it differs

The release tables are read out of the archive by byte range. Magnitudes come from the released `x0`, whose zero point is blinded, so the absolute magnitude is a free offset. Redshift errors and 300 km/s of peculiar velocity are added to the distance modulus error. The published fit errors come from sampling; those printed here come from the curvature of χ². Light-curve parameters of some nearby objects are withheld from the release.

## Pass criteria, written into the script before its first run

1. Non-peculiar SNe Ia passing the basic cuts: within 40 of 2629.
2. Unstandardised nMAD within 0.020 mag of 0.33.
3. With the published coefficients, nMAD within 0.010 mag of 0.165 and standard deviation within 0.020 mag of 0.209.
4. Own fit, volume limited: α within 0.020 of 0.161, β within 0.12 of 3.05, γ within 0.050 of 0.143.

## Result

| Quantity | Computed | Published |
| --- | --- | --- |
| Non-peculiar, passing basic cuts | 2628 (2614 with released parameters) | 2629 |
| Scatter before: nMAD, std (mag) | 0.330, 0.467 | 0.33, 0.46 |
| Scatter after: nMAD, std (mag) | 0.165, 0.210 | 0.165, 0.209 |
| α | 0.162 ± 0.007 | 0.161 ± 0.010 |
| β | 3.097 ± 0.037 | 3.05 ± 0.06 |
| γ (mag) | 0.144 ± 0.016 | 0.143 ± 0.025 |
| Fitted sample, Chauvenet rejections | 933, 7 | 938, 7 |

Not criteria, and not matching as closely: for 0.03 ≤ z ≤ 0.1 this run gives nMAD 0.162 against 0.150; after a 4.1 sigma cut, 2602 objects, nMAD 0.164 and std 0.197, against 2606, 0.159 and 0.187.

## Why this is marked partial

The first run of this script took "non-peculiar" to mean the class `snia-cosmo` alone and counted 2219, failing criterion 1. It then produced no scatter and no fit, because 14 rows have empty parameters, and stopped with an error. Reading the class columns showed that `snia` is also non-peculiar and that 38 rows are `snia-pec`, the number the paper's Table 1 removes. The script was changed to keep both classes and to drop the empty rows. The criteria were not changed. The count criterion therefore passed only after a change made once its value had been seen.

## How to rerun

From an empty bench, save the original script below as `work/first-light/timedomain.py` and the full `rework_run.py` under "Bench probe" at the bench root. Use that runner to set the contained caches before uv starts:

```sh
python3 rework_run.py first-result work/first-light/timedomain.py .
```

## Script

```python
# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = [
#     "numpy==2.3.5",
#     "scipy==1.18.1",
#     "pandas==2.3.3",
#     "astropy==8.0.3",
#     "iminuit==2.33.0",
#     "remotezip==0.12.6",
#     "matplotlib==3.11.2",
# ]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
"""First light, time domain: standardise the ZTF DR2 Type Ia supernovae.

Run from the bench root:  uv run --script work/first-light/timedomain.py

Published values
  Rigault et al. 2025, A&A 694, A1 (arXiv:2409.04346): 2629 non-peculiar
  SNe Ia pass the basic cuts; their Hubble residual scatter is 0.33 mag (nMAD)
  before standardisation and 0.165 mag nMAD, 0.209 mag std, after it, using
  alpha = -0.16, beta = 3.05, gamma = 0.145 mag (local colour step).
  Ginolin et al. (arXiv:2405.20965), volume-limited sample of 938 SNe Ia,
  total chi-square fit: alpha = 0.161 +- 0.010, beta = 3.05 +- 0.06,
  gamma = 0.143 +- 0.025.

Method, as those papers describe it
  mu_obs = mB - M0 - beta c + alpha x1 - gamma p, with p the probability that
  the local (2 kpc) g - z colour is below 1; mu_cosmo from flat LCDM with
  Omega_m = 0.315; offset free. Fit: total chi-square with the true x1 and c
  profiled out, the log determinant term, and sigma_int iterated ten times to a
  reduced chi-square of one; Chauvenet's criterion rejects outliers once.
  Redshifts are moved to the CMB frame with the Planck 2018 solar dipole
  (369.82 km/s towards l = 264.021, b = 48.253). Redshift errors and 300 km/s
  of peculiar velocity are added to the distance modulus error. Objects with
  no local colour get p = 0.5 in the scatter test and are left out of the fit.

Pass criteria, fixed before this script was first run
  1. non-peculiar SNe Ia passing the basic cuts: within 40 of 2629 (the release
     withholds some objects nearer than z = 0.015);
  2. unstandardised nMAD within 0.020 mag of 0.33;
  3. with the published coefficients, nMAD within 0.010 mag of 0.165 and
     std within 0.020 mag of 0.209;
  4. own fit, volume-limited (z < 0.06): alpha within 0.020 of 0.161, beta
     within 0.12 of 3.05, gamma within 0.050 of 0.143.

Only the two tables needed are read out of the 1.4 GB release archive.
"""
from pathlib import Path

import numpy as np
import pandas as pd
from astropy import units as u
from astropy.coordinates import SkyCoord
from astropy.cosmology import FlatLambdaCDM
from iminuit import Minuit
from remotezip import RemoteZip
from scipy.stats import norm
import matplotlib

matplotlib.use("Agg")
import matplotlib as mpl
import matplotlib.pyplot as plt

URL = "https://ztfcosmo.in2p3.fr/download/data"
ROOT = "ztfsniadr2_lite/tables/"
PUB = dict(alpha=0.161, beta=3.05, gamma=0.143)          # Ginolin et al.
OVERVIEW = dict(alpha=0.16, beta=3.05, gamma=0.145)      # DR2 overview, same sign
V_SUN, L_SUN, B_SUN = 369.82, 264.021, 48.253            # Planck 2018 I
C_KMS = 299792.458
VPEC = 300.0

data = Path("data/timedomain")
data.mkdir(parents=True, exist_ok=True)


def table(name):
    dest = data / name
    if not dest.exists():
        with RemoteZip(URL, timeout=300) as z:
            dest.write_bytes(z.read(ROOT + name))
    return pd.read_csv(dest)


sn = table("snia_data.csv")
host = table("localhost_data.csv")
d = sn.merge(host[["ztfname", "restframe_gz", "restframe_gz_err"]], on="ztfname", how="left")
print(f"SNe Ia in the release table: {len(sn)}")

# CMB-frame redshift and the model distance modulus
gal = SkyCoord(d.ra.to_numpy() * u.deg, d.dec.to_numpy() * u.deg).galactic
apex = SkyCoord(L_SUN * u.deg, B_SUN * u.deg, frame="galactic")
cos_theta = np.cos(gal.separation(apex).radian)
d["zcmb"] = (1 + d.redshift) / (1 - V_SUN / C_KMS * cos_theta) - 1
cosmo = FlatLambdaCDM(H0=67.4, Om0=0.315)
dm = cosmo.comoving_transverse_distance(d.zcmb.to_numpy()).to_value(u.Mpc)
d["mu"] = 5 * np.log10((1 + d.redshift) * dm) + 25

# SALT2 quantities and their covariance
k = 2.5 / np.log(10)
d["mb"] = -2.5 * np.log10(d.x0)
d["res_raw"] = d.mb - d.mu
zerr = np.sqrt(d.redshift_err.fillna(0) ** 2 + (VPEC / C_KMS) ** 2)
d["var_mb"] = (k * d.x0_err / d.x0) ** 2 + (5 / np.log(10) * zerr / d.zcmb) ** 2
d["cov_mb_x1"] = -k * d.cov_x0_x1 / d.x0
d["cov_mb_c"] = -k * d.cov_x0_c / d.x0
d["p"] = norm.cdf((1.0 - d.restframe_gz) / d.restframe_gz_err)

passing = d[(d.fitquality_flag == 1) & (d.lccoverage_flag == 1)]
print(f"passing the basic cuts: {len(passing)} (published 2667)")
# Both 'snia' and 'snia-cosmo' are non-peculiar; only 'snia-pec' is removed.
nonpec = passing[passing.sn_type.isin(["snia", "snia-cosmo"])]
basic = nonpec[nonpec.x0.notna()].copy()
print(f"non-peculiar, passing the basic cuts: {len(nonpec)} (published 2629)")
print(f"of those, light-curve parameters withheld from the release: {len(nonpec) - len(basic)}; "
      f"largest redshift among them {nonpec[nonpec.x0.isna()].redshift.max():.4f}")
print(f"used: {len(basic)} (without a local colour: {basic.p.isna().sum()})")
print("redshift sources:", basic.source.value_counts().to_dict())


def nmad(x):
    return 1.4826 * np.median(np.abs(x - np.median(x)))


def standardised(t, alpha, beta, gamma, p):
    r = t.res_raw + alpha * t.x1 - beta * t.c - gamma * p
    return r - np.median(r)


def report(label, r):
    print(f"{label}: N = {len(r)}  nMAD = {nmad(r):.3f}  std = {np.std(r, ddof=1):.3f} mag")


raw = basic.res_raw - np.median(basic.res_raw)
std_pub = standardised(basic, p=basic.p.fillna(0.5), **OVERVIEW)
print("\n-- part 1: the release with the published coefficients")
report("before standardisation   (published 0.33 nMAD, 0.46 std)", raw)
report("after standardisation    (published 0.165 nMAD, 0.209 std, N 2629)", std_pub)
win = (basic.redshift >= 0.03) & (basic.redshift <= 0.1)
report("after, 0.03 <= z <= 0.1  (published 0.150 nMAD)", std_pub[win])
keep = np.abs(std_pub - np.median(std_pub)) < 4.1 * np.std(std_pub, ddof=1)
report("after, 4.1 sigma cut     (published 0.159 nMAD, 0.187 std, N 2606)", std_pub[keep])

# ---- part 2: own fit ------------------------------------------------------
vl = basic[(basic.redshift < 0.06) & basic.p.notna()].copy()
print(f"\n-- part 2: own fit, volume limited, with local colour: {len(vl)}")


def pieces(t, m0, alpha, beta, gamma, sint):
    r = t.res_raw.to_numpy() - m0 + alpha * t.x1.to_numpy() - beta * t.c.to_numpy() - gamma * t.p.to_numpy()
    vx, vc = t.x1_err.to_numpy() ** 2, t.c_err.to_numpy() ** 2
    obs = (t.var_mb.to_numpy() + alpha ** 2 * vx + beta ** 2 * vc
           + 2 * alpha * t.cov_mb_x1.to_numpy() - 2 * beta * t.cov_mb_c.to_numpy()
           - 2 * alpha * beta * t.cov_x1_c.to_numpy())
    s2 = obs + sint ** 2
    total = s2 + alpha ** 2 * vx + beta ** 2 * vc      # after profiling the true x1 and c
    return r, s2, total


def fit(t):
    sint = 0.15
    start = dict(m0=np.median(t.res_raw), alpha=0.1, beta=2.5, gamma=0.1)
    for _ in range(10):
        def chi2(m0, alpha, beta, gamma):
            r, s2, total = pieces(t, m0, alpha, beta, gamma, sint)
            if np.any(s2 <= 0):
                return 1e12
            return np.sum(r ** 2 / total) + np.sum(np.log(s2))

        m = Minuit(chi2, **start)
        m.errordef = Minuit.LEAST_SQUARES
        m.migrad()
        m.hesse()
        if not m.valid:
            raise SystemExit("the minimiser did not converge")
        start = {n: m.values[n] for n in start}

        def excess(s):
            r, _, total = pieces(t, sint=s, **start)
            return np.sum(r ** 2 / total) / (len(t) - 4) - 1

        lo, hi = 0.0, 1.0
        for _ in range(60):
            mid = 0.5 * (lo + hi)
            lo, hi = (mid, hi) if excess(mid) > 0 else (lo, mid)
        sint = mid
    return start, {n: m.errors[n] for n in start}, sint


best, err, sint = fit(vl)
r, _, total = pieces(vl, sint=sint, **best)
prob = 2 * norm.sf(np.abs(r) / np.sqrt(total))
out = len(vl) * prob < 0.5
print(f"Chauvenet rejects {out.sum()} (published 7)")
vl = vl[~out]
best, err, sint = fit(vl)
print(f"fitted sample: {len(vl)} (published 938)")
for n in ("alpha", "beta", "gamma"):
    print(f"{n:5s} = {best[n]:.3f} +- {err[n]:.3f}   published {PUB[n]:.3f}   difference {best[n] - PUB[n]:+.3f}")
print(f"sigma_int = {sint:.3f} mag (not released)")
own = standardised(vl, best["alpha"], best["beta"], best["gamma"], vl.p)
report("volume-limited residuals with own coefficients", own)

checks = [
    abs(len(nonpec) - 2629) <= 40,
    abs(nmad(raw) - 0.33) <= 0.020,
    abs(nmad(std_pub) - 0.165) <= 0.010 and abs(np.std(std_pub, ddof=1) - 0.209) <= 0.020,
    abs(best["alpha"] - 0.161) <= 0.020 and abs(best["beta"] - 3.05) <= 0.12
    and abs(best["gamma"] - 0.143) <= 0.050,
]
for i, ok in enumerate(checks, 1):
    print(f"criterion {i}:", "PASS" if ok else "FAIL")
print("verdict:", "PASS" if all(checks) else "FAIL")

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
fig, (a, b) = plt.subplots(1, 2, gridspec_kw={"width_ratios": [1.15, 1]})

y = vl.res_raw - best["m0"] - best["beta"] * vl.c - best["gamma"] * vl.p
a.plot(vl.x1, y, "o", ms=2.5, color=GREY, alpha=0.5, mew=0, label=f"{len(vl)} SNe Ia, colour and step removed")
x = np.linspace(-3, 2.5, 100)
a.plot(x, -PUB["alpha"] * x, color=GOLD, lw=4, alpha=0.8, label="published α = 0.161")
a.plot(x, -best["alpha"] * x, color=NAVY, lw=1.4, label=f"this run α = {best['alpha']:.3f}")
edges = np.quantile(vl.x1, np.linspace(0, 1, 13))
mid = [np.median(vl.x1[(vl.x1 >= lo) & (vl.x1 <= hi)]) for lo, hi in zip(edges[:-1], edges[1:])]
med = [np.median(y[(vl.x1 >= lo) & (vl.x1 <= hi)]) for lo, hi in zip(edges[:-1], edges[1:])]
a.plot(mid, med, "o", color=NAVY, ms=6, label="binned medians")
a.set_xlim(-3.1, 2.6)
a.set_ylim(1.35, -1.15)
a.set_xlabel("SALT2 stretch x1")
a.set_ylabel("Hubble residual (mag)")
a.legend(frameon=False, fontsize=9.5, loc="upper left")

bins = np.linspace(-1.0, 1.0, 61)
width = bins[1] - bins[0]
b.hist(std_pub, bins=bins, color=GREY, alpha=0.55, label=f"{len(basic):,} SNe Ia, published coefficients")
g = np.linspace(-1.0, 1.0, 400)
b.plot(g, len(basic) * width * norm.pdf(g, 0, 0.165), color=GOLD, lw=4, alpha=0.8, label="Gaussian, published nMAD 0.165")
b.plot(g, len(basic) * width * norm.pdf(g, 0, nmad(std_pub)), color=NAVY, lw=1.4,
       label=f"Gaussian, this run nMAD {nmad(std_pub):.3f}")
b.set_ylim(0, 1.5 * len(basic) * width * norm.pdf(0, 0, 0.165))
b.set_xlabel("standardised residual (mag)")
b.set_ylabel("supernovae per bin")
b.legend(frameon=False, fontsize=9.5, loc="upper left")
fig.suptitle("Standardising the ZTF DR2 Type Ia supernovae", fontsize=15)
fig.tight_layout()
Path("work/first-light").mkdir(parents=True, exist_ok=True)
fig.savefig("work/first-light/astronomy-time-domain.png")
print("saved work/first-light/astronomy-time-domain.png")
```

## Installed versions

```text
astropy==8.0.3
astropy-iers-data==0.2026.11.30.0.36.9
certifi==2026.11.20
charset-normalizer==3.5.3
contourpy==1.4.0
cycler==0.12.1
fonttools==4.69.1
idna==3.20
iminuit==2.33.0
kiwisolver==1.5.1
matplotlib==3.11.2
numpy==2.3.5
packaging==26.4
pandas==2.3.3
pillow==13.0.0
pyerfa==2.0.1.5
pyparsing==3.3.3
python-dateutil==4.0.0
pytz==2026.6
pyyaml==6.0.4
remotezip==0.12.6
requests==2.34.2
scipy==1.18.1
tzdata==2026.6
urllib3==2.8.0
```

## Output

```text
SNe Ia in the release table: 3628
passing the basic cuts: 2666 (published 2667)
non-peculiar, passing the basic cuts: 2628 (published 2629)
of those, light-curve parameters withheld from the release: 14; largest redshift among them 0.0148
used: 2614 (without a local colour: 54)
redshift sources: {'z_gal': 1513, 'z_snid': 850, 'z_nonSEDm': 135, 'z_SEDm': 99, 'z_unknown': 10, 'z_override': 7}

-- part 1: the release with the published coefficients
before standardisation   (published 0.33 nMAD, 0.46 std): N = 2614  nMAD = 0.330  std = 0.467 mag
after standardisation    (published 0.165 nMAD, 0.209 std, N 2629): N = 2614  nMAD = 0.165  std = 0.210 mag
after, 0.03 <= z <= 0.1  (published 0.150 nMAD): N = 2149  nMAD = 0.162  std = 0.196 mag
after, 4.1 sigma cut     (published 0.159 nMAD, 0.187 std, N 2606): N = 2602  nMAD = 0.164  std = 0.197 mag

-- part 2: own fit, volume limited, with local colour: 940
Chauvenet rejects 7 (published 7)
fitted sample: 933 (published 938)
alpha = 0.162 +- 0.007   published 0.161   difference +0.001
beta  = 3.097 +- 0.037   published 3.050   difference +0.047
gamma = 0.144 +- 0.016   published 0.143   difference +0.001
sigma_int = 0.105 mag (not released)
volume-limited residuals with own coefficients: N = 933  nMAD = 0.177  std = 0.213 mag
criterion 1: PASS
criterion 2: PASS
criterion 3: PASS
criterion 4: PASS
verdict: PASS
saved work/first-light/astronomy-time-domain.png
```

## Time and size

Started 2026-12-04T09:56:34Z. Environment, including the Python download: 12 s. Script, including data downloads: 67 s. Empty folder to result: **79 s**. Downloads: Python and the packages uv listed as over 1 MiB came to 60 MiB (smaller packages not counted); data kept in `data/` afterwards: 1.7 MB. Apparent size of the whole run folder, which counts uv's cloned files more than once: 569 MB. The machine was heavily loaded by other work during the run.

## The earlier first result that missed: refitting 100 light curves

Before the standardisation, the first light tried here was a refit of 100 SNe Ia from the released forced photometry with `sncosmo` 2.13.2 and SALT2-T21, compared with `snia_data.csv`. Sample, fixed before the first run: class `snia-cosmo`, both quality flags, z < 0.06 (915 objects), 100 drawn with numpy `default_rng(20261203)`.

Criteria, fixed before the first run: median |Δx1| ≤ 0.10; median |Δc| ≤ 0.010; median |Δt0| ≤ 0.10 d; at least 90 of the 100 within one published sigma in both x1 and c.

| Criterion | Result | Verdict |
| --- | --- | --- |
| median abs. difference in x1 | 0.049 | pass |
| median abs. difference in c | 0.0067 | pass |
| median abs. difference in t0 | 0.041 d | pass |
| within one published sigma | 79 of 100 | **fail** (90 required) |

Two earlier attempts at this script stopped on errors of its own (a missing cache directory, then a wrong import that made every fit fail) before giving a result.

What was found afterwards:

- Five of the 100 have no light curve in the archive. Their table rows have empty parameters: they are among the withheld nearby objects. The sample was not redrawn.
- Four fits were pinned at their parameter bounds. Their starting guess for t0, the brightest point with signal-to-noise above 5, was a spurious spike months to a year from the supernova (or, in one case, 8 days off). Starting instead from `mjd_max_init` in each file header cured the pinning and raised the count to 81 of 100 (medians 0.050, 0.0069, 0.037 d). Still a fail.
- `mjd_max_init` can itself be about 25 days from the published t0, outside the script's ±15 day first-pass bound. ZTF19abxvtmy and ZTF19acylgic then converge about 5 days from the published t0.
- The fit errors here are smaller than the published ones (median ratio 0.72 in x1, 0.92 in c), which by itself lowers the count within one published sigma. The cause was not established.
- The same pipeline with SALT3 against the release's SALT3 table gave 88 of 100 in the first run and 87 with the new starting guess.

Script of the recorded failing run, as run. Its docstring's citation, A&A 694, A1 (2025), was verified during review against page 1 of the published PDF linked above. The later standardisation task replaced this failed light-curve refit and introduced its own criteria; the earlier miss remains part of the partial verdict.

```python
# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = [
#     "numpy==2.3.5",
#     "scipy==1.18.1",
#     "pandas==2.3.3",
#     "astropy==8.0.3",
#     "sncosmo==2.13.2",
#     "extinction==0.4.10",
#     "iminuit==2.33.0",
#     "remotezip==0.12.6",
#     "matplotlib==3.11.2",
#     "certifi",
# ]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
"""First light, time domain: refit 100 ZTF DR2 Type Ia supernovae with SALT2.

Run from the bench root:  uv run --script work/first-light/timedomain.py

Published values: the ZTF SN Ia DR2 release (Rigault et al. 2025, A&A 694, A1;
arXiv:2409.04346), table snia_data.csv. The release says the fits used
sncosmo with the SALT2 model retrained by Taylor et al. 2021 (SALT2-T21),
rest-frame phases -10 to +40 d, after a first pass over -15 to +50 d for t0.

Sample, fixed before the first run: from the table, cosmological-class SNe Ia
(sn_type 'snia-cosmo') with both quality flags set and z < 0.06 (the volume
limited cut); 100 of them drawn with numpy default_rng(20261203).

Pass criterion, fixed before the first run:
  1. median |x1 - x1_published| <= 0.10;
  2. median |c  - c_published|  <= 0.010;
  3. median |t0 - t0_published| <= 0.10 d;
  4. at least 90 of the 100 agree with both x1 and c within one published sigma.

Only the byte ranges needed are read from the 1.4 GB release archive.
"""
import os
from pathlib import Path

import certifi

# A freshly downloaded Python may not find the system certificates when sncosmo
# fetches its model files; point it at certifi's bundle unless one is already set.
os.environ.setdefault("SSL_CERT_FILE", certifi.where())
# Keep sncosmo's model and bandpass downloads inside the bench. sncosmo requires
# the directory to exist.
os.environ.setdefault("SNCOSMO_DATA_DIR", str(Path("data/sncosmo").resolve()))
Path(os.environ["SNCOSMO_DATA_DIR"]).mkdir(parents=True, exist_ok=True)

import numpy as np
import pandas as pd
import sncosmo
from astropy.table import Table
from remotezip import RemoteZip
import matplotlib

matplotlib.use("Agg")
import matplotlib as mpl
import matplotlib.pyplot as plt

URL = "https://ztfcosmo.in2p3.fr/download/data"
ROOT = "ztfsniadr2_lite/"
N = 100
BAD = 1 | 2 | 4 | 8 | 16          # the release's own list of bad photometry bits

data = Path("data/timedomain")
(data / "lightcurves").mkdir(parents=True, exist_ok=True)


class Release:
    """Read single members of the remote zip, once, and keep them on disk."""

    def __init__(self):
        self._zip = None

    def get(self, member, dest):
        if not dest.exists():
            if self._zip is None:
                self._zip = RemoteZip(URL, timeout=300)
            if ROOT + member not in self._zip.namelist():
                raise FileNotFoundError(f"the release archive has no member {member}")
            dest.write_bytes(self._zip.read(ROOT + member))
        return dest


rel = Release()
tab = pd.read_csv(rel.get("tables/snia_data.csv", data / "snia_data.csv"))
alt = pd.read_csv(rel.get("tables/extra/snia_data_phase-10to40_gri_salt3.csv",
                          data / "snia_data_salt3.csv"))
print(f"SNe Ia in the release table: {len(tab)}")
sel = tab[(tab.sn_type == "snia-cosmo") & (tab.lccoverage_flag == 1)
          & (tab.fitquality_flag == 1) & (tab.redshift < 0.06)].sort_values("ztfname")
print(f"volume-limited, quality-flagged, cosmological class: {len(sel)}")
rng = np.random.default_rng(20261203)
sample = sel.iloc[np.sort(rng.choice(len(sel), N, replace=False))]


def light_curve(name):
    f = rel.get(f"lightcurves/{name}_lc.csv", data / "lightcurves" / f"{name}_lc.csv")
    lc = pd.read_csv(f, sep=r"\s+", comment="#")
    lc = lc[(lc["flag"].astype(int) & BAD) == 0]
    return lc[lc.flux_err > 0]


def fit(row, source):
    lc = light_curve(row.ztfname)
    phot = Table(dict(
        time=lc.mjd.to_numpy(float), band=lc["filter"].to_numpy(str),
        flux=lc.flux.to_numpy(float), fluxerr=lc.flux_err.to_numpy(float),
        zp=lc.ZP.to_numpy(float), zpsys=np.full(len(lc), "ab")))
    model = sncosmo.Model(source=source, effects=[sncosmo.CCM89Dust()],
                          effect_names=["mw"], effect_frames=["obs"])
    model.set(z=row.redshift, t0=row.t0, mwebv=row.mwebv, mwr_v=3.1)
    bounds = {"x1": (-5, 5), "c": (-1.0, 2.0)}
    # First pass over a wide window gives t0. The starting guess for t0 is the
    # epoch of the best detected point, not the published value.
    snr = lc.flux / lc.flux_err
    good = lc[snr > 5]
    guess = float(good.mjd.iloc[np.argmax(good.flux.to_numpy())])
    t = np.asarray(phot["time"])
    near = phot[(t > guess - 40) & (t < guess + 80)]
    model.set(t0=guess)
    bounds["t0"] = (guess - 15, guess + 15)
    _, first = sncosmo.fit_lc(near, model, ["t0", "x0", "x1", "c"], bounds=bounds,
                              phase_range=(-15, 50), guess_t0=False)
    bounds["t0"] = (first.get("t0") - 5, first.get("t0") + 5)
    res, best = sncosmo.fit_lc(near, first, ["t0", "x0", "x1", "c"], bounds=bounds,
                               phase_range=(-10, 40), guess_t0=False, modelcov=True)
    return res, best, near


def run(source, published):
    out = []
    ref = published.set_index("ztfname")
    for row in sample.itertuples():
        try:
            res, best, _ = fit(row, source)
        except Exception as err:      # a failure stays in the record
            out.append(dict(ztfname=row.ztfname, failed=f"{type(err).__name__}: {err}"))
            continue
        p = ref.loc[row.ztfname]
        out.append(dict(ztfname=row.ztfname, z=row.redshift,
                        t0=best.get("t0"), x1=best.get("x1"), c=best.get("c"),
                        x1_err=res.errors["x1"], c_err=res.errors["c"],
                        pt0=p.t0, px1=p.x1, pc=p.c, px1_err=p.x1_err, pc_err=p.c_err,
                        failed=""))
    return pd.DataFrame(out)


def summary(r, label):
    ok = r[r.failed == ""]
    dx, dc, dt = ok.x1 - ok.px1, ok.c - ok.pc, ok.t0 - ok.pt0
    within = ((dx.abs() <= ok.px1_err) & (dc.abs() <= ok.pc_err)).sum()
    print(f"[{label}] fitted {len(ok)} of {len(r)}")
    for bad in r[r.failed != ""].itertuples():
        print(f"[{label}] not fitted: {bad.ztfname}: {bad.failed}")
    if len(ok) < len(r) / 2:
        raise SystemExit("more than half the fits failed; that is a broken run, not a result")
    print(f"[{label}] median |dx1| = {dx.abs().median():.3f}  median |dc| = {dc.abs().median():.4f}  "
          f"median |dt0| = {dt.abs().median():.3f} d")
    print(f"[{label}] median signed dx1 = {dx.median():+.3f}  dc = {dc.median():+.4f}  dt0 = {dt.median():+.3f} d")
    print(f"[{label}] within one published sigma in both x1 and c: {within} of {len(r)}")
    worst = ok.assign(pull=np.maximum(dx.abs() / ok.px1_err, dc.abs() / ok.pc_err))
    print(f"[{label}] five largest departures:")
    print(worst.nlargest(5, "pull")[["ztfname", "x1", "px1", "c", "pc", "pull"]]
          .to_string(index=False, float_format=lambda v: f"{v:.3f}"))
    return dx.abs().median(), dc.abs().median(), dt.abs().median(), within


t21 = sncosmo.get_source("salt2", version="T21")
r = run(t21, tab)
r.to_csv(data / "refit_salt2_t21.csv", index=False)
m1, m2, m3, within = summary(r, "SALT2-T21")
c = [m1 <= 0.10, m2 <= 0.010, m3 <= 0.10, within >= 90]
for i, ok in enumerate(c, 1):
    print(f"criterion {i}:", "PASS" if ok else "FAIL")
print("verdict:", "PASS" if all(c) else "FAIL")

# Second model, same pipeline, against the release's own SALT3 table.
r3 = run(sncosmo.get_source("salt3"), alt)
r3.to_csv(data / "refit_salt3.csv", index=False)
print(f"sncosmo SALT3 version used: {sncosmo.get_source('salt3').version}")
summary(r3, "SALT3")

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
fig = plt.figure()
gs = fig.add_gridspec(2, 2, width_ratios=[1.35, 1])
a = fig.add_subplot(gs[:, 0])
ok = r[r.failed == ""]
fitted = sample[sample.ztfname.isin(ok.ztfname)]
best_name = fitted.loc[fitted.x0.idxmax(), "ztfname"]
row = next(x for x in sample.itertuples() if x.ztfname == best_name)
res, model, phot = fit(row, t21)
pub = model.__copy__()
pub.set(t0=row.t0, x0=row.x0, x1=row.x1, c=row.c)
ph = np.linspace(-10, 40, 300) * (1 + row.redshift)
for band, off, colr, mk in [("ztfg", 0.0, NAVY, "o"), ("ztfr", 0.0, GREY, "s")]:
    s = phot[phot["band"] == band]
    x = np.asarray(s["time"]) - row.t0
    k = (x >= ph[0]) & (x <= ph[-1])
    scale = 10 ** (-0.4 * (np.asarray(s["zp"]) - 30))
    a.errorbar(x[k], (np.asarray(s["flux"]) * scale)[k] / 1e3, (np.asarray(s["fluxerr"]) * scale)[k] / 1e3,
               fmt=mk, ms=4, color=colr, lw=0.8, label=f"{band[-1]} forced photometry")
    a.plot(ph, pub.bandflux(band, row.t0 + ph, zp=30, zpsys="ab") / 1e3, color=GOLD, lw=4, alpha=0.65)
    a.plot(ph, model.bandflux(band, row.t0 + ph, zp=30, zpsys="ab") / 1e3, color=colr, lw=1.4)
a.plot([], [], color=GOLD, lw=4, alpha=0.65, label="model at the published parameters")
a.plot([], [], color=NAVY, lw=1.4, label="this run's fit")
a.set_xlabel("days from published t0")
a.set_ylabel("flux (thousand counts, zp = 30)")
a.set_title(f"{best_name}, z = {row.redshift:.4f}", fontsize=12)
a.legend(frameon=False, fontsize=9.5, loc="upper right")
for k, (col, label) in enumerate([("x1", "x1"), ("c", "c")]):
    b = fig.add_subplot(gs[k, 1])
    lo, hi = ok["p" + col].min(), ok["p" + col].max()
    b.plot([lo, hi], [lo, hi], color=GOLD, lw=1.6)
    b.plot(ok["p" + col], ok[col], "o", ms=4, color=NAVY)
    b.set_xlabel(f"published {label}")
    b.set_ylabel(f"refit {label}")
    d = (ok[col] - ok["p" + col]).abs().median()
    b.text(0.03, 0.88, f"median |Δ{label}| = {d:.3f}", transform=b.transAxes, fontsize=10.5)
fig.suptitle(f"SALT2-T21 refit of {len(ok)} ZTF DR2 Type Ia supernovae against the release table", fontsize=14)
fig.tight_layout()
fig.savefig("work/first-light/astronomy-time-domain.png")
print("saved work/first-light/astronomy-time-domain.png")
```

Its output:

```text
SNe Ia in the release table: 3628
volume-limited, quality-flagged, cosmological class: 915
Downloading https://sncosmo.github.io/data/models/salt2/salt2-T21.tar.gz [Done]
Downloading https://sncosmo.github.io/data/bandpasses/ztf/P48_I.dat [Done]
Downloading https://sncosmo.github.io/data/bandpasses/ztf/P48_R.dat [Done]
Downloading https://sncosmo.github.io/data/bandpasses/ztf/P48_g.dat [Done]
[SALT2-T21] fitted 95 of 100
[SALT2-T21] not fitted: ZTF18aaqkcso: FileNotFoundError: the release archive has no member lightcurves/ZTF18aaqkcso_lc.csv
[SALT2-T21] not fitted: ZTF20aaeswym: FileNotFoundError: the release archive has no member lightcurves/ZTF20aaeswym_lc.csv
[SALT2-T21] not fitted: ZTF20abchbds: FileNotFoundError: the release archive has no member lightcurves/ZTF20abchbds_lc.csv
[SALT2-T21] not fitted: ZTF20abyptpc: FileNotFoundError: the release archive has no member lightcurves/ZTF20abyptpc_lc.csv
[SALT2-T21] not fitted: ZTF20aclwclm: FileNotFoundError: the release archive has no member lightcurves/ZTF20aclwclm_lc.csv
[SALT2-T21] median |dx1| = 0.049  median |dc| = 0.0067  median |dt0| = 0.041 d
[SALT2-T21] median signed dx1 = +0.004  dc = +0.0025  dt0 = +0.015 d
[SALT2-T21] within one published sigma in both x1 and c: 79 of 100
[SALT2-T21] five largest departures:
     ztfname     x1    px1      c     pc   pull
ZTF20abxgwjr  5.000  0.331 -1.000 -0.039 97.876
ZTF19abitbcj -5.000  0.965  2.000 -0.083 85.740
ZTF19acshfvz -5.000  1.057  2.000  0.557 35.619
ZTF19aadsyop  5.000  0.203  0.410  0.295 19.352
ZTF18aagstdc  0.029 -0.048 -0.037 -0.098  2.221
criterion 1: PASS
criterion 2: PASS
criterion 3: PASS
criterion 4: FAIL
verdict: FAIL
Downloading https://sncosmo.github.io/data/models/salt3/salt3-f22.tar.gz [Done]
sncosmo SALT3 version used: 2.0
[SALT3] fitted 95 of 100
[SALT3] not fitted: ZTF18aaqkcso: FileNotFoundError: the release archive has no member lightcurves/ZTF18aaqkcso_lc.csv
[SALT3] not fitted: ZTF20aaeswym: FileNotFoundError: the release archive has no member lightcurves/ZTF20aaeswym_lc.csv
[SALT3] not fitted: ZTF20abchbds: FileNotFoundError: the release archive has no member lightcurves/ZTF20abchbds_lc.csv
[SALT3] not fitted: ZTF20abyptpc: FileNotFoundError: the release archive has no member lightcurves/ZTF20abyptpc_lc.csv
[SALT3] not fitted: ZTF20aclwclm: FileNotFoundError: the release archive has no member lightcurves/ZTF20aclwclm_lc.csv
[SALT3] median |dx1| = 0.031  median |dc| = 0.0033  median |dt0| = 0.027 d
[SALT3] median signed dx1 = -0.005  dc = +0.0018  dt0 = +0.011 d
[SALT3] within one published sigma in both x1 and c: 88 of 100
[SALT3] five largest departures:
     ztfname     x1   px1      c     pc    pull
ZTF19abitbcj -5.000 1.084  2.000 -0.070 125.516
ZTF20abxgwjr  5.000 0.486 -1.000 -0.023  78.750
ZTF19acshfvz -5.000 1.124  2.000  0.572  42.664
ZTF19aadsyop  5.000 0.372  0.480  0.321  18.854
ZTF19abqqvhd  0.601 0.381 -0.044 -0.064   1.554
saved work/first-light/astronomy-time-domain.png
```

The change that gave 81 of 100: take the first guess as `float(re.search(r"^# mjd_max_init:\s+([0-9.]+)", header, re.M).group(1))` from the light-curve file, in place of the brightest-point line.

## Bench checks behind the pack's menu

Run on 2026-12-03 and 2026-12-04; availability checks, not results.

- Fink ZTF API: 43 alerts returned for ZTF21aaxtctv.
- ALeRCE: 50 detections and 34 non-detections for the same object; top light-curve classifier output "Transient", probability 0.996.
- Fink Rubin API: the tag `extragalactic_new_candidate` returned rows with 144 columns.
- ZTF forced photometry at IPAC answered 401 without credentials and the Transient Name Server 403 to an anonymous request.


## Recovered first standardisation attempt, 2026-12-04

Recovered during rework from `cold/time-domain-std-run1/`, not reconstructed from the writer's account. The run started at 2026-12-04T09:54:25Z and ended at 09:56:00Z. It built the environment in 10 s, ran for 85 s, and exited with status 1 after reporting `the minimiser did not converge`. The original 2,219 count is present in stdout. This does not change the partial verdict.

Commands, from that attempt's bench root:

```sh
uv sync --script work/first-light/timedomain.py
uv run --script work/first-light/timedomain.py
```

Original script preserved in that run folder:

```python
# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = [
#     "numpy==2.3.5",
#     "scipy==1.18.1",
#     "pandas==2.3.3",
#     "astropy==8.0.3",
#     "iminuit==2.33.0",
#     "remotezip==0.12.6",
#     "matplotlib==3.11.2",
# ]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
"""First light, time domain: standardise the ZTF DR2 Type Ia supernovae.

Run from the bench root:  uv run --script work/first-light/timedomain.py

Published values
  Rigault et al., ZTF SN Ia DR2 overview (arXiv:2409.04346): 2629 non-peculiar
  SNe Ia pass the basic cuts; their Hubble residual scatter is 0.33 mag (nMAD)
  before standardisation and 0.165 mag nMAD, 0.209 mag std, after it, using
  alpha = -0.16, beta = 3.05, gamma = 0.145 mag (local colour step).
  Ginolin et al. (arXiv:2405.20965), volume-limited sample of 938 SNe Ia,
  total chi-square fit: alpha = 0.161 +- 0.010, beta = 3.05 +- 0.06,
  gamma = 0.143 +- 0.025.

Method, as those papers describe it
  mu_obs = mB - M0 - beta c + alpha x1 - gamma p, with p the probability that
  the local (2 kpc) g - z colour is below 1; mu_cosmo from flat LCDM with
  Omega_m = 0.315; offset free. Fit: total chi-square with the true x1 and c
  profiled out, the log determinant term, and sigma_int iterated ten times to a
  reduced chi-square of one; Chauvenet's criterion rejects outliers once.
  Redshifts are moved to the CMB frame with the Planck 2018 solar dipole
  (369.82 km/s towards l = 264.021, b = 48.253). Redshift errors and 300 km/s
  of peculiar velocity are added to the distance modulus error. Objects with
  no local colour get p = 0.5 in the scatter test and are left out of the fit.

Pass criteria, fixed before this script was first run
  1. non-peculiar SNe Ia passing the basic cuts: within 40 of 2629 (the release
     withholds some objects nearer than z = 0.015);
  2. unstandardised nMAD within 0.020 mag of 0.33;
  3. with the published coefficients, nMAD within 0.010 mag of 0.165 and
     std within 0.020 mag of 0.209;
  4. own fit, volume-limited (z < 0.06): alpha within 0.020 of 0.161, beta
     within 0.12 of 3.05, gamma within 0.050 of 0.143.

Only the two tables needed are read out of the 1.4 GB release archive.
"""
from pathlib import Path

import numpy as np
import pandas as pd
from astropy import units as u
from astropy.coordinates import SkyCoord
from astropy.cosmology import FlatLambdaCDM
from iminuit import Minuit
from remotezip import RemoteZip
from scipy.stats import norm
import matplotlib

matplotlib.use("Agg")
import matplotlib as mpl
import matplotlib.pyplot as plt

URL = "https://ztfcosmo.in2p3.fr/download/data"
ROOT = "ztfsniadr2_lite/tables/"
PUB = dict(alpha=0.161, beta=3.05, gamma=0.143)          # Ginolin et al.
OVERVIEW = dict(alpha=0.16, beta=3.05, gamma=0.145)      # DR2 overview, same sign
V_SUN, L_SUN, B_SUN = 369.82, 264.021, 48.253            # Planck 2018 I
C_KMS = 299792.458
VPEC = 300.0

data = Path("data/timedomain")
data.mkdir(parents=True, exist_ok=True)


def table(name):
    dest = data / name
    if not dest.exists():
        with RemoteZip(URL, timeout=300) as z:
            dest.write_bytes(z.read(ROOT + name))
    return pd.read_csv(dest)


sn = table("snia_data.csv")
host = table("localhost_data.csv")
d = sn.merge(host[["ztfname", "restframe_gz", "restframe_gz_err"]], on="ztfname", how="left")
print(f"SNe Ia in the release table: {len(sn)}")

# CMB-frame redshift and the model distance modulus
gal = SkyCoord(d.ra.to_numpy() * u.deg, d.dec.to_numpy() * u.deg).galactic
apex = SkyCoord(L_SUN * u.deg, B_SUN * u.deg, frame="galactic")
cos_theta = np.cos(gal.separation(apex).radian)
d["zcmb"] = (1 + d.redshift) / (1 - V_SUN / C_KMS * cos_theta) - 1
cosmo = FlatLambdaCDM(H0=67.4, Om0=0.315)
dm = cosmo.comoving_transverse_distance(d.zcmb.to_numpy()).to_value(u.Mpc)
d["mu"] = 5 * np.log10((1 + d.redshift) * dm) + 25

# SALT2 quantities and their covariance
k = 2.5 / np.log(10)
d["mb"] = -2.5 * np.log10(d.x0)
d["res_raw"] = d.mb - d.mu
zerr = np.sqrt(d.redshift_err.fillna(0) ** 2 + (VPEC / C_KMS) ** 2)
d["var_mb"] = (k * d.x0_err / d.x0) ** 2 + (5 / np.log(10) * zerr / d.zcmb) ** 2
d["cov_mb_x1"] = -k * d.cov_x0_x1 / d.x0
d["cov_mb_c"] = -k * d.cov_x0_c / d.x0
d["p"] = norm.cdf((1.0 - d.restframe_gz) / d.restframe_gz_err)

basic = d[(d.sn_type == "snia-cosmo") & (d.fitquality_flag == 1) & (d.lccoverage_flag == 1)].copy()
print(f"non-peculiar, passing the basic cuts: {len(basic)} "
      f"(without a local colour: {basic.p.isna().sum()})")
print("redshift sources:", basic.source.value_counts().to_dict())


def nmad(x):
    return 1.4826 * np.median(np.abs(x - np.median(x)))


def standardised(t, alpha, beta, gamma, p):
    r = t.res_raw + alpha * t.x1 - beta * t.c - gamma * p
    return r - np.median(r)


def report(label, r):
    print(f"{label}: N = {len(r)}  nMAD = {nmad(r):.3f}  std = {np.std(r, ddof=1):.3f} mag")


raw = basic.res_raw - np.median(basic.res_raw)
std_pub = standardised(basic, p=basic.p.fillna(0.5), **OVERVIEW)
print("\n-- part 1: the release with the published coefficients")
report("before standardisation   (published 0.33 nMAD, 0.46 std)", raw)
report("after standardisation    (published 0.165 nMAD, 0.209 std, N 2629)", std_pub)
win = (basic.redshift >= 0.03) & (basic.redshift <= 0.1)
report("after, 0.03 <= z <= 0.1  (published 0.150 nMAD)", std_pub[win])
keep = np.abs(std_pub - np.median(std_pub)) < 4.1 * np.std(std_pub, ddof=1)
report("after, 4.1 sigma cut     (published 0.159 nMAD, 0.187 std, N 2606)", std_pub[keep])

# ---- part 2: own fit ------------------------------------------------------
vl = basic[(basic.redshift < 0.06) & basic.p.notna()].copy()
print(f"\n-- part 2: own fit, volume limited, with local colour: {len(vl)}")


def pieces(t, m0, alpha, beta, gamma, sint):
    r = t.res_raw.to_numpy() - m0 + alpha * t.x1.to_numpy() - beta * t.c.to_numpy() - gamma * t.p.to_numpy()
    vx, vc = t.x1_err.to_numpy() ** 2, t.c_err.to_numpy() ** 2
    obs = (t.var_mb.to_numpy() + alpha ** 2 * vx + beta ** 2 * vc
           + 2 * alpha * t.cov_mb_x1.to_numpy() - 2 * beta * t.cov_mb_c.to_numpy()
           - 2 * alpha * beta * t.cov_x1_c.to_numpy())
    s2 = obs + sint ** 2
    total = s2 + alpha ** 2 * vx + beta ** 2 * vc      # after profiling the true x1 and c
    return r, s2, total


def fit(t):
    sint = 0.15
    start = dict(m0=np.median(t.res_raw), alpha=0.1, beta=2.5, gamma=0.1)
    for _ in range(10):
        def chi2(m0, alpha, beta, gamma):
            r, s2, total = pieces(t, m0, alpha, beta, gamma, sint)
            if np.any(s2 <= 0):
                return 1e12
            return np.sum(r ** 2 / total) + np.sum(np.log(s2))

        m = Minuit(chi2, **start)
        m.errordef = Minuit.LEAST_SQUARES
        m.migrad()
        m.hesse()
        if not m.valid:
            raise SystemExit("the minimiser did not converge")
        start = {n: m.values[n] for n in start}

        def excess(s):
            r, _, total = pieces(t, sint=s, **start)
            return np.sum(r ** 2 / total) / (len(t) - 4) - 1

        lo, hi = 0.0, 1.0
        for _ in range(60):
            mid = 0.5 * (lo + hi)
            lo, hi = (mid, hi) if excess(mid) > 0 else (lo, mid)
        sint = mid
    return start, {n: m.errors[n] for n in start}, sint


best, err, sint = fit(vl)
r, _, total = pieces(vl, sint=sint, **best)
prob = 2 * norm.sf(np.abs(r) / np.sqrt(total))
out = len(vl) * prob < 0.5
print(f"Chauvenet rejects {out.sum()} (published 7)")
vl = vl[~out]
best, err, sint = fit(vl)
print(f"fitted sample: {len(vl)} (published 938)")
for n in ("alpha", "beta", "gamma"):
    print(f"{n:5s} = {best[n]:.3f} +- {err[n]:.3f}   published {PUB[n]:.3f}   difference {best[n] - PUB[n]:+.3f}")
print(f"sigma_int = {sint:.3f} mag (not released)")
own = standardised(vl, best["alpha"], best["beta"], best["gamma"], vl.p)
report("volume-limited residuals with own coefficients", own)

checks = [
    abs(len(basic) - 2629) <= 40,
    abs(nmad(raw) - 0.33) <= 0.020,
    abs(nmad(std_pub) - 0.165) <= 0.010 and abs(np.std(std_pub, ddof=1) - 0.209) <= 0.020,
    abs(best["alpha"] - 0.161) <= 0.020 and abs(best["beta"] - 3.05) <= 0.12
    and abs(best["gamma"] - 0.143) <= 0.050,
]
for i, ok in enumerate(checks, 1):
    print(f"criterion {i}:", "PASS" if ok else "FAIL")
print("verdict:", "PASS" if all(checks) else "FAIL")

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
fig, (a, b) = plt.subplots(1, 2, gridspec_kw={"width_ratios": [1.15, 1]})

y = vl.res_raw - best["m0"] - best["beta"] * vl.c - best["gamma"] * vl.p
a.plot(vl.x1, y, "o", ms=2.5, color=GREY, alpha=0.5, mew=0, label=f"{len(vl)} SNe Ia, colour and step removed")
x = np.linspace(-3, 2.5, 100)
a.plot(x, -PUB["alpha"] * x, color=GOLD, lw=4, alpha=0.8, label="published α = 0.161")
a.plot(x, -best["alpha"] * x, color=NAVY, lw=1.4, label=f"this run α = {best['alpha']:.3f}")
edges = np.quantile(vl.x1, np.linspace(0, 1, 13))
mid = [np.median(vl.x1[(vl.x1 >= lo) & (vl.x1 <= hi)]) for lo, hi in zip(edges[:-1], edges[1:])]
med = [np.median(y[(vl.x1 >= lo) & (vl.x1 <= hi)]) for lo, hi in zip(edges[:-1], edges[1:])]
a.plot(mid, med, "o", color=NAVY, ms=6, label="binned medians")
a.set_xlim(-3.1, 2.6)
a.set_ylim(1.35, -1.15)
a.set_xlabel("SALT2 stretch x1")
a.set_ylabel("Hubble residual (mag)")
a.legend(frameon=False, fontsize=9.5, loc="upper left")

bins = np.linspace(-1.0, 1.0, 61)
width = bins[1] - bins[0]
b.hist(std_pub, bins=bins, color=GREY, alpha=0.55, label=f"{len(basic):,} SNe Ia, published coefficients")
g = np.linspace(-1.0, 1.0, 400)
b.plot(g, len(basic) * width * norm.pdf(g, 0, 0.165), color=GOLD, lw=4, alpha=0.8, label="Gaussian, published nMAD 0.165")
b.plot(g, len(basic) * width * norm.pdf(g, 0, nmad(std_pub)), color=NAVY, lw=1.4,
       label=f"Gaussian, this run nMAD {nmad(std_pub):.3f}")
b.set_ylim(0, 1.5 * len(basic) * width * norm.pdf(0, 0, 0.165))
b.set_xlabel("standardised residual (mag)")
b.set_ylabel("supernovae per bin")
b.legend(frameon=False, fontsize=9.5, loc="upper left")
fig.suptitle("Standardising the ZTF DR2 Type Ia supernovae", fontsize=15)
fig.tight_layout()
Path("work/first-light").mkdir(parents=True, exist_ok=True)
fig.savefig("work/first-light/astronomy-time-domain.png")
print("saved work/first-light/astronomy-time-domain.png")
```

Original stdout:

```text
SNe Ia in the release table: 3628
non-peculiar, passing the basic cuts: 2219 (without a local colour: 50)
redshift sources: {'z_gal': 1290, 'z_snid': 712, 'z_nonSEDm': 114, 'z_SEDm': 93, 'z_override': 8, 'z_unknown': 2}

-- part 1: the release with the published coefficients
before standardisation   (published 0.33 nMAD, 0.46 std): N = 2219  nMAD = nan  std = nan mag
after standardisation    (published 0.165 nMAD, 0.209 std, N 2629): N = 2219  nMAD = nan  std = nan mag
after, 0.03 <= z <= 0.1  (published 0.150 nMAD): N = 1849  nMAD = nan  std = nan mag
after, 4.1 sigma cut     (published 0.159 nMAD, 0.187 std, N 2606): N = 0  nMAD = nan  std = nan mag

-- part 2: own fit, volume limited, with local colour: 898
```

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

The page's `minutes: 2` is the original empty-folder environment-build-plus-run measurement of 79 seconds, rounded up to a whole minute. The rework runs reuse retained data and the shared package cache; they do not replace that cold measurement.

## First-result rerun and cache containment, 2026-12-04

The overall verdict remains **partial**. The final script's printed PASS below applies only to its four numerical checks; it does not erase the earlier missed criteria or the task switch.

The script, settings and criteria are unchanged from the recorded source. This rerun uses the retained input data and a shared uv package cache; its elapsed time is not a replacement for the original cold-run time. The original script and output above remain the historical record. The cache setup is the exact `rework_run.py` printed under Bench probe. Commands below are relative to the run root.

```sh
python3 rework_run.py time-domain work/first-light/rework-timedomain.py cold/time-domain-std-run2
```

The runner sets its working directory to `cold/time-domain-std-run2` and invokes:

```sh
uv run --managed-python --script work/first-light/rework-timedomain.py
```

Full rerun script:

```python
# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = [
#     "numpy==2.3.5",
#     "scipy==1.18.1",
#     "pandas==2.3.3",
#     "astropy==8.0.3",
#     "iminuit==2.33.0",
#     "remotezip==0.12.6",
#     "matplotlib==3.11.2",
# ]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
"""First light, time domain: standardise the ZTF DR2 Type Ia supernovae.

Run from the bench root:  uv run --script work/first-light/timedomain.py

Published values
  Rigault et al., ZTF SN Ia DR2 overview (arXiv:2409.04346): 2629 non-peculiar
  SNe Ia pass the basic cuts; their Hubble residual scatter is 0.33 mag (nMAD)
  before standardisation and 0.165 mag nMAD, 0.209 mag std, after it, using
  alpha = -0.16, beta = 3.05, gamma = 0.145 mag (local colour step).
  Ginolin et al. (arXiv:2405.20965), volume-limited sample of 938 SNe Ia,
  total chi-square fit: alpha = 0.161 +- 0.010, beta = 3.05 +- 0.06,
  gamma = 0.143 +- 0.025.

Method, as those papers describe it
  mu_obs = mB - M0 - beta c + alpha x1 - gamma p, with p the probability that
  the local (2 kpc) g - z colour is below 1; mu_cosmo from flat LCDM with
  Omega_m = 0.315; offset free. Fit: total chi-square with the true x1 and c
  profiled out, the log determinant term, and sigma_int iterated ten times to a
  reduced chi-square of one; Chauvenet's criterion rejects outliers once.
  Redshifts are moved to the CMB frame with the Planck 2018 solar dipole
  (369.82 km/s towards l = 264.021, b = 48.253). Redshift errors and 300 km/s
  of peculiar velocity are added to the distance modulus error. Objects with
  no local colour get p = 0.5 in the scatter test and are left out of the fit.

Pass criteria, fixed before this script was first run
  1. non-peculiar SNe Ia passing the basic cuts: within 40 of 2629 (the release
     withholds some objects nearer than z = 0.015);
  2. unstandardised nMAD within 0.020 mag of 0.33;
  3. with the published coefficients, nMAD within 0.010 mag of 0.165 and
     std within 0.020 mag of 0.209;
  4. own fit, volume-limited (z < 0.06): alpha within 0.020 of 0.161, beta
     within 0.12 of 3.05, gamma within 0.050 of 0.143.

Only the two tables needed are read out of the 1.4 GB release archive.
"""
from pathlib import Path

import numpy as np
import pandas as pd
from astropy import units as u
from astropy.coordinates import SkyCoord
from astropy.cosmology import FlatLambdaCDM
from iminuit import Minuit
from remotezip import RemoteZip
from scipy.stats import norm
import matplotlib

matplotlib.use("Agg")
import matplotlib as mpl
import matplotlib.pyplot as plt

URL = "https://ztfcosmo.in2p3.fr/download/data"
ROOT = "ztfsniadr2_lite/tables/"
PUB = dict(alpha=0.161, beta=3.05, gamma=0.143)          # Ginolin et al.
OVERVIEW = dict(alpha=0.16, beta=3.05, gamma=0.145)      # DR2 overview, same sign
V_SUN, L_SUN, B_SUN = 369.82, 264.021, 48.253            # Planck 2018 I
C_KMS = 299792.458
VPEC = 300.0

data = Path("data/timedomain")
data.mkdir(parents=True, exist_ok=True)


def table(name):
    dest = data / name
    if not dest.exists():
        with RemoteZip(URL, timeout=300) as z:
            dest.write_bytes(z.read(ROOT + name))
    return pd.read_csv(dest)


sn = table("snia_data.csv")
host = table("localhost_data.csv")
d = sn.merge(host[["ztfname", "restframe_gz", "restframe_gz_err"]], on="ztfname", how="left")
print(f"SNe Ia in the release table: {len(sn)}")

# CMB-frame redshift and the model distance modulus
gal = SkyCoord(d.ra.to_numpy() * u.deg, d.dec.to_numpy() * u.deg).galactic
apex = SkyCoord(L_SUN * u.deg, B_SUN * u.deg, frame="galactic")
cos_theta = np.cos(gal.separation(apex).radian)
d["zcmb"] = (1 + d.redshift) / (1 - V_SUN / C_KMS * cos_theta) - 1
cosmo = FlatLambdaCDM(H0=67.4, Om0=0.315)
dm = cosmo.comoving_transverse_distance(d.zcmb.to_numpy()).to_value(u.Mpc)
d["mu"] = 5 * np.log10((1 + d.redshift) * dm) + 25

# SALT2 quantities and their covariance
k = 2.5 / np.log(10)
d["mb"] = -2.5 * np.log10(d.x0)
d["res_raw"] = d.mb - d.mu
zerr = np.sqrt(d.redshift_err.fillna(0) ** 2 + (VPEC / C_KMS) ** 2)
d["var_mb"] = (k * d.x0_err / d.x0) ** 2 + (5 / np.log(10) * zerr / d.zcmb) ** 2
d["cov_mb_x1"] = -k * d.cov_x0_x1 / d.x0
d["cov_mb_c"] = -k * d.cov_x0_c / d.x0
d["p"] = norm.cdf((1.0 - d.restframe_gz) / d.restframe_gz_err)

passing = d[(d.fitquality_flag == 1) & (d.lccoverage_flag == 1)]
print(f"passing the basic cuts: {len(passing)} (published 2667)")
# Both 'snia' and 'snia-cosmo' are non-peculiar; only 'snia-pec' is removed.
nonpec = passing[passing.sn_type.isin(["snia", "snia-cosmo"])]
basic = nonpec[nonpec.x0.notna()].copy()
print(f"non-peculiar, passing the basic cuts: {len(nonpec)} (published 2629)")
print(f"of those, light-curve parameters withheld from the release: {len(nonpec) - len(basic)}; "
      f"largest redshift among them {nonpec[nonpec.x0.isna()].redshift.max():.4f}")
print(f"used: {len(basic)} (without a local colour: {basic.p.isna().sum()})")
print("redshift sources:", basic.source.value_counts().to_dict())


def nmad(x):
    return 1.4826 * np.median(np.abs(x - np.median(x)))


def standardised(t, alpha, beta, gamma, p):
    r = t.res_raw + alpha * t.x1 - beta * t.c - gamma * p
    return r - np.median(r)


def report(label, r):
    print(f"{label}: N = {len(r)}  nMAD = {nmad(r):.3f}  std = {np.std(r, ddof=1):.3f} mag")


raw = basic.res_raw - np.median(basic.res_raw)
std_pub = standardised(basic, p=basic.p.fillna(0.5), **OVERVIEW)
print("\n-- part 1: the release with the published coefficients")
report("before standardisation   (published 0.33 nMAD, 0.46 std)", raw)
report("after standardisation    (published 0.165 nMAD, 0.209 std, N 2629)", std_pub)
win = (basic.redshift >= 0.03) & (basic.redshift <= 0.1)
report("after, 0.03 <= z <= 0.1  (published 0.150 nMAD)", std_pub[win])
keep = np.abs(std_pub - np.median(std_pub)) < 4.1 * np.std(std_pub, ddof=1)
report("after, 4.1 sigma cut     (published 0.159 nMAD, 0.187 std, N 2606)", std_pub[keep])

# ---- part 2: own fit ------------------------------------------------------
vl = basic[(basic.redshift < 0.06) & basic.p.notna()].copy()
print(f"\n-- part 2: own fit, volume limited, with local colour: {len(vl)}")


def pieces(t, m0, alpha, beta, gamma, sint):
    r = t.res_raw.to_numpy() - m0 + alpha * t.x1.to_numpy() - beta * t.c.to_numpy() - gamma * t.p.to_numpy()
    vx, vc = t.x1_err.to_numpy() ** 2, t.c_err.to_numpy() ** 2
    obs = (t.var_mb.to_numpy() + alpha ** 2 * vx + beta ** 2 * vc
           + 2 * alpha * t.cov_mb_x1.to_numpy() - 2 * beta * t.cov_mb_c.to_numpy()
           - 2 * alpha * beta * t.cov_x1_c.to_numpy())
    s2 = obs + sint ** 2
    total = s2 + alpha ** 2 * vx + beta ** 2 * vc      # after profiling the true x1 and c
    return r, s2, total


def fit(t):
    sint = 0.15
    start = dict(m0=np.median(t.res_raw), alpha=0.1, beta=2.5, gamma=0.1)
    for _ in range(10):
        def chi2(m0, alpha, beta, gamma):
            r, s2, total = pieces(t, m0, alpha, beta, gamma, sint)
            if np.any(s2 <= 0):
                return 1e12
            return np.sum(r ** 2 / total) + np.sum(np.log(s2))

        m = Minuit(chi2, **start)
        m.errordef = Minuit.LEAST_SQUARES
        m.migrad()
        m.hesse()
        if not m.valid:
            raise SystemExit("the minimiser did not converge")
        start = {n: m.values[n] for n in start}

        def excess(s):
            r, _, total = pieces(t, sint=s, **start)
            return np.sum(r ** 2 / total) / (len(t) - 4) - 1

        lo, hi = 0.0, 1.0
        for _ in range(60):
            mid = 0.5 * (lo + hi)
            lo, hi = (mid, hi) if excess(mid) > 0 else (lo, mid)
        sint = mid
    return start, {n: m.errors[n] for n in start}, sint


best, err, sint = fit(vl)
r, _, total = pieces(vl, sint=sint, **best)
prob = 2 * norm.sf(np.abs(r) / np.sqrt(total))
out = len(vl) * prob < 0.5
print(f"Chauvenet rejects {out.sum()} (published 7)")
vl = vl[~out]
best, err, sint = fit(vl)
print(f"fitted sample: {len(vl)} (published 938)")
for n in ("alpha", "beta", "gamma"):
    print(f"{n:5s} = {best[n]:.3f} +- {err[n]:.3f}   published {PUB[n]:.3f}   difference {best[n] - PUB[n]:+.3f}")
print(f"sigma_int = {sint:.3f} mag (not released)")
own = standardised(vl, best["alpha"], best["beta"], best["gamma"], vl.p)
report("volume-limited residuals with own coefficients", own)

checks = [
    abs(len(nonpec) - 2629) <= 40,
    abs(nmad(raw) - 0.33) <= 0.020,
    abs(nmad(std_pub) - 0.165) <= 0.010 and abs(np.std(std_pub, ddof=1) - 0.209) <= 0.020,
    abs(best["alpha"] - 0.161) <= 0.020 and abs(best["beta"] - 3.05) <= 0.12
    and abs(best["gamma"] - 0.143) <= 0.050,
]
for i, ok in enumerate(checks, 1):
    print(f"criterion {i}:", "PASS" if ok else "FAIL")
print("verdict:", "PASS" if all(checks) else "FAIL")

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
fig, (a, b) = plt.subplots(1, 2, gridspec_kw={"width_ratios": [1.15, 1]})

y = vl.res_raw - best["m0"] - best["beta"] * vl.c - best["gamma"] * vl.p
a.plot(vl.x1, y, "o", ms=2.5, color=GREY, alpha=0.5, mew=0, label=f"{len(vl)} SNe Ia, colour and step removed")
x = np.linspace(-3, 2.5, 100)
a.plot(x, -PUB["alpha"] * x, color=GOLD, lw=4, alpha=0.8, label="published α = 0.161")
a.plot(x, -best["alpha"] * x, color=NAVY, lw=1.4, label=f"this run α = {best['alpha']:.3f}")
edges = np.quantile(vl.x1, np.linspace(0, 1, 13))
mid = [np.median(vl.x1[(vl.x1 >= lo) & (vl.x1 <= hi)]) for lo, hi in zip(edges[:-1], edges[1:])]
med = [np.median(y[(vl.x1 >= lo) & (vl.x1 <= hi)]) for lo, hi in zip(edges[:-1], edges[1:])]
a.plot(mid, med, "o", color=NAVY, ms=6, label="binned medians")
a.set_xlim(-3.1, 2.6)
a.set_ylim(1.35, -1.15)
a.set_xlabel("SALT2 stretch x1")
a.set_ylabel("Hubble residual (mag)")
a.legend(frameon=False, fontsize=9.5, loc="upper left")

bins = np.linspace(-1.0, 1.0, 61)
width = bins[1] - bins[0]
b.hist(std_pub, bins=bins, color=GREY, alpha=0.55, label=f"{len(basic):,} SNe Ia, published coefficients")
g = np.linspace(-1.0, 1.0, 400)
b.plot(g, len(basic) * width * norm.pdf(g, 0, 0.165), color=GOLD, lw=4, alpha=0.8, label="Gaussian, published nMAD 0.165")
b.plot(g, len(basic) * width * norm.pdf(g, 0, nmad(std_pub)), color=NAVY, lw=1.4,
       label=f"Gaussian, this run nMAD {nmad(std_pub):.3f}")
b.set_ylim(0, 1.5 * len(basic) * width * norm.pdf(0, 0, 0.165))
b.set_xlabel("standardised residual (mag)")
b.set_ylabel("supernovae per bin")
b.legend(frameon=False, fontsize=9.5, loc="upper left")
fig.suptitle("Standardising the ZTF DR2 Type Ia supernovae", fontsize=15)
fig.tight_layout()
Path("work/first-light").mkdir(parents=True, exist_ok=True)
fig.savefig("work/first-light/astronomy-time-domain.png")
print("saved work/first-light/astronomy-time-domain.png")
```

Stdout:

```text
SNe Ia in the release table: 3628
passing the basic cuts: 2666 (published 2667)
non-peculiar, passing the basic cuts: 2628 (published 2629)
of those, light-curve parameters withheld from the release: 14; largest redshift among them 0.0148
used: 2614 (without a local colour: 54)
redshift sources: {'z_gal': 1513, 'z_snid': 850, 'z_nonSEDm': 135, 'z_SEDm': 99, 'z_unknown': 10, 'z_override': 7}

-- part 1: the release with the published coefficients
before standardisation   (published 0.33 nMAD, 0.46 std): N = 2614  nMAD = 0.330  std = 0.467 mag
after standardisation    (published 0.165 nMAD, 0.209 std, N 2629): N = 2614  nMAD = 0.165  std = 0.210 mag
after, 0.03 <= z <= 0.1  (published 0.150 nMAD): N = 2149  nMAD = 0.162  std = 0.196 mag
after, 4.1 sigma cut     (published 0.159 nMAD, 0.187 std, N 2606): N = 2602  nMAD = 0.164  std = 0.197 mag

-- part 2: own fit, volume limited, with local colour: 940
Chauvenet rejects 7 (published 7)
fitted sample: 933 (published 938)
alpha = 0.162 +- 0.007   published 0.161   difference +0.001
beta  = 3.097 +- 0.037   published 3.050   difference +0.047
gamma = 0.144 +- 0.016   published 0.143   difference +0.001
sigma_int = 0.105 mag (not released)
volume-limited residuals with own coefficients: N = 933  nMAD = 0.177  std = 0.213 mag
criterion 1: PASS
criterion 2: PASS
criterion 3: PASS
criterion 4: PASS
verdict: PASS
saved work/first-light/astronomy-time-domain.png
```

Stderr:

```text
Installed 25 packages in 687ms
```

Measured run summary (includes uv environment admission, not the home inventory time):

```json
{
  "date": "2026-12-04T10:56:30Z",
  "command": [
    "uv",
    "run",
    "--managed-python",
    "--script",
    "work/first-light/rework-timedomain.py"
  ],
  "seconds": 47.48,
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

The complete before/after modification-time inventories (155551 entries before, 155551 after) are retained in `rework-2026-12-04/time-domain/home-before.json` and `home-after.json`. The summary above lists every detected difference. This is a bounded check of the named paths, not an audit of every home-directory write.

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
