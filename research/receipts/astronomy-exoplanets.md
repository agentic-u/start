# Exoplanets and transits: WASP-18 b period receipt

Run on 2026-12-04, macOS 26.2 arm64, Python 3.12.15, from an empty bench folder with an empty uv cache and no installed Python. Verdict: **pass**. This was a cold test of the first result in `research/fields/astronomy/exoplanets.md`, run as the pack words it.

## Published result

Shporer A. et al. 2019, "TESS Full Orbital Phase Curve of the WASP-18b System", AJ 157, 178, Table 2. https://doi.org/10.3847/1538-3881/ab0f96 (preprint: https://arxiv.org/abs/1811.06020, the copy opened here is version 2).

P = 0.9414526 +0.0000016 -0.0000015 d, T0 = 2458375.169883 BJD_TDB, Rp/Rs = 0.09716, a/Rs = 3.562, transit depth (Rp/Rs)^2 = 9439 +27 -26 ppm, i = 84.88 deg. The paper's fit is a joint phase-curve fit to sectors 2 and 3. Independently opened in this review: https://arxiv.org/html/1811.06020v2, Table 2.

## What was run here, and how it differs

The SPOC 120 s PDCSAP light curve of TIC 100100827 for sector 2 only, default quality bitmask, one MAST file (`tess2018234235059-s0002-0000000100100827-0121-s_lc.fits`, 2.0 MB, SHA-256 `9e83d10406a7ee0274409cd19f39857abbadfbe907e0a1f033d18c00136b0c7b`). Flattened with a Savitzky-Golay window of 1501 cadences (2.08 d), searched with astropy's Box Least Squares over 0.5 to 5 d, refined, checked at half and twice the period, then 27 individual transits timed against a template built from the folded data and fitted with a linear ephemeris for the period uncertainty. The batman comparison fixes limb darkening at u = (0.2192, 0.3127), but uses e = 0 and w = 90 rather than the paper's e = 0.0091 and w = 269 deg. It is an approximate shape comparison, not the exact published model.

## Pass criteria

From the pack, stated there beforehand: the recovered period agrees with the published one to within 0.001 day, and the folded curve shows a single clean transit about one percent deep. In the script the second sentence is: median depth in the central half of the transit between 0.7 and 1.3 percent, and no phase bin outside transit deeper than a fifth of that.

## Result

| Quantity | Computed | Published |
| --- | --- | --- |
| Period, linear ephemeris of 27 transits | 0.9414578 +/- 0.0000037 d | 0.9414526 +/- 0.0000016 d |
| Period, BLS peak | 0.9414425 d | 0.9414526 d |
| Mid-transit offset from published ephemeris | -11.4 s (timing), -14.6 s (batman fit) | 0 |
| Central transit depth | 10734 ppm | 10651 ppm (computed circular approximation using published shape parameters, not a printed value) |
| Rp/Rs | 0.09787 +/- 0.00016 | 0.09716 |
| a/Rs | 3.454 +/- 0.027 | 3.562 |
| Inclination | 83.70 +/- 0.37 deg | 84.88 deg |

The period differs from the published value by 0.45 s, 1.3 combined standard deviations. Both criteria pass. The shape parameters differ by more than their formal errors (Rp/Rs by +4 sigma of this fit, a/Rs by -4 sigma): this is one sector of PDCSAP flux, a quick flatten, fixed limb darkening and no phase-curve terms, so they are not offered as a measurement.

The box depth (9954 ppm) and the central depth (10734 ppm) are not (Rp/Rs)^2. On a limb-darkened star the centre of the transit is deeper than the area ratio. The 10651 ppm comparison is computed by this script using a circular approximation and is not the paper's printed 9439 ppm area ratio. The script's output labels and the plot legend still call it the published model/shape; those need a writer rerun and are retained unchanged here.

## How to rerun

One command from an empty bench. Save the script as `work/first-light/period.py`; the data goes to `data/`.

```sh
uv run --managed-python --script work/first-light/period.py
```

The header pins the direct packages and sets a cutoff date for the ones underneath. The recorded run used a lock file (`uv lock --script`, then `uv run --locked --script`); the cutoff line was added afterwards, and resolving with it gives exactly the versions installed in that run, listed below.

## Script

```python
# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = [
#     "lightkurve==2.6.0",
#     "astropy==8.0.3",
#     "astroquery==0.4.12",
#     "batman-package==2.5.3",
#     "emcee==3.1.6",
#     "numpy==2.5.5",
#     "scipy==1.18.1",
#     "matplotlib==3.11.2",
#     "setuptools==84.2.1",  # batman 2.5.3 imports distutils, which Python 3.12 no longer ships
# ]
# [tool.uv]
# exclude-newer = "2026-12-04T10:00:00Z"
# ///
"""First light: orbital period of WASP-18 b from TESS sector 2 (SPOC 120 s)."""
import time
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib as mpl
import matplotlib.pyplot as plt
import lightkurve as lk
from astropy.timeseries import BoxLeastSquares

T_START = time.time()
BENCH = Path(__file__).resolve().parents[2]
DATA = BENCH / "data"
OUT = BENCH / "work" / "first-light"

P_PUB, P_PUB_ERR = 0.9414526, 0.0000016        # d, Shporer et al. 2019, AJ 157, 178, Table 2
T0_PUB = 2458375.169883 - 2457000.0            # BTJD (published value is BJD_TDB)
DEPTH_PUB = 9439e-6                            # (Rp/Rs)^2, same table

# 1. search and download
search = lk.search_lightcurve("TIC 100100827", mission="TESS", author="SPOC",
                              exptime=120, sector=2)
print(search)
assert len(search) == 1, "expected exactly one SPOC 120 s product for sector 2"
lc = search.download(download_dir=str(DATA), quality_bitmask="default", flux_column="pdcsap_flux")
print("file:", Path(lc.filename).name, "TICID", lc.meta.get("TICID"), "SECTOR", lc.meta.get("SECTOR"))
print("time format:", lc.time.format, lc.time.scale)
t_download = time.time()

# 2. clean, flatten, BLS
lc = lc.remove_nans().normalize()
flat, trend = lc.flatten(window_length=1501, polyorder=2, break_tolerance=50,
                         niters=5, sigma=3, return_trend=True)
t = np.asarray(flat.time.value, float)
y = np.asarray(flat.flux.value, float)
dy = np.asarray(flat.flux_err.value, float)
good = np.isfinite(t) & np.isfinite(y) & np.isfinite(dy) & (y < 1.01)
t, y, dy = t[good], y[good], dy[good]
baseline = t.max() - t.min()
print(f"cadences used: {t.size}, baseline {baseline:.3f} d, window 1501 cadences ({1501*120/86400:.2f} d)")

durations = np.array([0.04, 0.06, 0.08, 0.10])  # d
bls = BoxLeastSquares(t, y, dy)
freq = np.arange(1 / 5.0, 1 / 0.5, 0.1 * durations.min() / baseline**2)
coarse = bls.power(1 / freq, durations, objective="snr")
p0 = coarse.period[np.argmax(coarse.power)]
print(f"coarse BLS: {freq.size} frequencies, best P = {p0:.6f} d")

# 3. refine, check harmonics
fine_p = np.linspace(p0 - 0.002, p0 + 0.002, 8001)
fine = bls.power(fine_p, np.arange(0.06, 0.101, 0.002), objective="snr", oversample=20)
i = np.argmax(fine.power)
P, T0, dur, depth = fine.period[i], fine.transit_time[i], fine.duration[i], fine.depth[i]
for h in (0.5, 2.0):
    r = bls.power(np.linspace(h * P - 0.002, h * P + 0.002, 801), durations, objective="snr")
    print(f"peak S/N at {h}P: {r.power.max():.1f}  (at P: {fine.power[i]:.1f})")

# period uncertainty: individual transit times, linear ephemeris
model = bls.model(t, P, dur, T0)
epochs = np.round((t - T0) / P).astype(int)
tmid, emid, nmid = [], [], []
rms = np.std((y - model)[np.abs((t - T0 + 0.5 * P) % P - 0.5 * P) > dur])
ph_all = (t - T0 + 0.5 * P) % P - 0.5 * P
# trapezoid template built from the folded data itself
order = np.argsort(ph_all)
edges = np.linspace(-0.12, 0.12, 121)
cent = 0.5 * (edges[1:] + edges[:-1])
templ = np.array([np.median(y[(ph_all >= a) & (ph_all < b)]) for a, b in zip(edges[:-1], edges[1:])])
shifts = np.linspace(-0.01, 0.01, 2001)
for n in np.unique(epochs):
    m = (epochs == n) & (np.abs(ph_all) < 0.12)
    if np.sum(m & (np.abs(ph_all) < dur / 2)) < 0.8 * dur * 720:
        continue
    chi = np.array([np.sum(((y[m] - np.interp(ph_all[m] - s, cent, templ)) / rms) ** 2) for s in shifts])
    k = np.argmin(chi)
    inside = shifts[chi < chi[k] + 1.0]
    tmid.append(T0 + n * P + shifts[k])
    emid.append(max(0.5 * (inside.max() - inside.min()), 5e-5))
    nmid.append(n)
tmid, emid, nmid = map(np.array, (tmid, emid, nmid))
A = np.vstack([nmid, np.ones_like(nmid)]).T / emid[:, None]
cov = np.linalg.inv(A.T @ A)
P_lin, T0_lin = cov @ A.T @ (tmid / emid)
chi2r = np.sum(((tmid - T0_lin - nmid * P_lin) / emid) ** 2) / (len(nmid) - 2)
P_err = np.sqrt(cov[0, 0] * max(chi2r, 1.0))
T0_err = np.sqrt(cov[1, 1] * max(chi2r, 1.0))

# 4. compare
ph = (t - T0_lin + 0.5 * P_lin) % P_lin - 0.5 * P_lin
core = np.abs(ph) < 0.25 * dur
oot = (np.abs(ph) > 0.75 * dur) & (np.abs(ph) < 2.0 * dur)
depth_core = np.median(y[oot]) - np.median(y[core])
n_pred = round((T0_lin - T0_PUB) / P_PUB)
oc = (T0_lin - (T0_PUB + n_pred * P_PUB)) * 86400
print(f"transits timed: {len(nmid)}, reduced chi2 of linear ephemeris {chi2r:.2f}")
print(f"BLS refined      P = {P:.7f} d, duration {dur*24:.2f} h, box depth {depth*1e6:.0f} ppm")
print(f"linear ephemeris P = {P_lin:.7f} +/- {P_err:.7f} d")
print(f"                 T0 = BTJD {T0_lin:.6f} +/- {T0_err:.6f}")
print(f"published        P = {P_PUB:.7f} +/- {P_PUB_ERR:.7f} d")
print(f"difference BLS - published = {P-P_PUB:+.2e} d; timing - published = {P_lin-P_PUB:+.2e} d ({(P_lin-P_PUB)/np.hypot(P_err,P_PUB_ERR):+.2f} sigma)")
print(f"mid-transit offset from published ephemeris: {oc:+.1f} s")
print(f"mid-transit depth (median, central half) = {depth_core*1e6:.0f} ppm; published (Rp/Rs)^2 = {DEPTH_PUB*1e6:.0f} ppm")

other = np.abs(ph) > 0.75 * dur
nb = 200
pe = np.linspace(-0.5, 0.5, nb + 1)
phase = ph / P_lin
binned = np.array([np.median(y[(phase >= a) & (phase < b)]) for a, b in zip(pe[:-1], pe[1:])])
pc = 0.5 * (pe[1:] + pe[:-1])
deepest_oot = (1 - binned[np.abs(pc) * P_lin > 0.75 * dur]).max()
print(f"deepest phase bin outside transit: {deepest_oot*1e6:.0f} ppm below unity")

ok_p = abs(P - P_PUB) < 0.001 and abs(P_lin - P_PUB) < 0.001
ok_d = 0.007 < depth_core < 0.013 and deepest_oot < 0.2 * depth_core
print("PASS period within 0.001 d:", ok_p)
print("PASS single transit about one percent deep:", ok_d)

# like-for-like depth: a box or central depth is not (Rp/Rs)^2 once the star is limb darkened
import batman
from scipy.optimize import least_squares

def transit(times, per, t0, rp, a, inc):
    m = batman.TransitParams()
    m.t0, m.per, m.rp, m.a, m.inc = t0, per, rp, a, inc
    m.ecc, m.w = 0.0, 90.0
    m.u, m.limb_dark = [0.2192, 0.3127], "quadratic"   # fixed, as in the paper
    return batman.TransitModel(m, times, supersample_factor=7, exp_time=120 / 86400).light_curve(m)

near = np.abs(ph) < 1.5 * dur
sol = least_squares(lambda q: (y[near] / q[5] - transit(t[near], *q[:5])) / (dy[near] / q[5]),
                    x0=[P_lin, T0_lin, 0.1, 3.5, 85.0, 1.0],
                    x_scale=[1e-6, 1e-4, 1e-3, 0.05, 0.3, 1e-4], diff_step=1e-8)
chi2r_fit = np.sum(sol.fun**2) / (sol.fun.size - sol.x.size)
sig = np.sqrt(np.diag(np.linalg.inv(sol.jac.T @ sol.jac)) * chi2r_fit)
P_fit, T0_fit, rp_fit, a_fit, i_fit = sol.x[:5]
inc_pub, a_pub, rp_pub = 84.88, 3.562, 0.09716
central_pub = 1 - transit(np.array([T0_lin]), P_lin, T0_lin, rp_pub, a_pub, inc_pub)[0]
print(f"batman fit       P = {P_fit:.7f} +/- {sig[0]:.7f} d, T0 = BTJD {T0_fit:.6f} +/- {sig[1]:.6f}")
print(f"                 Rp/Rs = {rp_fit:.5f} +/- {sig[2]:.5f} (published {rp_pub}), a/Rs = {a_fit:.3f} +/- {sig[3]:.3f} (published {a_pub}), i = {i_fit:.2f} +/- {sig[4]:.2f} (published {inc_pub})")
print(f"                 (Rp/Rs)^2 = {rp_fit**2*1e6:.0f} ppm (published {DEPTH_PUB*1e6:.0f} ppm), reduced chi2 {chi2r_fit:.2f}")
print(f"central depth of the published model with limb darkening: {central_pub*1e6:.0f} ppm; measured {depth_core*1e6:.0f} ppm (median of central half)")
oc_fit = (T0_fit - (T0_PUB + round((T0_fit - T0_PUB) / P_PUB) * P_PUB)) * 86400
print(f"mid-transit offset of batman fit from published ephemeris: {oc_fit:+.1f} s")

# figure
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
x = ph * 24
win = np.abs(x) < 3.2
be = np.linspace(-3.2, 3.2, 81)
bc = 0.5 * (be[1:] + be[:-1])
bm = np.array([np.mean(y[(x >= a) & (x < b)]) for a, b in zip(be[:-1], be[1:])])
fig, ax = plt.subplots()
ax.plot(x[win], (y[win] - 1) * 100, ".", ms=1.8, color=GREY, alpha=0.45, label="TESS 120 s cadences")
ax.plot(bc, (bm - 1) * 100, "o", ms=5, color=NAVY, label="binned, folded at the computed period")
xm = np.linspace(-3.2, 3.2, 1200)
ax.plot(xm, (sol.x[5] * transit(T0_lin + xm / 24, P_lin, T0_lin, rp_pub, a_pub, inc_pub) - 1) * 100,
        color=GOLD, lw=2.0, label="published transit shape, on the fitted baseline")
ax.set_xlim(-3.2, 3.2)
ax.set_ylim(-1.45, 0.62)
ax.set_xlabel("hours from mid-transit")
ax.set_ylabel("flux change (percent)")
ax.set_title("WASP-18 b, TESS sector 2, folded transit")
ax.legend(loc="upper right", frameon=False, fontsize=11)
ax.text(0.015, 0.98, f"computed P = {P_lin:.7f} $\\pm$ {P_err:.7f} d\npublished P = {P_PUB:.7f} $\\pm$ {P_PUB_ERR:.7f} d",
        transform=ax.transAxes, va="top", fontsize=11, color=NAVY)
fig.tight_layout()
fig.savefig(OUT / "astronomy-exoplanets.png")
print(f"download {t_download - T_START:.1f} s, total script {time.time() - T_START:.1f} s")
```

## Output

```text
SearchResult containing 1 data products.

 #     mission     year author exptime target_name distance
                                  s                 arcsec 
--- -------------- ---- ------ ------- ----------- --------
  0 TESS Sector 02 2018   SPOC     120   100100827      0.0
file: tess2018234235059-s0002-0000000100100827-0121-s_lc.fits TICID 100100827 SECTOR 2
time format: btjd tdb
cadences used: 18299, baseline 27.406 d, window 1501 cadences (2.08 d)
coarse BLS: 337989 frequencies, best P = 0.941374 d
peak S/N at 0.5P: 479.4  (at P: 689.1)
peak S/N at 2.0P: 487.7  (at P: 689.1)
transits timed: 27, reduced chi2 of linear ephemeris 1.06
BLS refined      P = 0.9414425 d, duration 1.94 h, box depth 9954 ppm
linear ephemeris P = 0.9414578 +/- 0.0000037 d
                 T0 = BTJD 1354.457794 +/- 0.000061
published        P = 0.9414526 +/- 0.0000016 d
difference BLS - published = -1.01e-05 d; timing - published = +5.21e-06 d (+1.29 sigma)
mid-transit offset from published ephemeris: -11.4 s
mid-transit depth (median, central half) = 10734 ppm; published (Rp/Rs)^2 = 9439 ppm
deepest phase bin outside transit: 470 ppm below unity
PASS period within 0.001 d: True
PASS single transit about one percent deep: True
batman fit       P = 0.9414592 +/- 0.0000038 d, T0 = BTJD 1354.457756 +/- 0.000061
                 Rp/Rs = 0.09787 +/- 0.00016 (published 0.09716), a/Rs = 3.454 +/- 0.027 (published 3.562), i = 83.70 +/- 0.37 (published 84.88)
                 (Rp/Rs)^2 = 9579 ppm (published 9439 ppm), reduced chi2 1.10
central depth of the published model with limb darkening: 10651 ppm; measured 10734 ppm (median of central half)
mid-transit offset of batman fit from published ephemeris: -14.6 s
download 16.9 s, total script 53.8 s
```

## Packages installed

```text
aiobotocore==3.10.0, aiohappyeyeballs==2.7.1, aiohttp==3.14.5, aioitertools==0.13.0, aiosignal==1.4.0, astropy==8.0.3, astropy-iers-data==0.2026.11.30.0.36.9, astroquery==0.4.12, attrs==26.1.0, batman-package==2.5.3, beautifulsoup4==4.15.0, bokeh==3.10.2, botocore==1.43.117, certifi==2026.11.20, charset-normalizer==3.5.3, cloudpickle==3.1.3, contourpy==1.4.0, cycler==0.12.1, emcee==3.1.6, fbpca==1.0, fonttools==4.69.1, frozenlist==1.8.0, fsspec==2026.9.0, html5lib==1.1, idna==3.21, jaraco-classes==3.4.0, jaraco-context==6.1.2, jaraco-functools==4.6.0, jinja2==3.1.6, jmespath==1.1.0, joblib==1.6.0, keyring==25.7.0, kiwisolver==1.5.1, lightkurve==2.6.0, markupsafe==3.0.4, matplotlib==3.11.2, memoization==0.4.0, more-itertools==11.2.1, multidict==7.2.1, narwhals==2.30.0, numpy==2.5.5, packaging==26.4, pandas==2.3.3, patsy==1.0.3, pillow==13.0.0, propcache==0.5.4, pyerfa==2.0.1.5, pyparsing==3.3.3, python-dateutil==2.9.0.post0, pytz==2026.6, pyvo==1.10.0, pyyaml==6.0.4, requests==2.34.2, s3fs==2026.9.0, scikit-learn==1.9.1, scipy==1.18.1, setuptools==84.2.1, six==1.17.0, soupsieve==4.1.4, threadpoolctl==3.8.0, tornado==6.6.2, tqdm==4.70.1, typing-extensions==4.16.0, tzdata==2026.6, uncertainties==3.2.3, urllib3==2.8.0, webencodings==0.6.1, wrapt==2.5.2, xyzservices==2026.9.1, yarl==1.25.1
```

## Time and size

Apple silicon laptop, 10 cores, 16 GB, internal SSD, while other jobs were running (one-minute load average 79 at the start, 40 at the end). uv 0.13.1.

- Empty folder to result: 355 s.
- Of that, the script itself: 54 s, including 17 s to download the light curve.
- The rest, about 5 minutes, is fetching Python, downloading and building the packages, first import and the font cache.
- Environment on disk afterwards: 0.9 GB. Data: 2.0 MB.

An earlier cold run of the same analysis with everything on an external USB hard disk, on the same loaded machine, took about 31 minutes. Put the bench on the internal disk.

## Where the pack's instructions were wrong or unclear

1. `batman-package` 2.5.3 does not import on Python 3.12 (`ModuleNotFoundError: No module named 'distutils'`). The bench needs `setuptools`. It is also built from source, so a C compiler (Apple's command line tools) is needed.
2. The bench lists no versions, so two people following it can get different environments.
3. lightkurve writes to `~/.lightkurve/cache` unless a download directory is passed or `XDG_CACHE_HOME/lightkurve` exists. BENCH.md asks for everything to stay inside the bench.
4. "Flatten with a window much longer than the transit": lightkurve's `window_length` counts cadences. Give the number (1501 cadences, 2.08 d).
5. The flux column (PDCSAP or SAP) and the quality bitmask are not stated in the steps, although the AGENTS notes require saying which was used.
6. "Compare with the published period and depth": no published depth is given, and a box depth is not (Rp/Rs)^2. State the published (Rp/Rs)^2 = 9439 ppm and compare with the limb-darkened model.
7. The AGENTS notes require a period uncertainty, but the steps give no way to get one.
8. The published period comes from sectors 2 and 3 together; the first light uses sector 2 alone. Worth one sentence.
9. The pack pointed to this receipt before it existed.
10. The batman documentation link in the pack's Sources and in the page data (`https://lweb.cfa.harvard.edu/~lkreidberg/batman/`) returns HTTP 404. `https://lkreidberg.github.io/batman/docs/html/index.html` answers.
11. The published value, citation and ADS link in the page data are correct. The ADS page answers scripted requests with HTTP 202; it opens in a browser, and the DOI above resolves.

## Second-agent review, 2026-12-04

Review snapshot before the rework below. Later sections supply the bench probe, corrected figure/output and recovered cold timing provenance. The original script and output are preserved; their superseded figure labels describe the first run, not the replacement PNG.

Opened Shporer et al. Table 2 in full at https://arxiv.org/html/1811.06020v2. Period and asymmetric errors, area-ratio depth and asymmetric errors, shape parameters and fixed eccentricity were found there. The DOI resolved to the publisher, whose metadata confirms AJ 157, 178. The ADS URL returned an empty HTTP 202 response here, so its displayed content was not verified; the page now links the accessible full text. The `claims.md` example in `research/BENCH.md` cites Shporer et al. 2019, AJ 157, 178, which matches this paper; that file was not edited.

All First light and page firstLight numbers trace to Output or the recorded timing, apart from newly added published uncertainties read directly from Table 2. Six minutes rounds 355 s. Both original criteria pass: period within 0.001 d, central depth 10734 ppm within 7000 to 13000 ppm, and deepest outside-transit bin 470 ppm below one fifth of the central depth. No script was rerun. The published period is not used to select the BLS peak or individual timing fit in the supplied script.

All pack Sources and page bench/data URLs were opened. The old batman URL returned 404; https://lkreidberg.github.io/batman/docs/html/index.html resolves to its documentation. Lightkurve v2.6.0 source at https://github.com/lightkurve/lightkurve/blob/v2.6.0/src/lightkurve/config/__init__.py confirms `lk.conf.cache_dir` and the requirement to precreate the package directories under `XDG_CACHE_HOME` and `XDG_CONFIG_HOME`. The pack now describes this setup. It was not cold-tested here. Exact original cache/environment commands and the original lock file are still missing; the later cutoff's equivalence to that lock was not independently checked.

The pinned first-result packages are all listed in installed packages, including setuptools 84.2.1. A C compiler remains a prerequisite for the recorded batman source build. The original record establishes installation, not an exercised emcee posterior fit. Retrieval codes, RV packages, full-frame extraction and the JWST pipeline named under Deeper have not been installed or tested in this receipt. They require separate setup; no execution on this transit bench is claimed.

## Bench probe

### 2026-12-04 rework

One shared environment covers all four astronomy C benches. The command below was run once, sequentially, and this exact script and output are recorded in each receipt. Small synthetic calls establish working imports and APIs, not scientific acceptance of every menu task. Astroquery constructs a Horizons request without sending it; yt measures a synthetic cube; emcee samples a synthetic Gaussian. The jplephem call opens the existing recorded `cold/solar-system/data/de440s.bsp`; populate that file using the solar-system receipt's kernel download before repeating this shared probe. No new science-data download was needed.

Setup saved as `rework_env.sh`, sourced from the run root:

```sh
# Source from the astronomy C run root. All newly written state stays here.
export UV_CACHE_DIR="$PWD/uv-cache"
export UV_PYTHON_INSTALL_DIR="$PWD/uv-python"
unset UV_PYTHON_PREFERENCE
export XDG_CACHE_HOME="$PWD/cache/xdg"
export XDG_CONFIG_HOME="$PWD/cache/config"
export MPLCONFIGDIR="$PWD/cache/mpl"
export TMPDIR="$PWD/tmp"
export OMP_NUM_THREADS=1
export OPENBLAS_NUM_THREADS=1
mkdir -p rework cache/mpl cache/xdg cache/config tmp
```

Exact command:

```sh
source rework_env.sh
uv run --managed-python --script bench_probe.py > rework/bench-probe.log 2>&1
```

An initial invocation failed before Python started because `--managed-python` conflicts with the inherited `UV_PYTHON_PREFERENCE`. The setup above removes that conflict. No package failure was hidden.

```python
# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = [
#   "numpy==2.5.5", "scipy==1.18.1", "astropy==8.0.3", "matplotlib==3.11.2",
#   "requests==2.34.2", "jplephem==2.24", "rebound==5.2.3", "reboundx==5.1.0",
#   "astroquery==0.4.12", "yt==4.4.4", "ccdproc==2.5.1", "photutils==3.1.1",
#   "astroplan==0.10.1", "lightkurve==2.6.0", "batman-package==2.5.3",
#   "setuptools==84.2.1", "emcee==3.1.6",
# ]
# ///
"""Shared small-call probe for the four astronomy C benches. Run from the run root."""
import os
from pathlib import Path
import subprocess
import sys
import time
import warnings
from importlib.metadata import version

ROOT = Path(__file__).resolve().parent
START = time.monotonic()
def portable_warning(message, category, filename, lineno, file=None, line=None):
    return f"{Path(filename).relative_to(ROOT)}:{lineno}: {category.__name__}: {message}\n"
warnings.formatwarning = portable_warning
for package in ("astropy", "lightkurve", "astroquery"):
    for variable in ("XDG_CACHE_HOME", "XDG_CONFIG_HOME"):
        (Path(os.environ[variable]) / package).mkdir(parents=True, exist_ok=True)
os.environ["MPLBACKEND"] = "Agg"
print("Python", sys.version.split()[0], flush=True)

import setuptools
from setuptools import Distribution
print("setuptools", version("setuptools"), "distribution", Distribution({"name": "probe"}).get_name(), flush=True)
import numpy as np
print("numpy", np.__version__, "dot", np.dot([1, 2], [3, 4]), flush=True)
import scipy
from scipy.optimize import least_squares
print("scipy", scipy.__version__, "least_squares", least_squares(lambda x: x - 2, [0.0]).x.tolist(), flush=True)
import astropy
from astropy import units as u
from astropy.coordinates import EarthLocation, SkyCoord
from astropy.time import Time
from astropy.utils import iers
iers.conf.auto_download = False
print("astropy", astropy.__version__, "au_km", u.au.to(u.km), flush=True)
import matplotlib
from matplotlib.figure import Figure
fig = Figure()
fig.subplots().plot([0, 1], [0, 1])
fig.savefig(ROOT / "rework" / "probe.png")
print("matplotlib", matplotlib.__version__, "saved rework/probe.png", flush=True)
import requests
prepared = requests.Request("GET", "https://example.org/", params={"probe": 1}).prepare()
print("requests", requests.__version__, "prepared", prepared.method, flush=True)
import jplephem
from jplephem.spk import SPK
with SPK.open(ROOT / "cold" / "solar-system" / "data" / "de440s.bsp") as kernel:
    p = kernel[0, 3].compute(2451545.0)
print("jplephem", jplephem.__version__, "DE440s EMB position km", np.round(p, 3).tolist(), flush=True)
import rebound
sim = rebound.Simulation()
sim.add(m=1)
sim.add(m=1e-3, a=1)
sim.integrate(1.0)
print("rebound", rebound.__version__, "integrated t", sim.t, flush=True)
import reboundx
extra = reboundx.Extras(sim)
force = extra.load_force("gr_potential")
extra.add_force(force)
force.params["c"] = 10000.0
sim.integrate(1.1)
print("reboundx", reboundx.__version__, "gr_potential integrated t", sim.t, flush=True)
import astroquery
from astroquery.jplhorizons import Horizons
payload = Horizons(id="136199", location="I41", epochs=[2458400.5]).ephemerides(get_query_payload=True)
print("astroquery", astroquery.__version__, "Horizons payload", payload["EPHEM_TYPE"], flush=True)
import yt
yt.set_log_level(40)
ds = yt.load_uniform_grid({("gas", "density"): (np.ones((8, 8, 8)), "g/cm**3")}, (8, 8, 8), length_unit="cm")
mass = ds.all_data().quantities.total_quantity(("gas", "mass")).to_value("g")
print("yt", yt.__version__, "uniform cube mass g", float(mass), flush=True)
import ccdproc
from astropy.nddata import CCDData
corrected = ccdproc.subtract_bias(CCDData(np.full((8, 8), 10.0), unit="adu"), CCDData(np.full((8, 8), 2.0), unit="adu"))
print("ccdproc", ccdproc.__version__, "bias-subtracted mean ADU", float(corrected.data.mean()), flush=True)
import photutils
from photutils.aperture import CircularAperture, aperture_photometry
phot = aperture_photometry(np.ones((16, 16)), CircularAperture((8, 8), r=2))
print("photutils", photutils.__version__, "unit-image aperture sum", float(phot["aperture_sum"][0]), flush=True)
import astroplan
observer = astroplan.Observer(location=EarthLocation.from_geodetic(-70.404*u.deg, -24.627*u.deg, 2635*u.m), name="Paranal")
target = astroplan.FixedTarget(coord=SkyCoord(0*u.deg, -30*u.deg), name="probe")
altitude = observer.altaz(Time("2026-12-04T04:00:00"), target).alt.deg
print("astroplan", astroplan.__version__, "Paranal target altitude deg", float(altitude), flush=True)
import lightkurve as lk
lk.conf.cache_dir = str(Path(os.environ["XDG_CACHE_HOME"]) / "lightkurve")
lc = lk.LightCurve(time=np.arange(9), flux=np.ones(9))
print("lightkurve", lk.__version__, "normalized flux mean", float(lc.normalize().flux.mean().value), flush=True)
import batman
params = batman.TransitParams()
params.t0, params.per, params.rp, params.a, params.inc = 0.0, 1.0, 0.1, 5.0, 90.0
params.ecc, params.w, params.u, params.limb_dark = 0.0, 90.0, [0.2, 0.3], "quadratic"
flux = batman.TransitModel(params, np.array([0.0, 0.25])).light_curve(params)
print("batman-package", version("batman-package"), "model flux", flux.tolist(), flush=True)
import emcee
np.random.seed(20261204)
sampler = emcee.EnsembleSampler(8, 1, lambda x: -0.5*np.sum(x*x))
sampler.run_mcmc(np.linspace(-1, 1, 8).reshape(8, 1), 20, progress=False)
print("emcee", emcee.__version__, "chain shape", sampler.get_chain().shape, "mean acceptance", float(sampler.acceptance_fraction.mean()), flush=True)
for args in (["uv", "--version"], ["gzip", "--version"]):
    result = subprocess.run(args, check=True, capture_output=True, text=True)
    print(args[0], "version command:", (result.stdout + result.stderr).strip() or "no version string returned; exit 0", flush=True)
compressed = subprocess.run(["gzip", "-c"], input=b"bench probe\n", check=True, capture_output=True).stdout
restored = subprocess.run(["gzip", "-dc"], input=compressed, check=True, capture_output=True).stdout
assert restored == b"bench probe\n"
print("gzip compression/decompression round trip", len(restored), "bytes", flush=True)
print("ALL BENCH CALLS PASS; seconds", round(time.monotonic()-START, 3), flush=True)
```

Combined output as recorded:

```text
Python 3.12.15
setuptools 84.2.1 distribution probe
numpy 2.5.5 dot 11
scipy 1.18.1 least_squares [2.0]
astropy 8.0.3 au_km 149597870.7
matplotlib 3.11.2 saved rework/probe.png
requests 2.34.2 prepared GET
jplephem 2.24 DE440s EMB position km [-27570283.695, 132358140.388, 57417728.597]
rebound 5.2.3 integrated t 1.0
reboundx 5.1.0 gr_potential integrated t 1.1
astroquery 0.4.12 Horizons payload OBSERVER
yt 4.4.4 uniform cube mass g 1.0
ccdproc 2.5.1 bias-subtracted mean ADU 8.0
photutils 3.1.1 unit-image aperture sum 12.566370614359172
astroplan 0.10.1 Paranal target altitude deg 35.07788907580427
uv-cache/environments-v2/bench-probe-af169753b32835d9/lib/python3.12/site-packages/lightkurve/prf/__init__.py:7: UserWarning: Warning: the tpfmodel submodule is not available without oktopus installed, which requires a current version of autograd. See #1452 for details.
lightkurve 2.6.0 normalized flux mean 1.0
batman-package 2.5.3 model flux [0.9886849435400444, 1.0]
emcee 3.1.6 chain shape (20, 8, 1) mean acceptance 0.90625
uv version command: uv 0.13.1 (62faed335 2026-10-13 aarch64-apple-darwin)
gzip version command: Apple gzip 475
gzip compression/decompression round trip 12 bytes
ALL BENCH CALLS PASS; seconds 5.073
```

## Figure and output rerun

### 2026-12-04 rework

The exact recorded sector-2 FITS file was read locally after checking its original SHA-256. PDCSAP, default quality filter, flattening, BLS search, transit timing and circular batman settings are unchanged. The plot and output now call the comparison a circular approximation using published shape parameters; the paper's nonzero eccentricity was not inserted into this rerun. The period, depth and pass booleans reproduce the original printed precision. The outcome remains pass. Warning filenames are printed relative to the run root; the optional Lightkurve tpfmodel warning is retained. The read timer now says recorded-file read rather than download. The original script and output above are retained as history.

The setup is the `rework_env.sh` recorded under Bench probe. Exact command from the run root:

```sh
source rework_env.sh
uv run --managed-python --script rework/exoplanets/period.py > rework/exoplanets/period.log 2>&1
```

Full rerun script:

```python
# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = [
#     "lightkurve==2.6.0",
#     "astropy==8.0.3",
#     "astroquery==0.4.12",
#     "batman-package==2.5.3",
#     "emcee==3.1.6",
#     "numpy==2.5.5",
#     "scipy==1.18.1",
#     "matplotlib==3.11.2",
#     "setuptools==84.2.1",  # batman 2.5.3 imports distutils, which Python 3.12 no longer ships
# ]
# [tool.uv]
# exclude-newer = "2026-12-04T10:00:00Z"
# ///
"""First light: orbital period of WASP-18 b from TESS sector 2 (SPOC 120 s)."""
import time
from pathlib import Path
import warnings

RUN_ROOT = Path(__file__).resolve().parents[2]
def portable_warning(message, category, filename, lineno, file=None, line=None):
    return f"{Path(filename).relative_to(RUN_ROOT)}:{lineno}: {category.__name__}: {message}\n"
warnings.formatwarning = portable_warning

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib as mpl
import matplotlib.pyplot as plt
import lightkurve as lk
from astropy.timeseries import BoxLeastSquares

T_START = time.time()
BENCH = Path(__file__).resolve().parents[2]
DATA = BENCH / "cold" / "exoplanets" / "data"
OUT = BENCH / "rework" / "exoplanets"

P_PUB, P_PUB_ERR = 0.9414526, 0.0000016        # d, Shporer et al. 2019, AJ 157, 178, Table 2
T0_PUB = 2458375.169883 - 2457000.0            # BTJD (published value is BJD_TDB)
DEPTH_PUB = 9439e-6                            # (Rp/Rs)^2, same table

# 1. Read the original recorded file; the reduction settings below are unchanged.
import hashlib
fits_path = DATA / "mastDownload" / "TESS" / "tess2018234235059-s0002-0000000100100827-0121-s" / "tess2018234235059-s0002-0000000100100827-0121-s_lc.fits"
digest = hashlib.sha256(fits_path.read_bytes()).hexdigest()
assert digest == "9e83d10406a7ee0274409cd19f39857abbadfbe907e0a1f033d18c00136b0c7b"
print("recorded FITS SHA-256", digest)
lc = lk.read(str(fits_path), quality_bitmask="default", flux_column="pdcsap_flux")
print("file:", Path(lc.filename).name, "TICID", lc.meta.get("TICID"), "SECTOR", lc.meta.get("SECTOR"))
print("time format:", lc.time.format, lc.time.scale)
t_download = time.time()

# 2. clean, flatten, BLS
lc = lc.remove_nans().normalize()
flat, trend = lc.flatten(window_length=1501, polyorder=2, break_tolerance=50,
                         niters=5, sigma=3, return_trend=True)
t = np.asarray(flat.time.value, float)
y = np.asarray(flat.flux.value, float)
dy = np.asarray(flat.flux_err.value, float)
good = np.isfinite(t) & np.isfinite(y) & np.isfinite(dy) & (y < 1.01)
t, y, dy = t[good], y[good], dy[good]
baseline = t.max() - t.min()
print(f"cadences used: {t.size}, baseline {baseline:.3f} d, window 1501 cadences ({1501*120/86400:.2f} d)")

durations = np.array([0.04, 0.06, 0.08, 0.10])  # d
bls = BoxLeastSquares(t, y, dy)
freq = np.arange(1 / 5.0, 1 / 0.5, 0.1 * durations.min() / baseline**2)
coarse = bls.power(1 / freq, durations, objective="snr")
p0 = coarse.period[np.argmax(coarse.power)]
print(f"coarse BLS: {freq.size} frequencies, best P = {p0:.6f} d")

# 3. refine, check harmonics
fine_p = np.linspace(p0 - 0.002, p0 + 0.002, 8001)
fine = bls.power(fine_p, np.arange(0.06, 0.101, 0.002), objective="snr", oversample=20)
i = np.argmax(fine.power)
P, T0, dur, depth = fine.period[i], fine.transit_time[i], fine.duration[i], fine.depth[i]
for h in (0.5, 2.0):
    r = bls.power(np.linspace(h * P - 0.002, h * P + 0.002, 801), durations, objective="snr")
    print(f"peak S/N at {h}P: {r.power.max():.1f}  (at P: {fine.power[i]:.1f})")

# period uncertainty: individual transit times, linear ephemeris
model = bls.model(t, P, dur, T0)
epochs = np.round((t - T0) / P).astype(int)
tmid, emid, nmid = [], [], []
rms = np.std((y - model)[np.abs((t - T0 + 0.5 * P) % P - 0.5 * P) > dur])
ph_all = (t - T0 + 0.5 * P) % P - 0.5 * P
# trapezoid template built from the folded data itself
order = np.argsort(ph_all)
edges = np.linspace(-0.12, 0.12, 121)
cent = 0.5 * (edges[1:] + edges[:-1])
templ = np.array([np.median(y[(ph_all >= a) & (ph_all < b)]) for a, b in zip(edges[:-1], edges[1:])])
shifts = np.linspace(-0.01, 0.01, 2001)
for n in np.unique(epochs):
    m = (epochs == n) & (np.abs(ph_all) < 0.12)
    if np.sum(m & (np.abs(ph_all) < dur / 2)) < 0.8 * dur * 720:
        continue
    chi = np.array([np.sum(((y[m] - np.interp(ph_all[m] - s, cent, templ)) / rms) ** 2) for s in shifts])
    k = np.argmin(chi)
    inside = shifts[chi < chi[k] + 1.0]
    tmid.append(T0 + n * P + shifts[k])
    emid.append(max(0.5 * (inside.max() - inside.min()), 5e-5))
    nmid.append(n)
tmid, emid, nmid = map(np.array, (tmid, emid, nmid))
A = np.vstack([nmid, np.ones_like(nmid)]).T / emid[:, None]
cov = np.linalg.inv(A.T @ A)
P_lin, T0_lin = cov @ A.T @ (tmid / emid)
chi2r = np.sum(((tmid - T0_lin - nmid * P_lin) / emid) ** 2) / (len(nmid) - 2)
P_err = np.sqrt(cov[0, 0] * max(chi2r, 1.0))
T0_err = np.sqrt(cov[1, 1] * max(chi2r, 1.0))

# 4. compare
ph = (t - T0_lin + 0.5 * P_lin) % P_lin - 0.5 * P_lin
core = np.abs(ph) < 0.25 * dur
oot = (np.abs(ph) > 0.75 * dur) & (np.abs(ph) < 2.0 * dur)
depth_core = np.median(y[oot]) - np.median(y[core])
n_pred = round((T0_lin - T0_PUB) / P_PUB)
oc = (T0_lin - (T0_PUB + n_pred * P_PUB)) * 86400
print(f"transits timed: {len(nmid)}, reduced chi2 of linear ephemeris {chi2r:.2f}")
print(f"BLS refined      P = {P:.7f} d, duration {dur*24:.2f} h, box depth {depth*1e6:.0f} ppm")
print(f"linear ephemeris P = {P_lin:.7f} +/- {P_err:.7f} d")
print(f"                 T0 = BTJD {T0_lin:.6f} +/- {T0_err:.6f}")
print(f"published        P = {P_PUB:.7f} +/- {P_PUB_ERR:.7f} d")
print(f"difference BLS - published = {P-P_PUB:+.2e} d; timing - published = {P_lin-P_PUB:+.2e} d ({(P_lin-P_PUB)/np.hypot(P_err,P_PUB_ERR):+.2f} sigma)")
print(f"mid-transit offset from published ephemeris: {oc:+.1f} s")
print(f"mid-transit depth (median, central half) = {depth_core*1e6:.0f} ppm; published area ratio (Rp/Rs)^2 = {DEPTH_PUB*1e6:.0f} ppm")

other = np.abs(ph) > 0.75 * dur
nb = 200
pe = np.linspace(-0.5, 0.5, nb + 1)
phase = ph / P_lin
binned = np.array([np.median(y[(phase >= a) & (phase < b)]) for a, b in zip(pe[:-1], pe[1:])])
pc = 0.5 * (pe[1:] + pe[:-1])
deepest_oot = (1 - binned[np.abs(pc) * P_lin > 0.75 * dur]).max()
print(f"deepest phase bin outside transit: {deepest_oot*1e6:.0f} ppm below unity")

ok_p = abs(P - P_PUB) < 0.001 and abs(P_lin - P_PUB) < 0.001
ok_d = 0.007 < depth_core < 0.013 and deepest_oot < 0.2 * depth_core
print("PASS period within 0.001 d:", ok_p)
print("PASS single transit about one percent deep:", ok_d)

# Circular approximation using published shape parameters; the paper fixes e=0.0091, w=269 deg.
import batman
from scipy.optimize import least_squares

def transit(times, per, t0, rp, a, inc):
    m = batman.TransitParams()
    m.t0, m.per, m.rp, m.a, m.inc = t0, per, rp, a, inc
    m.ecc, m.w = 0.0, 90.0
    m.u, m.limb_dark = [0.2192, 0.3127], "quadratic"   # fixed, as in the paper
    return batman.TransitModel(m, times, supersample_factor=7, exp_time=120 / 86400).light_curve(m)

near = np.abs(ph) < 1.5 * dur
sol = least_squares(lambda q: (y[near] / q[5] - transit(t[near], *q[:5])) / (dy[near] / q[5]),
                    x0=[P_lin, T0_lin, 0.1, 3.5, 85.0, 1.0],
                    x_scale=[1e-6, 1e-4, 1e-3, 0.05, 0.3, 1e-4], diff_step=1e-8)
chi2r_fit = np.sum(sol.fun**2) / (sol.fun.size - sol.x.size)
sig = np.sqrt(np.diag(np.linalg.inv(sol.jac.T @ sol.jac)) * chi2r_fit)
P_fit, T0_fit, rp_fit, a_fit, i_fit = sol.x[:5]
inc_pub, a_pub, rp_pub = 84.88, 3.562, 0.09716
central_pub = 1 - transit(np.array([T0_lin]), P_lin, T0_lin, rp_pub, a_pub, inc_pub)[0]
print(f"batman fit       P = {P_fit:.7f} +/- {sig[0]:.7f} d, T0 = BTJD {T0_fit:.6f} +/- {sig[1]:.6f}")
print(f"                 Rp/Rs = {rp_fit:.5f} +/- {sig[2]:.5f} (published {rp_pub}), a/Rs = {a_fit:.3f} +/- {sig[3]:.3f} (published {a_pub}), i = {i_fit:.2f} +/- {sig[4]:.2f} (published {inc_pub})")
print(f"                 (Rp/Rs)^2 = {rp_fit**2*1e6:.0f} ppm (published {DEPTH_PUB*1e6:.0f} ppm), reduced chi2 {chi2r_fit:.2f}")
print(f"central depth of circular approximation using published shape parameters: {central_pub*1e6:.0f} ppm; measured {depth_core*1e6:.0f} ppm (median of central half)")
oc_fit = (T0_fit - (T0_PUB + round((T0_fit - T0_PUB) / P_PUB) * P_PUB)) * 86400
print(f"mid-transit offset of batman fit from published ephemeris: {oc_fit:+.1f} s")

# figure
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
x = ph * 24
win = np.abs(x) < 3.2
be = np.linspace(-3.2, 3.2, 81)
bc = 0.5 * (be[1:] + be[:-1])
bm = np.array([np.mean(y[(x >= a) & (x < b)]) for a, b in zip(be[:-1], be[1:])])
fig, ax = plt.subplots()
ax.plot(x[win], (y[win] - 1) * 100, ".", ms=1.8, color=GREY, alpha=0.45, label="TESS 120 s cadences")
ax.plot(bc, (bm - 1) * 100, "o", ms=5, color=NAVY, label="binned, folded at the computed period")
xm = np.linspace(-3.2, 3.2, 1200)
ax.plot(xm, (sol.x[5] * transit(T0_lin + xm / 24, P_lin, T0_lin, rp_pub, a_pub, inc_pub) - 1) * 100,
        color=GOLD, lw=2.0, label="circular approximation, published shape parameters")
ax.set_xlim(-3.2, 3.2)
ax.set_ylim(-1.45, 0.62)
ax.set_xlabel("hours from mid-transit")
ax.set_ylabel("flux change (percent)")
ax.set_title("WASP-18 b, TESS sector 2, folded transit")
ax.legend(loc="upper right", frameon=False, fontsize=11)
ax.text(0.015, 0.98, f"computed P = {P_lin:.7f} $\\pm$ {P_err:.7f} d\npublished P = {P_PUB:.7f} $\\pm$ {P_PUB_ERR:.7f} d",
        transform=ax.transAxes, va="top", fontsize=11, color=NAVY)
fig.tight_layout()
fig.savefig(OUT / "astronomy-exoplanets.png")
print(f"recorded-file read {t_download - T_START:.1f} s, total script {time.time() - T_START:.1f} s")

```

Output as printed:

```text
uv-cache/environments-v2/period-22429f405aae74f9/lib/python3.12/site-packages/lightkurve/prf/__init__.py:7: UserWarning: Warning: the tpfmodel submodule is not available without oktopus installed, which requires a current version of autograd. See #1452 for details.
recorded FITS SHA-256 9e83d10406a7ee0274409cd19f39857abbadfbe907e0a1f033d18c00136b0c7b
file: tess2018234235059-s0002-0000000100100827-0121-s_lc.fits TICID 100100827 SECTOR 2
time format: btjd tdb
cadences used: 18299, baseline 27.406 d, window 1501 cadences (2.08 d)
coarse BLS: 337989 frequencies, best P = 0.941374 d
peak S/N at 0.5P: 479.4  (at P: 689.1)
peak S/N at 2.0P: 487.7  (at P: 689.1)
transits timed: 27, reduced chi2 of linear ephemeris 1.06
BLS refined      P = 0.9414425 d, duration 1.94 h, box depth 9954 ppm
linear ephemeris P = 0.9414578 +/- 0.0000037 d
                 T0 = BTJD 1354.457794 +/- 0.000061
published        P = 0.9414526 +/- 0.0000016 d
difference BLS - published = -1.01e-05 d; timing - published = +5.21e-06 d (+1.29 sigma)
mid-transit offset from published ephemeris: -11.4 s
mid-transit depth (median, central half) = 10734 ppm; published area ratio (Rp/Rs)^2 = 9439 ppm
deepest phase bin outside transit: 470 ppm below unity
PASS period within 0.001 d: True
PASS single transit about one percent deep: True
batman fit       P = 0.9414592 +/- 0.0000038 d, T0 = BTJD 1354.457756 +/- 0.000061
                 Rp/Rs = 0.09787 +/- 0.00016 (published 0.09716), a/Rs = 3.454 +/- 0.027 (published 3.562), i = 83.70 +/- 0.37 (published 84.88)
                 (Rp/Rs)^2 = 9579 ppm (published 9439 ppm), reduced chi2 1.10
central depth of circular approximation using published shape parameters: 10651 ppm; measured 10734 ppm (median of central half)
mid-transit offset of batman fit from published ephemeris: -14.6 s
recorded-file read 0.1 s, total script 26.1 s
```

The regenerated figure was inspected and replaces the page's previous PNG: 1200 by 672 pixels, 133291 bytes, saved without `bbox_inches`. Its data come from this rerun of the recorded inputs.

## Timing interpretation

### 2026-12-04 rework

The original cold-run timing file was recovered and read in this session:

```text
date Fri Dec  4 01:34:04 PST 2026
exit 0
wall_seconds 355
load_before  1:28  up 59 mins, 2 users, load averages: 78.70 53.86 44.46
load_after  1:34  up  1:05, 2 users, load averages: 39.64 40.80 41.07
uv 0.13.1 (62faed335 2026-10-13 aarch64-apple-darwin)
```

The 355 s wall measurement covers environment construction plus the first result, starting with an empty run folder, an empty uv cache and no managed Python in that folder. The internal script timers printed earlier cover only the scripts, so they are shorter. The page displays ceil(355/60) = 6 whole minutes. This is the original cold timing, not the later warm probe or plot rerun; no new cold time is claimed.

The original runner saved its locked scripts and package logs. From each cold bench it invoked `uv run --locked --script work/first-light/period.py` with `UV_PYTHON_PREFERENCE=only-managed`, `UV_CACHE_DIR=uv-cache`, `UV_PYTHON_INSTALL_DIR=uv-python`, `TMPDIR=tmp`, `MPLCONFIGDIR=cache/mpl`, `XDG_CACHE_HOME=cache`, and `XDG_CONFIG_HOME=cache/config` (absolute resolutions of these relative paths). It precreated the Lightkurve and Astropy cache/config package directories and used an isolated `home/` directory. These settings are recovered provenance, not a claim that the review had verified them earlier. The original lock is retained with the local run; it is not embedded in this public receipt.
