# Stars and the Milky Way: the distance to the Pleiades, receipt

Run on 2026-12-04, macOS 26.2 arm64, uv 0.13.1, Python 3.12.15, from an empty bench folder with an empty uv cache and no installed Python. Verdict: **pass**, both criteria.

## Published results

- Melis C. et al. 2014, "A VLBI Resolution of the Pleiades Distance Controversy", Science 345, 1029, https://doi.org/10.1126/science.1256101 (preprint opened: https://arxiv.org/abs/1408.6544). VLBI distance 136.2 ± 1.2 pc. The same abstract quotes the Hipparcos distance as 120.2 ± 1.5 pc.
- Hunt E. L. and Reffert S. 2023, A&A 673, A114, https://arxiv.org/abs/2303.13424, catalogue `J/A+A/673/A114/clusters` on VizieR, row `Melotte_22`: mean parallax 7.3783 mas, proper motion 19.96, −45.46 mas/yr, N = 1721, `dist50` 134.84 pc.
- Zero point: Lindegren L. et al. 2021, A&A 649, A4, https://arxiv.org/abs/2012.01742, through the `gaiadr3-zeropoint` package, https://gitlab.com/icc-ub/public/gaiadr3_zeropoint.

## What was run, and how it differs

One anonymous synchronous TAP query of Gaia DR3 within 5 degrees of the cluster (parallax 5.5 to 10 mas, RUWE < 1.4, G < 18). Membership is a simple iterated clip in proper motion and parallax around the densest proper-motion cell, not the HDBSCAN membership of Hunt and Reffert. The distance is the inverse of the inverse-variance weighted mean of zero-point corrected parallaxes, with a 0.01 mas floor assumed for spatially correlated errors. Melis et al. measured a few member systems by radio interferometry; this is a mean over about a thousand Gaia members, so the two are not the same sample.

## Pass criteria, written into the script before its first run

1. The zero-point corrected distance lies within 2.4 pc (two sigma) of 136.2 pc.
2. The uncorrected mean parallax agrees with the Hunt and Reffert value within 0.05 mas.

## Result

| Quantity | Computed | Published |
| --- | --- | --- |
| Distance, zero point applied | 135.0 ± 0.2 pc | 136.2 ± 1.2 pc (VLBI) |
| Distance, no zero point | 135.66 pc | |
| Mean parallax, no zero point | 7.3715 mas | 7.3783 mas (Hunt and Reffert) |
| Mean proper motion | 19.97, −45.40 mas/yr | 19.96, −45.46 mas/yr |
| Members | 1050 (974 with a zero point) | 1721 (a different method) |

Criterion 1: −1.21 pc, 1.00 combined sigma, pass. Criterion 2: −0.0068 mas, pass. Three clip widths give uncorrected means of 7.3686, 7.3713 and 7.3606 mas.

The ±0.2 pc is a formal propagated error under the script's assumed 0.01 mas floor, not a measured total uncertainty on the cluster distance. The recorded output below identifies `vizier.cfa.harvard.edu` as the mirror that answered after Strasbourg failed.

The 76 members without a zero point are 5 brighter than G = 6 and 71 six-parameter solutions; a separate check showed the pseudocolours of the latter fall outside the 1.24 to 1.72 range the zero-point function covers. They are left out of both means.

## How to rerun

From an empty bench, save the corrected script under "First-result rerun and cache containment" as `work/first-light/stars.py` and the full `rework_run.py` under "Bench probe" at the bench root. The original script below is retained as historical evidence. Use the runner to set the contained caches before uv starts:

```sh
python3 rework_run.py first-result work/first-light/stars.py .
```

The header pins the direct packages and cuts off newer releases of the ones underneath. The data goes to `data/stars/`, the figure to `work/first-light/`.

## Script

```python
# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = [
#     "numpy==2.3.5",
#     "pandas==2.3.3",
#     "astropy==8.0.3",
#     "astroquery==0.4.12",
#     "gaiadr3-zeropoint==0.1.0",
#     "matplotlib==3.11.2",
#     "requests==2.34.2",
# ]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
"""First light, stars: the distance to the Pleiades from Gaia DR3.

Run from the bench root:  uv run --script work/first-light/stars.py

Pass criterion, fixed before the first run:
  1. the zero-point corrected Gaia DR3 distance lies within 2 sigma of the VLBI
     distance of Melis et al. 2014, 136.2 +/- 1.2 pc, i.e. within 2.4 pc;
  2. the uncorrected mean parallax agrees with Hunt & Reffert 2023
     (VizieR J/A+A/673/A114, Melotte_22) to within 0.05 mas.
"""
import io
from pathlib import Path

import numpy as np
import requests
import matplotlib

matplotlib.use("Agg")
import matplotlib as mpl
import matplotlib.pyplot as plt
from astropy.table import Table
from astroquery.vizier import Vizier
from zero_point import zpt

VLBI_D, VLBI_E = 136.2, 1.2      # Melis et al. 2014, Science 345, 1029 (arXiv:1408.6544)
HIP_D, HIP_E = 120.2, 1.5        # Hipparcos distance as quoted in the same abstract

data = Path("data/stars")
data.mkdir(parents=True, exist_ok=True)
cache = data / "pleiades_gaiadr3.ecsv"

QUERY = """
SELECT source_id, ra, dec, parallax, parallax_error, pmra, pmra_error,
       pmdec, pmdec_error, ruwe, phot_g_mean_mag, bp_rp,
       nu_eff_used_in_astrometry, pseudocolour, ecl_lat,
       astrometric_params_solved
FROM gaiadr3.gaia_source
WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 56.75, 24.12, 5.0))
  AND parallax BETWEEN 5.5 AND 10.0
  AND pmra BETWEEN 5 AND 35
  AND pmdec BETWEEN -60 AND -30
  AND ruwe < 1.4
  AND phot_g_mean_mag < 18
"""

if cache.exists():
    t = Table.read(cache)
else:
    # One anonymous synchronous TAP request; the result is well under the sync row limit.
    response = requests.get("https://gea.esac.esa.int/tap-server/tap/sync",
                            params={"REQUEST": "doQuery", "LANG": "ADQL",
                                    "FORMAT": "votable", "QUERY": QUERY}, timeout=300)
    response.raise_for_status()
    t = Table.read(io.BytesIO(response.content), format="votable")
    t.write(cache, overwrite=True)
print(f"Gaia DR3 rows in the wide box: {len(t)}")

plx = np.asarray(t["parallax"], float)
pmra = np.asarray(t["pmra"], float)
pmdec = np.asarray(t["pmdec"], float)

# Membership: start at the densest cell in proper motion (no parallax prior),
# then iterate a clip in (pmra, pmdec, parallax). The clip widths are physical:
# 3.5 mas/yr in proper motion and 0.7 mas in parallax (about 13 pc at 135 pc).
H, xe, ye = np.histogram2d(pmra, pmdec, bins=60, range=[[5, 35], [-60, -30]])
i, j = np.unravel_index(H.argmax(), H.shape)
c_ra, c_dec = 0.5 * (xe[i] + xe[i + 1]), 0.5 * (ye[j] + ye[j + 1])
near = np.hypot(pmra - c_ra, pmdec - c_dec) < 2.0
c_plx = np.median(plx[near])


def clip(c_ra, c_dec, c_plx, r_pm=3.5, r_plx=0.7):
    for _ in range(50):
        m = (np.hypot(pmra - c_ra, pmdec - c_dec) < r_pm) & (np.abs(plx - c_plx) < r_plx)
        new = np.median(pmra[m]), np.median(pmdec[m]), np.median(plx[m])
        if np.allclose(new, (c_ra, c_dec, c_plx), atol=1e-5):
            break
        c_ra, c_dec, c_plx = new
    return m


member = clip(c_ra, c_dec, c_plx)
m = t[member]
print(f"members: {len(m)}")

# Lindegren et al. 2021 parallax zero point (five- and six-parameter solutions).
zpt.load_tables()
solved = np.asarray(m["astrometric_params_solved"], int)
nu = np.ma.filled(np.ma.asarray(m["nu_eff_used_in_astrometry"], float), np.nan)
pc = np.ma.filled(np.ma.asarray(m["pseudocolour"], float), np.nan)
z = zpt.get_zpt(
    np.asarray(m["phot_g_mean_mag"], float), nu, pc,
    np.asarray(m["ecl_lat"], float), solved, _warnings=False,
)
ok = np.isfinite(z)
w = 1.0 / np.asarray(m["parallax_error"], float)[ok] ** 2
raw = np.asarray(m["parallax"], float)[ok]
corr = raw - z[ok]


def wmean(x):
    return np.sum(w * x) / np.sum(w)


plx_raw, plx_cor = wmean(raw), wmean(corr)
d_raw, d_cor = 1000 / plx_raw, 1000 / plx_cor
formal = np.sqrt(1 / w.sum())
# Spatially correlated Gaia parallax errors do not average down. 0.01 mas is
# adopted here as a conservative floor on the cluster mean.
sys_floor = 0.01
d_err = 1000 / plx_cor**2 * np.hypot(formal, sys_floor)
pm = (wmean(np.asarray(m["pmra"], float)[ok]), wmean(np.asarray(m["pmdec"], float)[ok]))

no_z = ~ok
print(f"stars with a zero point: {ok.sum()}  (without one, and left out of both means: {no_z.sum()}, "
      f"of which G < 6: {(np.asarray(m['phot_g_mean_mag'], float)[no_z] < 6).sum()}, "
      f"six-parameter solutions: {(solved[no_z] == 95).sum()})")
print(f"median zero point: {np.median(z[ok]) * 1000:.1f} microarcsec")
print(f"weighted mean parallax, uncorrected: {plx_raw:.4f} mas  -> {d_raw:.2f} pc")
print(f"weighted mean parallax, corrected:   {plx_cor:.4f} mas  -> {d_cor:.2f} pc")
print(f"formal error on the mean: {formal:.5f} mas; adopted floor {sys_floor} mas")
print(f"distance: {d_cor:.1f} +/- {d_err:.1f} pc")
print(f"median parallax, uncorrected: {np.median(raw):.4f} mas")
print(f"weighted mean proper motion: {pm[0]:.2f}, {pm[1]:.2f} mas/yr")

# Sensitivity of the answer to the clip widths.
for r_pm, r_plx in [(2.5, 0.5), (3.5, 0.7), (5.0, 1.0)]:
    mm = clip(c_ra, c_dec, c_plx, r_pm, r_plx)
    ww = 1 / np.asarray(t["parallax_error"], float)[mm] ** 2
    print(f"clip {r_pm} mas/yr, {r_plx} mas: N={mm.sum()}  uncorrected mean "
          f"{np.sum(ww * plx[mm]) / ww.sum():.4f} mas")

for server in ("vizier.cds.unistra.fr", "vizier.cfa.harvard.edu"):
    try:
        v = Vizier(columns=["**"], row_limit=5, vizier_server=server, timeout=60)
        cat = v.query_constraints(catalog="J/A+A/673/A114/clusters", Name="Melotte_22",
                                  cache=False)[0]
        break
    except Exception as err:  # a mirror that is down answers with a non-table page
        print(f"{server} did not answer with the table ({type(err).__name__})")
else:
    raise SystemExit("no VizieR mirror answered")
hr_plx, hr_pmra, hr_pmdec = float(cat["Plx"][0]), float(cat["pmRA"][0]), float(cat["pmDE"][0])
print(f"Hunt & Reffert 2023 Melotte_22 ({server}): parallax {hr_plx:.4f} mas, "
      f"pm {hr_pmra:.2f}, {hr_pmdec:.2f} mas/yr, N={int(cat['N'][0])}, "
      f"dist50 {float(cat['dist50'][0]):.2f} pc")

c1 = abs(d_cor - VLBI_D) <= 2 * VLBI_E
c2 = abs(plx_raw - hr_plx) <= 0.05
print(f"VLBI:      {VLBI_D} +/- {VLBI_E} pc; difference {d_cor - VLBI_D:+.2f} pc "
      f"({(d_cor - VLBI_D) / np.hypot(VLBI_E, d_err):+.2f} combined sigma)")
print(f"Hipparcos: {HIP_D} +/- {HIP_E} pc; difference {d_cor - HIP_D:+.2f} pc")
print(f"parallax minus Hunt & Reffert: {plx_raw - hr_plx:+.4f} mas")
print("criterion 1 (VLBI within 2.4 pc):", "PASS" if c1 else "FAIL")
print("criterion 2 (catalogue within 0.05 mas):", "PASS" if c2 else "FAIL")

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

fig, (a, b) = plt.subplots(1, 2, gridspec_kw={"width_ratios": [1.45, 1]})
dist = 1000 / corr
a.hist(dist, bins=np.arange(115, 157, 1.0), color=GREY, label="members, 1/parallax")
a.axvspan(VLBI_D - VLBI_E, VLBI_D + VLBI_E, color=GOLD, alpha=0.28, lw=0)
a.axvline(VLBI_D, color=GOLD, lw=2.4, label=f"VLBI {VLBI_D} ± {VLBI_E} pc")
a.axvline(d_cor, color=NAVY, lw=2.0, label=f"this run {d_cor:.1f} ± {d_err:.1f} pc")
a.axvline(HIP_D, color=NAVY, lw=1.6, ls=":", label=f"Hipparcos {HIP_D} ± {HIP_E} pc")
a.set_xlabel("distance (pc)")
a.set_ylabel("stars per pc")
a.set_xlim(116, 176)
a.set_ylim(0, a.get_ylim()[1] * 1.15)
a.legend(frameon=False, fontsize=10.5, loc="upper right")

G = np.asarray(m["phot_g_mean_mag"], float)[ok]
col = np.ma.filled(np.ma.asarray(m["bp_rp"], float), np.nan)[ok]
b.scatter(col, G - 5 * np.log10(d_cor) + 5, s=6, color=NAVY, lw=0)
b.invert_yaxis()
b.set_xlabel("BP − RP (mag)")
b.set_ylabel("M_G (mag), at the mean distance")
b.set_title(f"{ok.sum()} members with a zero point", fontsize=12)

fig.suptitle("The Pleiades distance from Gaia DR3, beside VLBI and Hipparcos", fontsize=15)
fig.tight_layout()
fig.savefig("work/first-light/astronomy-stars.png")
print("saved work/first-light/astronomy-stars.png")
```

## Installed versions

```text
astropy==8.0.3
astropy-iers-data==0.2026.11.30.0.36.9
astroquery==0.4.12
beautifulsoup4==4.15.0
certifi==2026.11.20
charset-normalizer==3.5.3
contourpy==1.4.0
cycler==0.12.1
fonttools==4.69.1
gaiadr3-zeropoint==0.1.0
html5lib==1.1
idna==3.20
jaraco-classes==3.4.0
jaraco-context==6.1.2
jaraco-functools==4.6.0
keyring==25.7.0
kiwisolver==1.5.1
matplotlib==3.11.2
more-itertools==11.2.1
numpy==2.3.5
packaging==26.4
pandas==2.3.3
pillow==13.0.0
pyerfa==2.0.1.5
pyparsing==3.3.3
python-dateutil==4.0.0
pytz==2026.6
pyvo==1.10.0
pyyaml==6.0.4
requests==2.34.2
six==1.17.0
soupsieve==4.1.4
typing-extensions==4.16.0
tzdata==2026.6
urllib3==2.8.0
webencodings==0.6.1
```

## Output

```text
Gaia DR3 rows in the wide box: 1390
members: 1050
stars with a zero point: 974  (without one, and left out of both means: 76, of which G < 6: 5, six-parameter solutions: 71)
median zero point: -49.7 microarcsec
weighted mean parallax, uncorrected: 7.3715 mas  -> 135.66 pc
weighted mean parallax, corrected:   7.4081 mas  -> 134.99 pc
formal error on the mean: 0.00096 mas; adopted floor 0.01 mas
distance: 135.0 +/- 0.2 pc
median parallax, uncorrected: 7.3641 mas
weighted mean proper motion: 19.97, -45.40 mas/yr
clip 2.5 mas/yr, 0.5 mas: N=938  uncorrected mean 7.3686 mas
clip 3.5 mas/yr, 0.7 mas: N=1050  uncorrected mean 7.3713 mas
clip 5.0 mas/yr, 1.0 mas: N=1139  uncorrected mean 7.3606 mas
vizier.cds.unistra.fr did not answer with the table (HTTPError)
Hunt & Reffert 2023 Melotte_22 (vizier.cfa.harvard.edu): parallax 7.3783 mas, pm 19.96, -45.46 mas/yr, N=1721, dist50 134.84 pc
VLBI:      136.2 +/- 1.2 pc; difference -1.21 pc (-1.00 combined sigma)
Hipparcos: 120.2 +/- 1.5 pc; difference +14.79 pc
parallax minus Hunt & Reffert: -0.0068 mas
criterion 1 (VLBI within 2.4 pc): PASS
criterion 2 (catalogue within 0.05 mas): PASS
saved work/first-light/astronomy-stars.png
```

## Time and size

Started 2026-12-04T09:20:08Z. Environment, including the Python download: 8 s. Script, including data downloads: 75 s. Empty folder to result: **83 s**. Downloads: Python and the packages uv listed as over 1 MiB came to 52 MiB (smaller packages not counted); data kept in `data/` afterwards: 0.3 MB. Apparent size of the whole run folder, which counts uv's cloned files more than once: 457 MB. The machine was heavily loaded by other work during the run. An earlier cold run, with different figure code, took 68 s and printed the same numbers.

## What did not work

- The VizieR service at `vizier.cds.unistra.fr` returned an HTTP error for this query in the recorded run. The script then asks the Harvard mirror and prints which answered.
- `data_structure="INDIVIDUAL"` in `astroquery.gaia.Gaia.load_data` is refused by the Gaia server as deprecated.

## Bench checks behind the pack's menu

Run separately on the same day with `galpy` 1.12.2, `lightkurve` 2.6.0 and `astroquery` 0.4.12; they are availability checks, not results.

- `galpy`: an orbit at the Pleiades mean position and proper motion with an assumed radial velocity of 5.3 km/s, integrated for 1 Gyr in `MWPotential2014`, returned eccentricity 0.080.
- `lightkurve`: 18 Kepler long-cadence products found for KIC 2696955; its quick estimators gave νmax = 108.5 μHz and Δν = 8.730 μHz, against 106.77 ± 1.70 and 8.649 ± 0.018 in Yu et al. 2018 (VizieR `J/ApJS/236/42`).
- Not verified: downloading Gaia XP continuous spectra. `has_xp_continuous` is true for the test source, but the data server reset or never answered on repeated tries.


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

## First-result rerun and cache containment, 2026-12-04

Only the legend changed: it now calls ±0.2 pc a formal error under the assumed 0.01 mas floor. All scientific settings, values and criteria are unchanged. The regenerated figure replaces the page plot. The snapshot recorded one change to Vite's `resolve_cache.json`; it recorded no astronomy-cache changes. The snapshots alone cannot attribute that concurrent change. The original script and output above remain the historical record. The cache setup is the exact `rework_run.py` printed under Bench probe. Commands below are relative to the run root.

```sh
python3 rework_run.py stars work/first-light/rework-stars.py cold/stars-run2
```

The runner sets its working directory to `cold/stars-run2` and invokes:

```sh
uv run --managed-python --script work/first-light/rework-stars.py
```

Full rerun script:

```python
# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = [
#     "numpy==2.3.5",
#     "pandas==2.3.3",
#     "astropy==8.0.3",
#     "astroquery==0.4.12",
#     "gaiadr3-zeropoint==0.1.0",
#     "matplotlib==3.11.2",
#     "requests==2.34.2",
# ]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
"""First light, stars: the distance to the Pleiades from Gaia DR3.

Run from the bench root:  uv run --script work/first-light/stars.py

Pass criterion, fixed before the first run:
  1. the zero-point corrected Gaia DR3 distance lies within 2 sigma of the VLBI
     distance of Melis et al. 2014, 136.2 +/- 1.2 pc, i.e. within 2.4 pc;
  2. the uncorrected mean parallax agrees with Hunt & Reffert 2023
     (VizieR J/A+A/673/A114, Melotte_22) to within 0.05 mas.
"""
import io
from pathlib import Path

import numpy as np
import requests
import matplotlib

matplotlib.use("Agg")
import matplotlib as mpl
import matplotlib.pyplot as plt
from astropy.table import Table
from astroquery.vizier import Vizier
from zero_point import zpt

VLBI_D, VLBI_E = 136.2, 1.2      # Melis et al. 2014, Science 345, 1029 (arXiv:1408.6544)
HIP_D, HIP_E = 120.2, 1.5        # Hipparcos distance as quoted in the same abstract

data = Path("data/stars")
data.mkdir(parents=True, exist_ok=True)
cache = data / "pleiades_gaiadr3.ecsv"

QUERY = """
SELECT source_id, ra, dec, parallax, parallax_error, pmra, pmra_error,
       pmdec, pmdec_error, ruwe, phot_g_mean_mag, bp_rp,
       nu_eff_used_in_astrometry, pseudocolour, ecl_lat,
       astrometric_params_solved
FROM gaiadr3.gaia_source
WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 56.75, 24.12, 5.0))
  AND parallax BETWEEN 5.5 AND 10.0
  AND pmra BETWEEN 5 AND 35
  AND pmdec BETWEEN -60 AND -30
  AND ruwe < 1.4
  AND phot_g_mean_mag < 18
"""

if cache.exists():
    t = Table.read(cache)
else:
    # One anonymous synchronous TAP request; the result is well under the sync row limit.
    response = requests.get("https://gea.esac.esa.int/tap-server/tap/sync",
                            params={"REQUEST": "doQuery", "LANG": "ADQL",
                                    "FORMAT": "votable", "QUERY": QUERY}, timeout=300)
    response.raise_for_status()
    t = Table.read(io.BytesIO(response.content), format="votable")
    t.write(cache, overwrite=True)
print(f"Gaia DR3 rows in the wide box: {len(t)}")

plx = np.asarray(t["parallax"], float)
pmra = np.asarray(t["pmra"], float)
pmdec = np.asarray(t["pmdec"], float)

# Membership: start at the densest cell in proper motion (no parallax prior),
# then iterate a clip in (pmra, pmdec, parallax). The clip widths are physical:
# 3.5 mas/yr in proper motion and 0.7 mas in parallax (about 13 pc at 135 pc).
H, xe, ye = np.histogram2d(pmra, pmdec, bins=60, range=[[5, 35], [-60, -30]])
i, j = np.unravel_index(H.argmax(), H.shape)
c_ra, c_dec = 0.5 * (xe[i] + xe[i + 1]), 0.5 * (ye[j] + ye[j + 1])
near = np.hypot(pmra - c_ra, pmdec - c_dec) < 2.0
c_plx = np.median(plx[near])


def clip(c_ra, c_dec, c_plx, r_pm=3.5, r_plx=0.7):
    for _ in range(50):
        m = (np.hypot(pmra - c_ra, pmdec - c_dec) < r_pm) & (np.abs(plx - c_plx) < r_plx)
        new = np.median(pmra[m]), np.median(pmdec[m]), np.median(plx[m])
        if np.allclose(new, (c_ra, c_dec, c_plx), atol=1e-5):
            break
        c_ra, c_dec, c_plx = new
    return m


member = clip(c_ra, c_dec, c_plx)
m = t[member]
print(f"members: {len(m)}")

# Lindegren et al. 2021 parallax zero point (five- and six-parameter solutions).
zpt.load_tables()
solved = np.asarray(m["astrometric_params_solved"], int)
nu = np.ma.filled(np.ma.asarray(m["nu_eff_used_in_astrometry"], float), np.nan)
pc = np.ma.filled(np.ma.asarray(m["pseudocolour"], float), np.nan)
z = zpt.get_zpt(
    np.asarray(m["phot_g_mean_mag"], float), nu, pc,
    np.asarray(m["ecl_lat"], float), solved, _warnings=False,
)
ok = np.isfinite(z)
w = 1.0 / np.asarray(m["parallax_error"], float)[ok] ** 2
raw = np.asarray(m["parallax"], float)[ok]
corr = raw - z[ok]


def wmean(x):
    return np.sum(w * x) / np.sum(w)


plx_raw, plx_cor = wmean(raw), wmean(corr)
d_raw, d_cor = 1000 / plx_raw, 1000 / plx_cor
formal = np.sqrt(1 / w.sum())
# Spatially correlated Gaia parallax errors do not average down. 0.01 mas is
# adopted here as a conservative floor on the cluster mean.
sys_floor = 0.01
d_err = 1000 / plx_cor**2 * np.hypot(formal, sys_floor)
pm = (wmean(np.asarray(m["pmra"], float)[ok]), wmean(np.asarray(m["pmdec"], float)[ok]))

no_z = ~ok
print(f"stars with a zero point: {ok.sum()}  (without one, and left out of both means: {no_z.sum()}, "
      f"of which G < 6: {(np.asarray(m['phot_g_mean_mag'], float)[no_z] < 6).sum()}, "
      f"six-parameter solutions: {(solved[no_z] == 95).sum()})")
print(f"median zero point: {np.median(z[ok]) * 1000:.1f} microarcsec")
print(f"weighted mean parallax, uncorrected: {plx_raw:.4f} mas  -> {d_raw:.2f} pc")
print(f"weighted mean parallax, corrected:   {plx_cor:.4f} mas  -> {d_cor:.2f} pc")
print(f"formal error on the mean: {formal:.5f} mas; adopted floor {sys_floor} mas")
print(f"distance: {d_cor:.1f} +/- {d_err:.1f} pc")
print(f"median parallax, uncorrected: {np.median(raw):.4f} mas")
print(f"weighted mean proper motion: {pm[0]:.2f}, {pm[1]:.2f} mas/yr")

# Sensitivity of the answer to the clip widths.
for r_pm, r_plx in [(2.5, 0.5), (3.5, 0.7), (5.0, 1.0)]:
    mm = clip(c_ra, c_dec, c_plx, r_pm, r_plx)
    ww = 1 / np.asarray(t["parallax_error"], float)[mm] ** 2
    print(f"clip {r_pm} mas/yr, {r_plx} mas: N={mm.sum()}  uncorrected mean "
          f"{np.sum(ww * plx[mm]) / ww.sum():.4f} mas")

for server in ("vizier.cds.unistra.fr", "vizier.cfa.harvard.edu"):
    try:
        v = Vizier(columns=["**"], row_limit=5, vizier_server=server, timeout=60)
        cat = v.query_constraints(catalog="J/A+A/673/A114/clusters", Name="Melotte_22",
                                  cache=False)[0]
        break
    except Exception as err:  # a mirror that is down answers with a non-table page
        print(f"{server} did not answer with the table ({type(err).__name__})")
else:
    raise SystemExit("no VizieR mirror answered")
hr_plx, hr_pmra, hr_pmdec = float(cat["Plx"][0]), float(cat["pmRA"][0]), float(cat["pmDE"][0])
print(f"Hunt & Reffert 2023 Melotte_22 ({server}): parallax {hr_plx:.4f} mas, "
      f"pm {hr_pmra:.2f}, {hr_pmdec:.2f} mas/yr, N={int(cat['N'][0])}, "
      f"dist50 {float(cat['dist50'][0]):.2f} pc")

c1 = abs(d_cor - VLBI_D) <= 2 * VLBI_E
c2 = abs(plx_raw - hr_plx) <= 0.05
print(f"VLBI:      {VLBI_D} +/- {VLBI_E} pc; difference {d_cor - VLBI_D:+.2f} pc "
      f"({(d_cor - VLBI_D) / np.hypot(VLBI_E, d_err):+.2f} combined sigma)")
print(f"Hipparcos: {HIP_D} +/- {HIP_E} pc; difference {d_cor - HIP_D:+.2f} pc")
print(f"parallax minus Hunt & Reffert: {plx_raw - hr_plx:+.4f} mas")
print("criterion 1 (VLBI within 2.4 pc):", "PASS" if c1 else "FAIL")
print("criterion 2 (catalogue within 0.05 mas):", "PASS" if c2 else "FAIL")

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

fig, (a, b) = plt.subplots(1, 2, gridspec_kw={"width_ratios": [1.45, 1]})
dist = 1000 / corr
a.hist(dist, bins=np.arange(115, 157, 1.0), color=GREY, label="members, 1/parallax")
a.axvspan(VLBI_D - VLBI_E, VLBI_D + VLBI_E, color=GOLD, alpha=0.28, lw=0)
a.axvline(VLBI_D, color=GOLD, lw=2.4, label=f"VLBI {VLBI_D} ± {VLBI_E} pc")
a.axvline(d_cor, color=NAVY, lw=2.0, label=f"this run {d_cor:.1f} ± {d_err:.1f} pc\nformal; assumed 0.01 mas floor")
a.axvline(HIP_D, color=NAVY, lw=1.6, ls=":", label=f"Hipparcos {HIP_D} ± {HIP_E} pc")
a.set_xlabel("distance (pc)")
a.set_ylabel("stars per pc")
a.set_xlim(116, 176)
a.set_ylim(0, a.get_ylim()[1] * 1.15)
a.legend(frameon=False, fontsize=10.5, loc="upper right")

G = np.asarray(m["phot_g_mean_mag"], float)[ok]
col = np.ma.filled(np.ma.asarray(m["bp_rp"], float), np.nan)[ok]
b.scatter(col, G - 5 * np.log10(d_cor) + 5, s=6, color=NAVY, lw=0)
b.invert_yaxis()
b.set_xlabel("BP − RP (mag)")
b.set_ylabel("M_G (mag), at the mean distance")
b.set_title(f"{ok.sum()} members with a zero point", fontsize=12)

fig.suptitle("The Pleiades distance from Gaia DR3, beside VLBI and Hipparcos", fontsize=15)
fig.tight_layout()
fig.savefig("work/first-light/astronomy-stars.png")
print("saved work/first-light/astronomy-stars.png")
```

Stdout:

```text
Gaia DR3 rows in the wide box: 1390
members: 1050
stars with a zero point: 974  (without one, and left out of both means: 76, of which G < 6: 5, six-parameter solutions: 71)
median zero point: -49.7 microarcsec
weighted mean parallax, uncorrected: 7.3715 mas  -> 135.66 pc
weighted mean parallax, corrected:   7.4081 mas  -> 134.99 pc
formal error on the mean: 0.00096 mas; adopted floor 0.01 mas
distance: 135.0 +/- 0.2 pc
median parallax, uncorrected: 7.3641 mas
weighted mean proper motion: 19.97, -45.40 mas/yr
clip 2.5 mas/yr, 0.5 mas: N=938  uncorrected mean 7.3686 mas
clip 3.5 mas/yr, 0.7 mas: N=1050  uncorrected mean 7.3713 mas
clip 5.0 mas/yr, 1.0 mas: N=1139  uncorrected mean 7.3606 mas
vizier.cds.unistra.fr did not answer with the table (HTTPError)
Hunt & Reffert 2023 Melotte_22 (vizier.cfa.harvard.edu): parallax 7.3783 mas, pm 19.96, -45.46 mas/yr, N=1721, dist50 134.84 pc
VLBI:      136.2 +/- 1.2 pc; difference -1.21 pc (-1.00 combined sigma)
Hipparcos: 120.2 +/- 1.5 pc; difference +14.79 pc
parallax minus Hunt & Reffert: -0.0068 mas
criterion 1 (VLBI within 2.4 pc): PASS
criterion 2 (catalogue within 0.05 mas): PASS
saved work/first-light/astronomy-stars.png
```

Stderr:

```text
Installed 36 packages in 504ms
```

Measured run summary (includes uv environment admission, not the home inventory time):

```json
{
  "date": "2026-12-04T10:53:36Z",
  "command": [
    "uv",
    "run",
    "--managed-python",
    "--script",
    "work/first-light/rework-stars.py"
  ],
  "seconds": 10.49,
  "exit_status": 0,
  "home_changes": {
    "~/.cache/vite-plus/resolve_cache.json": {
      "before": {
        "mtime_ns": 1796380577059181109,
        "size": 66267
      },
      "after": {
        "mtime_ns": 1796381582409023334,
        "size": 66522
      }
    }
  }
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

The complete before/after modification-time inventories (155551 entries before, 155551 after) are retained in `rework-2026-12-04/stars/home-before.json` and `home-after.json`. The summary above lists every detected difference. This is a bounded check of the named paths, not an audit of every home-directory write.

## Timing interpretation, 2026-12-04

The page's `minutes: 2` is the original empty-folder environment-build-plus-run measurement of 83 seconds, rounded up to a whole minute. The rework runs reuse retained data and the shared package cache; they do not replace that cold measurement.

## PARSEC link recheck, 2026-12-04

The requested single curl attempt succeeded (exit status 0); the link remains in Sources. Command:

```sh
curl -sL --max-time 30 https://stev.oapd.inaf.it/cgi-bin/cmd
```

Excerpt of the returned HTML:

```html
<html><head><title>CMD 3.9 input form</title>
```

The page describes a web interface for stellar isochrones and their derivatives. This verifies retrieval, not a downloaded model grid or an isochrone-fitting workflow.

## Cache-confirmation repeat, 2026-12-04

Because the preceding snapshot saw a Vite cache change, the identical corrected stars script and identical runner were run once more. No monitored home entry changed on this repeat. Its full before/after inventories are retained under `rework-2026-12-04/stars-cache-confirm/`. The scientific numbers and both criteria were unchanged.

```sh
python3 rework_run.py stars-cache-confirm work/first-light/rework-stars.py cold/stars-run2
```

The full script is identical to the rerun script printed above. Stdout:

```text
Gaia DR3 rows in the wide box: 1390
members: 1050
stars with a zero point: 974  (without one, and left out of both means: 76, of which G < 6: 5, six-parameter solutions: 71)
median zero point: -49.7 microarcsec
weighted mean parallax, uncorrected: 7.3715 mas  -> 135.66 pc
weighted mean parallax, corrected:   7.4081 mas  -> 134.99 pc
formal error on the mean: 0.00096 mas; adopted floor 0.01 mas
distance: 135.0 +/- 0.2 pc
median parallax, uncorrected: 7.3641 mas
weighted mean proper motion: 19.97, -45.40 mas/yr
clip 2.5 mas/yr, 0.5 mas: N=938  uncorrected mean 7.3686 mas
clip 3.5 mas/yr, 0.7 mas: N=1050  uncorrected mean 7.3713 mas
clip 5.0 mas/yr, 1.0 mas: N=1139  uncorrected mean 7.3606 mas
vizier.cds.unistra.fr did not answer with the table (HTTPError)
Hunt & Reffert 2023 Melotte_22 (vizier.cfa.harvard.edu): parallax 7.3783 mas, pm 19.96, -45.46 mas/yr, N=1721, dist50 134.84 pc
VLBI:      136.2 +/- 1.2 pc; difference -1.21 pc (-1.00 combined sigma)
Hipparcos: 120.2 +/- 1.5 pc; difference +14.79 pc
parallax minus Hunt & Reffert: -0.0068 mas
criterion 1 (VLBI within 2.4 pc): PASS
criterion 2 (catalogue within 0.05 mas): PASS
saved work/first-light/astronomy-stars.png
```

Run summary:

```json
{
  "date": "2026-12-04T10:59:00Z",
  "command": [
    "uv",
    "run",
    "--managed-python",
    "--script",
    "work/first-light/rework-stars.py"
  ],
  "seconds": 2.7,
  "exit_status": 0,
  "home_changes": {}
}
```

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
