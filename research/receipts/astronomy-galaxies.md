# Galaxies and extragalactic surveys: the SDSS mass-metallicity relation, receipt

Run on 2026-12-04, macOS 26.2 arm64, uv 0.13.1, Python 3.12.15, from an empty bench folder with an empty uv cache and no installed Python. Verdict: **pass**, both criteria.

## Published result

Kewley L. J. and Ellison S. L. 2008, "Metallicity Calibrations and the Mass-Metallicity Relation for Star-Forming Galaxies", ApJ 681, 1183, https://doi.org/10.1086/587500 (preprint opened: https://arxiv.org/abs/0801.1849). Table 2, PP04 O3N2 calibration, robust third-order fit: 12 + log(O/H) = 32.1488 − 8.51258 x + 0.976384 x² − 0.0359763 x³, x = log M*/M☉, rms residual 0.10 dex. Sample: 27,730 star-forming galaxies from SDSS DR4, of which they report 84 percent of the selected galaxies as star-forming.

Selection of star-forming galaxies: Kewley L. J. et al. 2006, MNRAS 372, 961, https://arxiv.org/abs/astro-ph/0605681, equations 1 to 3. Calibration: Pettini and Pagel 2004 O3N2, 12 + log(O/H) = 8.73 − 0.32 O3N2, as given in Kewley and Ellison.

## What was run, and how it differs

One SQL query to the SDSS DR18 SkyServer, using the MPA-JHU tables, with z < 0.1, a positive stellar mass, signal-to-noise of at least 8 in [O II], Hβ, [O III] 5007, Hα, [N II] 6584 and [S II], and a g-band fibre to Petrosian flux ratio above 0.2. Differences from the paper: DR18 measurements and the `lgm_tot_p50` total masses in place of the DR4 files and their masses; the sample is larger (39,059 after the cuts, 30,548 star-forming, 30,487 inside the calibration's range) and its star-forming fraction lower (78.2 percent). No extinction correction is applied to the O3N2 ratios, which use neighbouring lines. These differences are reported, not explained.

## Pass criteria, written into the script before its first run

1. In every 0.2 dex mass bin from log M = 8.6 to 11.0 holding at least 100 galaxies, the median 12 + log(O/H) is within 0.10 dex of the published curve.
2. The mean absolute offset over those bins is within 0.05 dex.

## Result

12 bins hold at least 100 galaxies. Largest offset 0.030 dex (criterion 1: pass). Mean absolute offset 0.010 dex (criterion 2: pass). Mean signed offset +0.009 dex. Scatter of individual galaxies about the published curve 0.101 dex, against a published rms residual of 0.10. The top bin, at 11.0, holds 55 galaxies and is not counted.

## How to rerun

From an empty bench, save the original script below as `work/first-light/galaxies.py` and the full `rework_run.py` under "Bench probe" at the bench root. Use that runner to set the contained caches before uv starts:

```sh
python3 rework_run.py first-result work/first-light/galaxies.py .
```

## Script

```python
# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = [
#     "numpy==2.3.5",
#     "pandas==2.3.3",
#     "matplotlib==3.11.2",
#     "requests==2.34.2",
# ]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
"""First light, galaxies: the SDSS mass-metallicity relation on the PP04 O3N2 scale.

Run from the bench root:  uv run --script work/first-light/galaxies.py

Published value: Kewley & Ellison 2008, ApJ 681, 1183 (arXiv:0801.1849), Table 2,
PP04 O3N2 robust third-order fit, rms residual 0.10 dex, SDSS DR4.

Pass criterion, fixed before the first run:
  1. in every 0.2 dex mass bin from log M = 8.6 to 11.0 holding at least 100
     galaxies, our median 12+log(O/H) is within 0.10 dex of the published curve;
  2. the mean absolute offset over those bins is within 0.05 dex.
"""
import io
from pathlib import Path

import numpy as np
import pandas as pd
import requests
import matplotlib

matplotlib.use("Agg")
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

KE08 = (32.1488, -8.51258, 0.976384, -0.0359763)   # a, b, c, d
URL = "https://skyserver.sdss.org/dr18/SkyServerWS/SearchTools/SqlSearch"
SN = 8

SQL = f"""
SELECT g.specObjID, g.z, l.h_alpha_flux, l.h_beta_flux, l.oiii_5007_flux,
       l.nii_6584_flux, l.sii_6717_flux, l.sii_6731_flux,
       l.oi_6300_flux, l.oi_6300_flux_err, e.lgm_tot_p50,
       p.fiberMag_g, p.petroMag_g
FROM galSpecInfo AS g
JOIN galSpecLine AS l ON l.specObjID = g.specObjID
JOIN galSpecExtra AS e ON e.specObjID = g.specObjID
JOIN SpecObj AS s ON s.specObjID = g.specObjID
JOIN PhotoObjAll AS p ON p.objID = s.bestObjID
WHERE g.targettype = 'GALAXY' AND g.z_warning = 0
  AND g.z > 0 AND g.z < 0.1
  AND e.lgm_tot_p50 > 0
  AND l.h_alpha_flux_err > 0 AND l.h_beta_flux_err > 0
  AND l.oiii_5007_flux_err > 0 AND l.nii_6584_flux_err > 0
  AND l.oii_3726_flux_err > 0 AND l.oii_3729_flux_err > 0
  AND l.sii_6717_flux_err > 0 AND l.sii_6731_flux_err > 0
  AND l.h_alpha_flux > {SN} * l.h_alpha_flux_err
  AND l.h_beta_flux > {SN} * l.h_beta_flux_err
  AND l.oiii_5007_flux > {SN} * l.oiii_5007_flux_err
  AND l.nii_6584_flux > {SN} * l.nii_6584_flux_err
  AND (l.oii_3726_flux + l.oii_3729_flux) > {SN} *
      SQRT(SQUARE(l.oii_3726_flux_err) + SQUARE(l.oii_3729_flux_err))
  AND (l.sii_6717_flux + l.sii_6731_flux) > {SN} *
      SQRT(SQUARE(l.sii_6717_flux_err) + SQUARE(l.sii_6731_flux_err))
  AND POWER(10.0, -0.4 * (p.fiberMag_g - p.petroMag_g)) > 0.2
"""

data = Path("data/galaxies")
data.mkdir(parents=True, exist_ok=True)
cache = data / "sdss_dr18_mpajhu_emission.csv"
if not cache.exists():
    r = requests.get(URL, params={"cmd": SQL, "format": "csv"}, timeout=600)
    r.raise_for_status()
    if not r.text.startswith("#Table1"):
        raise SystemExit(r.text[:2000])
    cache.write_text(r.text)
d = pd.read_csv(io.StringIO(cache.read_text()), comment="#")
print(f"galaxies passing S/N, redshift, covering-fraction and mass cuts: {len(d)}")

n2 = np.log10(d.nii_6584_flux / d.h_alpha_flux)
o3 = np.log10(d.oiii_5007_flux / d.h_beta_flux)
s2 = np.log10((d.sii_6717_flux + d.sii_6731_flux) / d.h_alpha_flux)
o1_ok = (d.oi_6300_flux_err > 0) & (d.oi_6300_flux > 3 * d.oi_6300_flux_err)
o1 = pd.Series(np.where(o1_ok, np.log10(d.oi_6300_flux.where(o1_ok, 1) / d.h_alpha_flux), np.nan))

# Star-forming selection, Kewley et al. 2006 (MNRAS 372, 961), equations 1 to 3.
sf = (n2 < 0.05) & (o3 < 0.61 / (n2 - 0.05) + 1.3)
sf &= (s2 < 0.32) & (o3 < 0.72 / (s2 - 0.32) + 1.30)
sf &= ~o1_ok | ((o1 < -0.59) & (o3 < 0.73 / (o1 + 0.59) + 1.33))
print(f"star-forming: {sf.sum()} ({sf.mean():.1%} of the S/N sample)")

# Pettini & Pagel 2004 O3N2. Both ratios use neighbouring lines, so reddening
# nearly cancels and no extinction correction is applied.
o3n2 = o3 - n2
oh = 8.73 - 0.32 * o3n2
use = sf & (o3n2 < 2.0)
logm, oh, z = d.lgm_tot_p50[use].to_numpy(), oh[use].to_numpy(), d.z[use].to_numpy()
print(f"inside the calibration's range (O3N2 < 2): {use.sum()}; median z = {np.median(z):.3f}")


def poly(x):
    a, b, c, e = KE08
    return a + b * x + c * x**2 + e * x**3


centres = np.arange(8.6, 11.01, 0.2)
rows = []
for c in centres:
    m = np.abs(logm - c) < 0.1
    if m.sum() == 0:
        continue
    rows.append((c, m.sum(), np.median(oh[m]), poly(c)))
tab = pd.DataFrame(rows, columns=["logM", "N", "median_OH", "KE08"])
tab["offset"] = tab.median_OH - tab.KE08
print(tab.to_string(index=False, float_format=lambda v: f"{v:.3f}"))

good = tab[tab.N >= 100]
worst = good.offset.abs().max()
mean_abs = good.offset.abs().mean()
res = oh - poly(logm)
inr = (logm >= 8.5) & (logm <= 11.1)
print(f"bins with N>=100: {len(good)}; largest offset {worst:.3f} dex; "
      f"mean |offset| {mean_abs:.3f} dex; mean signed offset {good.offset.mean():+.3f} dex")
print(f"rms of individual galaxies about the published curve: {res[inr].std():.3f} dex "
      f"(published rms residual about their fit: 0.10)")
own = np.polynomial.polynomial.polyfit(logm[inr], oh[inr], 3)
for x in (9.0, 10.0, 11.0):
    print(f"our least-squares cubic at logM={x}: {np.polynomial.polynomial.polyval(x, own):.3f}  "
          f"published: {poly(x):.3f}")
print("criterion 1 (every bin within 0.10 dex):", "PASS" if worst <= 0.10 else "FAIL")
print("criterion 2 (mean |offset| within 0.05 dex):", "PASS" if mean_abs <= 0.05 else "FAIL")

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
fig, ax = plt.subplots()
cmap = LinearSegmentedColormap.from_list("g", ["#e4e2de", "#6f7482"])
ax.hexbin(logm, oh, gridsize=(80, 50), extent=(8.3, 11.4, 8.15, 9.05), cmap=cmap,
          mincnt=3, bins="log", linewidths=0)
ax.plot([], [], "s", color=GREY, label=f"{use.sum():,} star-forming galaxies")
x = np.linspace(8.5, 11.1, 200)
ax.plot(x, poly(x), color=GOLD, lw=3, label="Kewley & Ellison 2008, Table 2 fit (SDSS DR4)")
ax.plot(good.logM, good.median_OH, "o", color=NAVY, ms=7, label="this run: medians, SDSS DR18 MPA-JHU")
ax.set_xlim(8.35, 11.35)
ax.set_ylim(8.15, 9.05)
ax.set_xlabel("log (M* / M☉)")
ax.set_ylabel("12 + log(O/H), PP04 O3N2")
ax.set_title("Mass-metallicity relation of SDSS star-forming galaxies")
ax.legend(frameon=False, fontsize=11, loc="upper left")
fig.tight_layout()
fig.savefig("work/first-light/astronomy-galaxies.png")
print("saved work/first-light/astronomy-galaxies.png")
```

## Installed versions

```text
certifi==2026.11.20
charset-normalizer==3.5.3
contourpy==1.4.0
cycler==0.12.1
fonttools==4.69.1
idna==3.20
kiwisolver==1.5.1
matplotlib==3.11.2
numpy==2.3.5
packaging==26.4
pandas==2.3.3
pillow==13.0.0
pyparsing==3.3.3
python-dateutil==4.0.0
pytz==2026.6
requests==2.34.2
tzdata==2026.6
urllib3==2.8.0
```

## Output

```text
galaxies passing S/N, redshift, covering-fraction and mass cuts: 39059
star-forming: 30548 (78.2% of the S/N sample)
inside the calibration's range (O3N2 < 2): 30487; median z = 0.065
  logM    N  median_OH  KE08  offset
 8.600  414      8.301 8.271   0.030
 8.800  879      8.356 8.332   0.023
 9.000 1527      8.413 8.396   0.017
 9.200 2165      8.466 8.460   0.006
 9.400 3193      8.530 8.522   0.007
 9.600 4503      8.586 8.582   0.004
 9.800 5327      8.642 8.637   0.005
10.000 5067      8.697 8.685   0.012
10.200 3803      8.730 8.725   0.005
10.400 2029      8.756 8.755   0.001
10.600  887      8.769 8.774  -0.004
10.800  295      8.778 8.779  -0.000
11.000   55      8.783 8.768   0.015
bins with N>=100: 12; largest offset 0.030 dex; mean |offset| 0.010 dex; mean signed offset +0.009 dex
rms of individual galaxies about the published curve: 0.101 dex (published rms residual about their fit: 0.10)
our least-squares cubic at logM=9.0: 8.410  published: 8.396
our least-squares cubic at logM=10.0: 8.681  published: 8.685
our least-squares cubic at logM=11.0: 8.739  published: 8.768
criterion 1 (every bin within 0.10 dex): PASS
criterion 2 (mean |offset| within 0.05 dex): PASS
saved work/first-light/astronomy-galaxies.png
```

## Time and size

Started 2026-12-04T09:21:41Z. Environment, including the Python download: 41 s. Script, including data downloads: 96 s. Empty folder to result: **137 s**. Downloads: Python and the packages uv listed as over 1 MiB came to 32 MiB (smaller packages not counted); data kept in `data/` afterwards: 5.0 MB. Apparent size of the whole run folder, which counts uv's cloned files more than once: 336 MB. The machine was heavily loaded by other work during the run.

## What did not work

- In an earlier shared environment, `sparclclient` pinned an old pandas and broke other packages. Give it its own environment.

## Bench checks behind the pack's menu

Run separately on the same day; availability checks, not results.

- `photutils` 3.1.1 on a 256 pixel Legacy Surveys DR10 r-band FITS cutout at RA 150.0, Dec 2.2: 57 sources segmented and catalogued.
- `astroquery.mast`: 115 public JWST image products listed for programme 1345 (CEERS).
- Astro Data Lab TAP: three rows returned from `desi_dr1.zpix` with `zwarn = 0`; the query took 183 s.
- `ls_dr10.tractor` on the same service answered a query in an earlier check.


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

The script, settings and criteria are unchanged from the recorded source. This rerun uses the retained input data and a shared uv package cache; its elapsed time is not a replacement for the original cold-run time. The original script and output above remain the historical record. The cache setup is the exact `rework_run.py` printed under Bench probe. Commands below are relative to the run root.

```sh
python3 rework_run.py galaxies work/first-light/rework-galaxies.py cold/galaxies-run1
```

The runner sets its working directory to `cold/galaxies-run1` and invokes:

```sh
uv run --managed-python --script work/first-light/rework-galaxies.py
```

Full rerun script:

```python
# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = [
#     "numpy==2.3.5",
#     "pandas==2.3.3",
#     "matplotlib==3.11.2",
#     "requests==2.34.2",
# ]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
"""First light, galaxies: the SDSS mass-metallicity relation on the PP04 O3N2 scale.

Run from the bench root:  uv run --script work/first-light/galaxies.py

Published value: Kewley & Ellison 2008, ApJ 681, 1183 (arXiv:0801.1849), Table 2,
PP04 O3N2 robust third-order fit, rms residual 0.10 dex, SDSS DR4.

Pass criterion, fixed before the first run:
  1. in every 0.2 dex mass bin from log M = 8.6 to 11.0 holding at least 100
     galaxies, our median 12+log(O/H) is within 0.10 dex of the published curve;
  2. the mean absolute offset over those bins is within 0.05 dex.
"""
import io
from pathlib import Path

import numpy as np
import pandas as pd
import requests
import matplotlib

matplotlib.use("Agg")
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

KE08 = (32.1488, -8.51258, 0.976384, -0.0359763)   # a, b, c, d
URL = "https://skyserver.sdss.org/dr18/SkyServerWS/SearchTools/SqlSearch"
SN = 8

SQL = f"""
SELECT g.specObjID, g.z, l.h_alpha_flux, l.h_beta_flux, l.oiii_5007_flux,
       l.nii_6584_flux, l.sii_6717_flux, l.sii_6731_flux,
       l.oi_6300_flux, l.oi_6300_flux_err, e.lgm_tot_p50,
       p.fiberMag_g, p.petroMag_g
FROM galSpecInfo AS g
JOIN galSpecLine AS l ON l.specObjID = g.specObjID
JOIN galSpecExtra AS e ON e.specObjID = g.specObjID
JOIN SpecObj AS s ON s.specObjID = g.specObjID
JOIN PhotoObjAll AS p ON p.objID = s.bestObjID
WHERE g.targettype = 'GALAXY' AND g.z_warning = 0
  AND g.z > 0 AND g.z < 0.1
  AND e.lgm_tot_p50 > 0
  AND l.h_alpha_flux_err > 0 AND l.h_beta_flux_err > 0
  AND l.oiii_5007_flux_err > 0 AND l.nii_6584_flux_err > 0
  AND l.oii_3726_flux_err > 0 AND l.oii_3729_flux_err > 0
  AND l.sii_6717_flux_err > 0 AND l.sii_6731_flux_err > 0
  AND l.h_alpha_flux > {SN} * l.h_alpha_flux_err
  AND l.h_beta_flux > {SN} * l.h_beta_flux_err
  AND l.oiii_5007_flux > {SN} * l.oiii_5007_flux_err
  AND l.nii_6584_flux > {SN} * l.nii_6584_flux_err
  AND (l.oii_3726_flux + l.oii_3729_flux) > {SN} *
      SQRT(SQUARE(l.oii_3726_flux_err) + SQUARE(l.oii_3729_flux_err))
  AND (l.sii_6717_flux + l.sii_6731_flux) > {SN} *
      SQRT(SQUARE(l.sii_6717_flux_err) + SQUARE(l.sii_6731_flux_err))
  AND POWER(10.0, -0.4 * (p.fiberMag_g - p.petroMag_g)) > 0.2
"""

data = Path("data/galaxies")
data.mkdir(parents=True, exist_ok=True)
cache = data / "sdss_dr18_mpajhu_emission.csv"
if not cache.exists():
    r = requests.get(URL, params={"cmd": SQL, "format": "csv"}, timeout=600)
    r.raise_for_status()
    if not r.text.startswith("#Table1"):
        raise SystemExit(r.text[:2000])
    cache.write_text(r.text)
d = pd.read_csv(io.StringIO(cache.read_text()), comment="#")
print(f"galaxies passing S/N, redshift, covering-fraction and mass cuts: {len(d)}")

n2 = np.log10(d.nii_6584_flux / d.h_alpha_flux)
o3 = np.log10(d.oiii_5007_flux / d.h_beta_flux)
s2 = np.log10((d.sii_6717_flux + d.sii_6731_flux) / d.h_alpha_flux)
o1_ok = (d.oi_6300_flux_err > 0) & (d.oi_6300_flux > 3 * d.oi_6300_flux_err)
o1 = pd.Series(np.where(o1_ok, np.log10(d.oi_6300_flux.where(o1_ok, 1) / d.h_alpha_flux), np.nan))

# Star-forming selection, Kewley et al. 2006 (MNRAS 372, 961), equations 1 to 3.
sf = (n2 < 0.05) & (o3 < 0.61 / (n2 - 0.05) + 1.3)
sf &= (s2 < 0.32) & (o3 < 0.72 / (s2 - 0.32) + 1.30)
sf &= ~o1_ok | ((o1 < -0.59) & (o3 < 0.73 / (o1 + 0.59) + 1.33))
print(f"star-forming: {sf.sum()} ({sf.mean():.1%} of the S/N sample)")

# Pettini & Pagel 2004 O3N2. Both ratios use neighbouring lines, so reddening
# nearly cancels and no extinction correction is applied.
o3n2 = o3 - n2
oh = 8.73 - 0.32 * o3n2
use = sf & (o3n2 < 2.0)
logm, oh, z = d.lgm_tot_p50[use].to_numpy(), oh[use].to_numpy(), d.z[use].to_numpy()
print(f"inside the calibration's range (O3N2 < 2): {use.sum()}; median z = {np.median(z):.3f}")


def poly(x):
    a, b, c, e = KE08
    return a + b * x + c * x**2 + e * x**3


centres = np.arange(8.6, 11.01, 0.2)
rows = []
for c in centres:
    m = np.abs(logm - c) < 0.1
    if m.sum() == 0:
        continue
    rows.append((c, m.sum(), np.median(oh[m]), poly(c)))
tab = pd.DataFrame(rows, columns=["logM", "N", "median_OH", "KE08"])
tab["offset"] = tab.median_OH - tab.KE08
print(tab.to_string(index=False, float_format=lambda v: f"{v:.3f}"))

good = tab[tab.N >= 100]
worst = good.offset.abs().max()
mean_abs = good.offset.abs().mean()
res = oh - poly(logm)
inr = (logm >= 8.5) & (logm <= 11.1)
print(f"bins with N>=100: {len(good)}; largest offset {worst:.3f} dex; "
      f"mean |offset| {mean_abs:.3f} dex; mean signed offset {good.offset.mean():+.3f} dex")
print(f"rms of individual galaxies about the published curve: {res[inr].std():.3f} dex "
      f"(published rms residual about their fit: 0.10)")
own = np.polynomial.polynomial.polyfit(logm[inr], oh[inr], 3)
for x in (9.0, 10.0, 11.0):
    print(f"our least-squares cubic at logM={x}: {np.polynomial.polynomial.polyval(x, own):.3f}  "
          f"published: {poly(x):.3f}")
print("criterion 1 (every bin within 0.10 dex):", "PASS" if worst <= 0.10 else "FAIL")
print("criterion 2 (mean |offset| within 0.05 dex):", "PASS" if mean_abs <= 0.05 else "FAIL")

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
fig, ax = plt.subplots()
cmap = LinearSegmentedColormap.from_list("g", ["#e4e2de", "#6f7482"])
ax.hexbin(logm, oh, gridsize=(80, 50), extent=(8.3, 11.4, 8.15, 9.05), cmap=cmap,
          mincnt=3, bins="log", linewidths=0)
ax.plot([], [], "s", color=GREY, label=f"{use.sum():,} star-forming galaxies")
x = np.linspace(8.5, 11.1, 200)
ax.plot(x, poly(x), color=GOLD, lw=3, label="Kewley & Ellison 2008, Table 2 fit (SDSS DR4)")
ax.plot(good.logM, good.median_OH, "o", color=NAVY, ms=7, label="this run: medians, SDSS DR18 MPA-JHU")
ax.set_xlim(8.35, 11.35)
ax.set_ylim(8.15, 9.05)
ax.set_xlabel("log (M* / M☉)")
ax.set_ylabel("12 + log(O/H), PP04 O3N2")
ax.set_title("Mass-metallicity relation of SDSS star-forming galaxies")
ax.legend(frameon=False, fontsize=11, loc="upper left")
fig.tight_layout()
fig.savefig("work/first-light/astronomy-galaxies.png")
print("saved work/first-light/astronomy-galaxies.png")
```

Stdout:

```text
galaxies passing S/N, redshift, covering-fraction and mass cuts: 39059
star-forming: 30548 (78.2% of the S/N sample)
inside the calibration's range (O3N2 < 2): 30487; median z = 0.065
  logM    N  median_OH  KE08  offset
 8.600  414      8.301 8.271   0.030
 8.800  879      8.356 8.332   0.023
 9.000 1527      8.413 8.396   0.017
 9.200 2165      8.466 8.460   0.006
 9.400 3193      8.530 8.522   0.007
 9.600 4503      8.586 8.582   0.004
 9.800 5327      8.642 8.637   0.005
10.000 5067      8.697 8.685   0.012
10.200 3803      8.730 8.725   0.005
10.400 2029      8.756 8.755   0.001
10.600  887      8.769 8.774  -0.004
10.800  295      8.778 8.779  -0.000
11.000   55      8.783 8.768   0.015
bins with N>=100: 12; largest offset 0.030 dex; mean |offset| 0.010 dex; mean signed offset +0.009 dex
rms of individual galaxies about the published curve: 0.101 dex (published rms residual about their fit: 0.10)
our least-squares cubic at logM=9.0: 8.410  published: 8.396
our least-squares cubic at logM=10.0: 8.681  published: 8.685
our least-squares cubic at logM=11.0: 8.739  published: 8.768
criterion 1 (every bin within 0.10 dex): PASS
criterion 2 (mean |offset| within 0.05 dex): PASS
saved work/first-light/astronomy-galaxies.png
```

Stderr:

```text
Installed 18 packages in 376ms
```

Measured run summary (includes uv environment admission, not the home inventory time):

```json
{
  "date": "2026-12-04T10:54:48Z",
  "command": [
    "uv",
    "run",
    "--managed-python",
    "--script",
    "work/first-light/rework-galaxies.py"
  ],
  "seconds": 16.69,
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

The complete before/after modification-time inventories (155551 entries before, 155551 after) are retained in `rework-2026-12-04/galaxies/home-before.json` and `home-after.json`. The summary above lists every detected difference. This is a bounded check of the named paths, not an audit of every home-directory write.

## Timing interpretation, 2026-12-04

The page's `minutes: 3` is the original empty-folder environment-build-plus-run measurement of 137 seconds, rounded up to a whole minute. The rework runs reuse retained data and the shared package cache; they do not replace that cold measurement.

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
