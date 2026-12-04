# Instruments, observing and pipelines: VLT FORS2 gain and read-noise receipt

Run on 2026-12-04, macOS 26.2 arm64, Python 3.12.15, from an empty bench folder with an empty uv cache and no installed Python. Verdict: **partial**. Gain P1 passes; original read-noise criterion P2a fails (3.4943 and 8.1971 ADU against QC1 2.68021 and 2.90123, outside 3 percent). P2b passes only after a rejection rule added after that failure was seen; it is not an overall pass.

## Published values

ESO quality control (QC1) database, the observatory's own pipeline measurements on the same exposure blocks:

- Gain, table `fors2_detmon`, detector-monitoring template of 2019-02-07T18:22:01: 1.24561 e-/ADU (chip CCID20-14-5-3), 1.22711 e-/ADU (chip CCID20-14-5-6). https://archive.eso.org/qc1/qc1_cgi?action=qc1_browse_table&table=fors2_detmon
- Read noise, table `fors2_bias`, column `RON_r`, same raw biases: 2.68021 ADU and 2.90123 ADU. https://archive.eso.org/qc1/qc1_cgi?action=qc1_browse_table&table=fors2_bias
- Definitions: https://www.eso.org/observing/dfo/quality/FORS2/qc/detmon_qc1.html (PTC method) and https://www.eso.org/observing/dfo/quality/FORS2/qc/bias_qc1.html (standard deviation of the difference of the first two raw biases, divided by the square root of 2).

The QC1 values are queried by the script at run time, not typed in.

## What was run here, and how it differs

62 public raw frames downloaded anonymously from the ESO archive: the 58 frames of the monitoring block and the first two daytime biases of each chip from 09:12 UT. Gain: a photon transfer curve from flat-field pairs, bias-subtracted with a master bias, overscan level removed, in boxes of 50 by 50 pixels in the illuminated area, 5-sigma robust clip, linear fit of half the pair-difference variance against signal. ESO's `detmon_opt_lg` recipe was not run; this is an independent reduction in NumPy.

## Pass criteria

Written before the run, in this wording:

```text
# Instrumentation first light: criteria for the 2026-12-04 run

Instrument: VLT FORS2, MIT/LL mosaic (chips CCID20-14-5-3 and CCID20-14-5-6), readout
200Kps/2ports/low_gain, binning 2x2. Gain from ESO's detector-monitoring block
FORS2_img_tec_detLin, template start 2019-02-07T18:22:01. Read noise from the first two raw
biases of the daytime bias block of 2019-02-07 09:12 UT. Published values: ESO QC1, tables
fors2_detmon (gain) and fors2_bias (RON_r).

P1  (unchanged since 2026-12-03, before any frame was reduced) For each chip, the PTC gain
    (linear fit of pair variance against signal over all flat pairs) agrees with QC1 within 3 percent.

P2a (as first written 2026-12-03) For each chip, std(bias1 - bias2)/sqrt(2), with no rejection,
    agrees with QC1 RON_r within 3 percent.
    Known before this run: it does not (an earlier run gave 3.49 and 8.20 ADU against 2.68 and 2.90).

P2b (written 2026-12-04, after that was seen) The same statistic after one 5-MAD-sigma clip
    agrees within 3 percent, with the rejected fraction reported. This is not claimed to be
    ESO's algorithm: the QC1 page describes the standard deviation and states no rejection.
```

## Result

| Quantity | Chip CCID20-14-5-3 | Chip CCID20-14-5-6 |
| --- | --- | --- |
| Gain, linear PTC fit (e-/ADU) | 1.2228 +/- 0.0061 | 1.2161 +/- 0.0056 |
| Gain, ESO QC1 same block | 1.24561 | 1.22711 |
| Difference | -1.83 % | -0.90 % |
| Read noise, one 5-MAD-sigma clip (ADU) | 2.6824 | 2.8977 |
| Read noise, ESO QC1 RON_r (ADU) | 2.68021 | 2.90123 |
| Difference | +0.08 % | -0.12 % |
| Read noise, no rejection (ADU) | 3.4943 | 8.1971 |
| Pixels rejected by the clip | 0.0012 % | 0.0045 % |

The read-noise window is the central 1600 by 400 pixels, the window ESO's page describes for bias levels. A few pixels in a hundred thousand set the unclipped number. ESO's page states a standard deviation and no rejection, so how its pipeline treats those pixels is not established here.

Also computed, and not part of the pass: variance divided by signal falls by 3.8 % and 4.4 % between about 3200 and 44000 ADU, and neighbouring pixels are correlated. Adding the covariances back (lags up to 3 pixels) gives 1.1967 and 1.1918 e-/ADU and brings the fitted intercept from 84 and 105 ADU^2 down to 1.3 and 0.2. A curved fit with the intercept fixed to the bias variance gives 1.1899 and 1.1784. This is the behaviour the brighter-fatter effect produces (Antilogus et al. 2014, https://doi.org/10.1088/1748-0221/9/03/C03048; Astier et al. 2019, A&A 629, A36, https://arxiv.org/abs/1905.08677). It means the linear-PTC gain, ESO's and this one, sits a few percent above the low-signal value on these frames. Nothing here tests the cause.

## How to rerun

Put the three files below in `work/first-light/`, then, from the bench:

```sh
uv run --managed-python --script work/first-light/first_light.py
```

Raw frames go to `data/fors2/`. The system `gzip` reads ESO's `.fits.Z` files. The recorded run used a lock file; the header's cutoff date line was added afterwards, and resolving with it gives exactly the versions installed in that run.

## first_light.py

```python
# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = [
#     "numpy==2.5.5",
#     "astropy==8.0.3",
#     "matplotlib==3.11.2",
#     "requests==2.34.2",
# ]
# [tool.uv]
# exclude-newer = "2026-12-04T10:00:00Z"
# ///
"""First light, instrumentation: gain and read noise of VLT FORS2 from public raw frames.

usage: uv run --locked --script first_light.py
Runs fetch.py (ESO archive and QC1 database, no account) and then ptc.py.
"""
import subprocess
import sys
import time
from pathlib import Path

T0 = time.time()
here = Path(__file__).resolve().parent
bench = here.parents[1]
data = bench / "data" / "fors2"
subprocess.run([sys.executable, "-u", str(here / "fetch.py"), str(data)], check=True)
subprocess.run([sys.executable, "-u", str(here / "ptc.py"), str(data), str(here)], check=True)
print(f"first light wall time {time.time() - T0:.0f} s")
```

## fetch.py

```python
"""Fetch the public FORS2 raw frames and the QC1 records they are compared with."""
import csv
import io
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests

OUT = Path(sys.argv[1] if len(sys.argv) > 1 else "data/fors2")
RAW = OUT / "raw"
RAW.mkdir(parents=True, exist_ok=True)
TAP = "https://archive.eso.org/tap_obs/sync"
QC1 = "https://archive.eso.org/qc1/qc1_cgi"
FILE = "https://dataportal.eso.org/dataPortal/file/"
UA = {"User-Agent": "research-bench/0.1"}


def get(url, data=None, params=None, tries=4):
    for k in range(tries):
        try:
            r = requests.request("POST" if data else "GET", url, data=data, params=params, headers=UA, timeout=180)
            r.raise_for_status()
            return r.content
        except Exception:
            if k == tries - 1:
                raise
            time.sleep(3 * (k + 1))


def tap(adql):
    q = {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql}
    return list(csv.DictReader(io.StringIO(get(TAP, params=q).decode())))


def qc1(table, fields, start, stop, **filters):
    form = {"action": "qc1_browse_get", "table": table, "from": start, "to": stop, "output": "ascii"}
    form.update({f"field_{f}": f for f in fields})
    for f in ("det_read_clock", "det_win1_binx", "det_win1_biny", "det_chip1_id", "det_chip_num"):
        form[f"filter_{f}"] = filters.get(f, "*")
    return get(QC1, data=form).decode()


t0 = time.time()
cols = "dp_id,dp_type,exposure,det_chip1id,access_estsize,tpl_id,tpl_start,tpl_expno"
flats = tap(f"SELECT {cols} FROM dbo.raw WHERE instrument='FORS2' AND tpl_id='FORS2_img_tec_detLin' "
            "AND exp_start BETWEEN '2019-02-07T18:20:00' AND '2019-02-07T18:40:00' ORDER BY dp_id")
flats = [r for r in flats if r["tpl_start"].startswith("2019-02-07T18:22:01")]
bias = tap(f"SELECT {cols} FROM dbo.raw WHERE instrument='FORS2' AND dp_type='BIAS' "
           "AND exp_start BETWEEN '2019-02-07T09:11:00' AND '2019-02-07T09:20:00' ORDER BY dp_id")
first = {}
for r in bias:
    first.setdefault(r["det_chip1id"], []).append(r)
ron_frames = [r for v in first.values() for r in v[:2]]
rows = flats + ron_frames
print(f"{len(flats)} detector-monitoring frames, {len(ron_frames)} daytime biases, "
      f"{sum(float(r['access_estsize']) for r in rows) / 1024:.0f} MB listed")
(OUT / "frames.json").write_text(json.dumps({"detmon": flats, "ronbias": ron_frames}, indent=1))

(OUT / "qc1_detmon.txt").write_text(qc1(
    "fors2_detmon",
    ["arcfile", "tpl_start", "civil_date", "det_read_clock", "det_win1_binx", "det_chip1_id", "gain", "conad",
     "non_linear", "method", "central_flux", "filter_name"],
    "2019-01-01", "2019-12-31", det_read_clock="200Kps/2ports/low_gain", det_win1_binx="2"))
(OUT / "qc1_bias.txt").write_text(qc1(
    "fors2_bias",
    ["arcfile", "civil_date", "det_read_clock", "det_win1_binx", "det_chip1_id", "RON_r", "median_raw", "datancom"],
    "2019-02-04", "2019-02-09", det_read_clock="200Kps/2ports/low_gain", det_win1_binx="2"))


def fetch(r):
    path = RAW / (r["dp_id"].replace(":", "-") + ".fits.Z")
    if not path.exists() or path.stat().st_size == 0:
        blob = get(FILE + r["dp_id"])
        path.write_bytes(blob)
    return path.stat().st_size


with ThreadPoolExecutor(4) as ex:
    sizes = list(ex.map(fetch, rows))
print(f"downloaded {len(sizes)} files, {sum(sizes) / 1e6:.0f} MB, {time.time() - t0:.0f} s")
```

## ptc.py

```python
"""First light: photon transfer and read noise of VLT FORS2's two MIT CCDs from public raw frames."""
import io
import json
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib as mpl
import matplotlib.pyplot as plt
from astropy.io import fits

T0 = time.time()
DATA = Path(sys.argv[1] if len(sys.argv) > 1 else "data/fors2")
OUT = Path(sys.argv[2] if len(sys.argv) > 2 else "work/first-light")
OUT.mkdir(parents=True, exist_ok=True)
CHIPS = {"CCID20-14-5-3": "chip 1", "CCID20-14-5-6": "chip 2"}
frames = json.loads((DATA / "frames.json").read_text())


def load(rec):
    """Return (image in ADU as float64, header). ESO serves .fits.Z; gzip reads that format."""
    path = DATA / "raw" / (rec["dp_id"].replace(":", "-") + ".fits.Z")
    raw = subprocess.run(["gzip", "-dc", str(path)], capture_output=True, check=True).stdout
    with fits.open(io.BytesIO(raw)) as h:
        return h[0].data.astype(np.float64), h[0].header


def table(path):
    """Parse the ESO QC1 ASCII table."""
    lines = [l for l in Path(path).read_text().splitlines() if l.strip()]
    names = [c.lstrip("!") for c in lines[0].split()]
    rows = []
    for l in lines[2:]:
        vals = l.split()
        assert len(vals) == len(names), l
        rows.append(dict(zip(names, vals)))
    return rows


def clipped_var(x, k=5.0):
    """Variance after k-sigma clipping about the median, using a robust first scale."""
    med = np.median(x)
    s = 1.4826 * np.median(np.abs(x - med))
    if s == 0:
        s = x.std()
    keep = np.abs(x - med) < k * s
    return x[keep].var(ddof=1), keep


qc_gain = table(DATA / "qc1_detmon.txt")
qc_bias = table(DATA / "qc1_bias.txt")
BOX = 50
results = {}
for chip, label in CHIPS.items():
    recs = sorted((r for r in frames["detmon"] if r["det_chip1id"] == chip), key=lambda r: r["dp_id"])
    bias = [r for r in recs if r["dp_type"].startswith("BIAS")]
    flats = [r for r in recs if r["dp_type"].startswith("FLAT")]
    b0, hdr = load(bias[0])
    ny, nx = b0.shape
    pre = hdr["HIERARCH ESO DET OUT1 PRSCY"]
    ovs = hdr["HIERARCH ESO DET OUT1 OVSCY"]
    assert hdr["HIERARCH ESO DET READ CLOCK"] == "200Kps/2ports/low_gain", hdr["HIERARCH ESO DET READ CLOCK"]
    assert (hdr["HIERARCH ESO DET WIN1 BINX"], hdr["HIERARCH ESO DET WIN1 BINY"]) == (2, 2)

    def level(img):
        return np.median(np.r_[img[:pre].ravel(), img[ny - ovs:].ravel()])

    stack = np.array([b - level(b) for b in (load(r)[0] for r in bias)])
    master = np.median(stack, axis=0)

    # exposures come in consecutive pairs of equal requested time
    pairs = list(zip(flats[0::2], flats[1::2]))
    assert all(abs(float(a["exposure"]) - float(b["exposure"])) < 0.1 for a, b in pairs)
    images = []
    for a, b in pairs:
        fa, fb = (load(r)[0] for r in (a, b))
        images.append((fa - level(fa) - master, fb - level(fb) - master, float(a["exposure"])))

    # boxes: well illuminated in the brightest pair (drops vignetted corners)
    bright = max(images, key=lambda p: np.median(p[0]))[0]
    boxes = [(slice(y, y + BOX), slice(x, x + BOX))
             for y in range(pre + 5, ny - ovs - 5 - BOX, BOX)
             for x in range(5, nx - 5 - BOX, BOX)]
    med = np.array([np.median(bright[s]) for s in boxes])
    good = med > 0.8 * np.percentile(med, 90)
    boxes = [s for s, g in zip(boxes, good) if g]

    # read variance from bias pairs in the same boxes
    rv = np.median([clipped_var((stack[0] - stack[1])[s])[0] / 2 for s in boxes])

    sig, var, vcov, expt = [], [], [], []
    for fa, fb, t in images:
        m, v, vc = [], [], []
        for s in boxes:
            a, b = fa[s], fb[s]
            ma, mb = a.mean(), b.mean()
            d = a - b * (ma / mb)
            d = d - np.median(d)
            vv, keep = clipped_var(d)
            d = np.where(keep, d - d[keep].mean(), 0.0)
            # correlations to neighbouring pixels (charge redistribution), lags up to 3
            cov, nlag = 0.0, 0
            for dy in range(0, 4):
                for dx in range(-3, 4):
                    if dy == 0 and dx <= 0:
                        continue
                    x0, x1 = max(0, -dx), BOX - max(0, dx)
                    cov += 2 * np.mean(d[0:BOX - dy, x0:x1] * d[dy:BOX, x0 + dx:x1 + dx])
                    nlag += 1
            # removing the box mean biases every sample covariance by -variance/N
            cov += 2 * nlag * vv / BOX**2
            m.append(0.5 * (ma + mb))
            v.append(vv / 2)
            vc.append((vv + cov) / 2)
        sig.append(np.median(m))
        var.append(np.median(v))
        vcov.append(np.mean(vc))
        expt.append(t)
    sig, var, vcov, expt = map(np.array, (sig, var, vcov, expt))
    order = np.argsort(sig)
    sig, var, vcov, expt = sig[order], var[order], vcov[order], expt[order]

    def fit(y):
        coef, cov = np.polyfit(sig, y, 1, w=1.0 / y, cov=True)
        gain = 1.0 / coef[0]
        return gain, gain * np.sqrt(cov[0, 0]) / coef[0], coef[1]

    g, ge, c0 = fit(var)
    gc, gce, cc0 = fit(vcov)
    # curvature: intercept fixed to the bias-pair read variance, variance = rv + s/K0 - b s^2
    basis = np.vstack([sig, -sig**2]).T / var[:, None]
    q, qcov = np.linalg.lstsq(basis, (var - rv) / var, rcond=None)[0], None
    res_q = basis @ q - (var - rv) / var
    qcov = np.linalg.inv(basis.T @ basis) * np.sum(res_q**2) / (sig.size - 2)
    g0, g0e = 1 / q[0], np.sqrt(qcov[0, 0]) / q[0]**2
    droop = 100 * (((var - rv) / sig)[-1] / ((var - rv) / sig)[0] - 1)

    qg = [r for r in qc_gain if r["tpl_start"].startswith("2019-02-07T18:22:01") and r["det_chip1_id"] == chip]
    assert len(qg) == 1
    qgain = float(qg[0]["gain"])
    year = np.array([float(r["gain"]) for r in qc_gain if r["det_chip1_id"] == chip])

    ronrecs = sorted((r for r in frames["ronbias"] if r["det_chip1id"] == chip), key=lambda r: r["dp_id"])
    r1, h1 = load(ronrecs[0])
    r2, _ = load(ronrecs[1])
    yc, xc = r1.shape[0] // 2, r1.shape[1] // 2
    diff = (r1 - r2)[yc - 200:yc + 200, xc - 800:xc + 800]
    vclip, keep = clipped_var(diff.ravel())
    ron = np.sqrt(vclip / 2)
    ron_noclip = diff.std(ddof=1) / np.sqrt(2)
    qr = [r for r in qc_bias if r["arcfile"].startswith(ronrecs[0]["dp_id"]) and r["det_chip1_id"] == chip]
    assert len(qr) == 1, (ronrecs[0]["dp_id"], qr)
    qron = float(qr[0]["RON_r"])

    results[chip] = dict(label=label, sig=sig, var=var, vcov=vcov, gain=g, gain_err=ge, intercept=c0, g0=g0,
                         gain_cov=gc, gain_cov_err=gce, qgain=qgain, year=year, ron=ron,
                         ron_noclip=ron_noclip, qron=qron, rv=rv, header_conad=hdr["HIERARCH ESO DET OUT1 CONAD"],
                         header_ron=hdr["HIERARCH ESO DET OUT1 RON"], nboxes=len(boxes), npairs=len(pairs))

    print(f"\n{label} ({chip}): {len(bias)} biases, {len(pairs)} flat pairs, {len(boxes)} boxes of {BOX}x{BOX}")
    print("  exposure_s  signal_ADU  variance_ADU2  with_covariances")
    for e, s, v, w in zip(expt, sig, var, vcov):
        print(f"  {e:9.3f}  {s:10.1f}  {v:13.1f}  {w:13.1f}")
    print(f"  PTC gain (linear fit)       {g:.4f} +/- {ge:.4f} e-/ADU   intercept {c0:.1f} ADU^2 (bias pairs give {rv:.1f})")
    print(f"  PTC gain with covariances   {gc:.4f} +/- {gce:.4f} e-/ADU (lags up to 3 pixels added back), intercept {cc0:.1f}")
    print(f"  curved fit, zero-signal     {g0:.4f} +/- {g0e:.4f} e-/ADU")
    print(f"  variance/signal changes by  {droop:+.1f} % from {sig[0]:.0f} to {sig[-1]:.0f} ADU")
    print(f"  ESO QC1 DETMON, same block  {qgain:.5f}   difference {100*(g/qgain-1):+.2f} %")
    print(f"  ESO QC1 DETMON, 2019        {year.mean():.4f} +/- {year.std(ddof=1):.4f} (n={year.size})")
    print(f"  header DET.OUT1.CONAD       {hdr['HIERARCH ESO DET OUT1 CONAD']}")
    print(f"  read noise (clipped)        {ron:.4f} ADU = {ron*g:.3f} e-  (unclipped {ron_noclip:.4f} ADU, {100*(1-keep.mean()):.4f} % clipped)")
    print(f"  ESO QC1 RON_r, same frames  {qron:.5f} ADU   difference {100*(ron/qron-1):+.2f} %")
    print(f"  header DET.OUT1.RON         {hdr['HIERARCH ESO DET OUT1 RON']} (labelled e-)")

p1 = all(abs(r["gain"] / r["qgain"] - 1) < 0.03 for r in results.values())
p2a = all(abs(r["ron_noclip"] / r["qron"] - 1) < 0.03 for r in results.values())
p2b = all(abs(r["ron"] / r["qron"] - 1) < 0.03 for r in results.values())
verdict = {True: "PASS", False: "FAIL"}
print(f"\n{verdict[p1]}  P1  gain within 3 percent of QC1 on both chips")
print(f"{verdict[p2a]}  P2a read noise, no rejection, within 3 percent (criterion as first written)")
print(f"{verdict[p2b]}  P2b read noise after one 5-MAD-sigma clip, within 3 percent")
(OUT / "result.json").write_text(json.dumps({chip: {key: float(r[key]) for key in
    ("gain", "gain_err", "qgain", "ron", "ron_noclip", "qron", "gain_cov", "gain_cov_err")}
    for chip, r in results.items()}, indent=2))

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
fig, axes = plt.subplots(2, 2, sharex="col", gridspec_kw={"height_ratios": [3, 1.25]})
for col, r in enumerate(results.values()):
    ax, low = axes[0, col], axes[1, col]
    x = np.linspace(0, r["sig"].max() * 1.04, 200)
    ax.plot(x / 1000, (x / r["gain"] + r["intercept"]) / 1000, color=NAVY,
            label=f"fit: {r['gain']:.3f} e$^-$/ADU")
    ax.plot(x / 1000, (x / r["qgain"] + r["intercept"]) / 1000, color=GOLD, ls="--",
            label=f"ESO QC1: {r['qgain']:.3f} e$^-$/ADU")
    ax.plot(r["sig"] / 1000, r["var"] / 1000, "o", color=GREY, ms=6, label="flat pairs")
    ax.set_title(f"{r['label']}  ({100*(r['gain']/r['qgain']-1):+.1f} % from QC1)", fontsize=13)
    ax.legend(frameon=False, fontsize=10, loc="upper left")
    ax.text(0.97, 0.05, f"read noise {r['ron']:.2f} ADU\nQC1 {r['qron']:.2f} ADU", transform=ax.transAxes,
            ha="right", va="bottom", fontsize=10)
    model = r["sig"] / r["gain"] + r["intercept"]
    low.axhline(0, color=NAVY, lw=1)
    low.plot(r["sig"] / 1000, 100 * (r["var"] / model - 1), "o", color=GREY, ms=5)
    low.set_ylim(-5, 5)
    low.set_xlabel("signal (kADU)")
axes[0, 0].set_ylabel("variance (kADU$^2$)")
axes[1, 0].set_ylabel("data over\nline (%)", fontsize=11)
fig.suptitle("VLT FORS2 photon transfer from public raw frames, 2019-02-07", fontsize=15)
fig.tight_layout()
fig.savefig(OUT / "astronomy-instrumentation.png")
print(f"script {time.time() - T0:.1f} s")
```

## Output

```text
58 detector-monitoring frames, 4 daytime biases, 189 MB listed
downloaded 62 files, 194 MB, 119 s

chip 1 (CCID20-14-5-3): 5 biases, 12 flat pairs, 549 boxes of 50x50
  exposure_s  signal_ADU  variance_ADU2  with_covariances
      0.997      3210.4         2688.5         2675.5
      1.999      6318.2         5297.4         5361.3
      1.994      6391.8         5286.7         5273.7
      2.987      9517.6         7931.4         8045.3
      5.004     16124.5        13458.8        13393.3
      6.007     19182.3        16046.7        15965.0
      9.001     28359.9        23511.4        23757.9
     10.007     32239.0        26477.0        27467.6
     10.999     34906.0        28516.1        28747.7
     10.997     35321.0        28760.0        29620.9
     11.982     38266.4        30962.7        32260.7
     13.997     44449.0        35725.1        36521.4
  PTC gain (linear fit)       1.2228 +/- 0.0061 e-/ADU   intercept 84.3 ADU^2 (bias pairs give 7.1)
  PTC gain with covariances   1.1967 +/- 0.0061 e-/ADU (lags up to 3 pixels added back), intercept 1.3
  curved fit, zero-signal     1.1899 +/- 0.0047 e-/ADU
  variance/signal changes by  -3.8 % from 3210 to 44449 ADU
  ESO QC1 DETMON, same block  1.24561   difference -1.83 %
  ESO QC1 DETMON, 2019        1.2428 +/- 0.0121 (n=27)
  header DET.OUT1.CONAD       1.25
  read noise (clipped)        2.6824 ADU = 3.280 e-  (unclipped 3.4943 ADU, 0.0012 % clipped)
  ESO QC1 RON_r, same frames  2.68021 ADU   difference +0.08 %
  header DET.OUT1.RON         2.7 (labelled e-)

chip 2 (CCID20-14-5-6): 5 biases, 12 flat pairs, 456 boxes of 50x50
  exposure_s  signal_ADU  variance_ADU2  with_covariances
      0.997      3157.0         2681.3         2628.0
      1.999      6207.8         5237.0         5245.5
      1.994      6281.8         5251.6         5275.7
      2.987      9350.2         7873.1         7859.1
      5.004     15829.6        13307.0        13680.0
      6.007     18823.8        15825.8        15907.9
      9.001     27803.9        23194.0        23542.9
     10.007     31598.3        26016.5        26075.1
     10.999     34204.4        28076.1        28704.8
     10.997     34610.9        28376.3        28347.9
     11.982     37486.4        30641.1        31102.0
     13.997     43523.6        35254.0        36787.6
  PTC gain (linear fit)       1.2161 +/- 0.0056 e-/ADU   intercept 104.7 ADU^2 (bias pairs give 8.5)
  PTC gain with covariances   1.1918 +/- 0.0072 e-/ADU (lags up to 3 pixels added back), intercept 0.2
  curved fit, zero-signal     1.1784 +/- 0.0037 e-/ADU
  variance/signal changes by  -4.4 % from 3157 to 43524 ADU
  ESO QC1 DETMON, same block  1.22711   difference -0.90 %
  ESO QC1 DETMON, 2019        1.2219 +/- 0.0174 (n=27)
  header DET.OUT1.CONAD       1.25
  read noise (clipped)        2.8977 ADU = 3.524 e-  (unclipped 8.1971 ADU, 0.0045 % clipped)
  ESO QC1 RON_r, same frames  2.90123 ADU   difference -0.12 %
  header DET.OUT1.RON         3.6 (labelled e-)

PASS  P1  gain within 3 percent of QC1 on both chips
FAIL  P2a read noise, no rejection, within 3 percent (criterion as first written)
PASS  P2b read noise after one 5-MAD-sigma clip, within 3 percent
script 10.4 s
first light wall time 168 s
```

## Packages installed

```text
astropy==8.0.3, astropy-iers-data==0.2026.11.30.0.36.9, certifi==2026.11.20, charset-normalizer==3.5.3, contourpy==1.4.0, cycler==0.12.1, fonttools==4.69.1, idna==3.21, kiwisolver==1.5.1, matplotlib==3.11.2, numpy==2.5.5, packaging==26.4, pillow==13.0.0, pyerfa==2.0.1.5, pyparsing==3.3.3, python-dateutil==4.0.0, pyyaml==6.0.4, requests==2.34.2, tzdata==2026.6, urllib3==2.8.0
```

## Time and size

Apple silicon laptop, 10 cores, 16 GB, internal SSD, while other jobs were running (one-minute load average 58 at the start, 61 at the end). uv 0.13.1.

- Empty folder to result: 175 s.
- Download of the 62 frames and the two QC1 queries: 119 s, 194 MB.
- Reduction and figure: 10 s.
- The rest, under a minute, is fetching Python and packages and building the font cache.
- Bench on disk afterwards: 0.5 GB, of which 194 MB is data.

## Second-agent review, 2026-12-04

Review snapshot before the rework below. The later Bench probe, Figure and output rerun, and Timing interpretation sections resolve its missing-package, figure-label and cache-provenance items. The original partial outcome remains.

Opened ESO's QC1 browser and independently POSTed `qc1_browse_get` for 2019-02-06 through 2019-02-08, read clock `200Kps/2ports/low_gain`, binx 2. In `fors2_detmon`, the two rows at template start 2019-02-07T18:22:01 give gain 1.24561 and 1.22711 for chips CCID20-14-5-3 and CCID20-14-5-6. In `fors2_bias`, raw files FORS2.2019-02-07T09:12:06.645.fits and .646.fits give RON_r 2.68021 and 2.90123 ADU. Their `civil_date` is 20190206. These match the receipt. The algorithm page distinguishes raw-bias standard deviation without stated clipping from rejection used for the master bias.

All First light and page firstLight numbers trace to Output; 3 minutes rounds the recorded 175 s. No analysis was rerun. All Sources and bench/data URLs were opened; the Janesick DOI resolved with an empty body, but https://api.crossref.org/works/10.1117/3.725073 confirms James R. Janesick, Photon Transfer, published 2007-08-14. Other links resolved to the named sources. `ccdproc`, `photutils` and `astroplan` do not appear in installed packages. The full three scripts are present, but the original lock file, exact cold-run cache/environment commands and timing transcript are not included. A future managed-script run must configure caches and managed Python inside the bench.

The unmodified plot shows only the clipped read-noise numbers and does not label the clipping. It must be regenerated by the writer to show or identify both methods; this review was not authorized to edit the plot. The covariance calculation supports a numerical comparison, not identification of the physical cause of the nonlinearity.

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

The same reduction was rerun against the original 62 raw frames and saved QC1 tables, with the original numerical settings and criteria unchanged. Only the figure layout changes: a separate panel shows unclipped noise, one-pass 5-MAD-sigma-clipped noise and ESO QC1 on both chips, with numerical labels. Gain P1 and clipped P2b still pass; original unclipped P2a still fails. Overall outcome remains partial. The original script and output above are retained as history.

The setup is the `rework_env.sh` recorded under Bench probe. Exact command from the run root:

```sh
source rework_env.sh
uv run --managed-python --script rework/instrumentation/ptc.py cold/instrumentation/data/fors2 rework/instrumentation > rework/instrumentation/ptc.log 2>&1
```

Full rerun script:

```python
# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["numpy==2.5.5", "astropy==8.0.3", "matplotlib==3.11.2", "requests==2.34.2"]
# ///
"""First light: photon transfer and read noise of VLT FORS2's two MIT CCDs from public raw frames."""
import io
import json
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib as mpl
import matplotlib.pyplot as plt
from astropy.io import fits

T0 = time.time()
DATA = Path(sys.argv[1] if len(sys.argv) > 1 else "data/fors2")
OUT = Path(sys.argv[2] if len(sys.argv) > 2 else "work/first-light")
OUT.mkdir(parents=True, exist_ok=True)
CHIPS = {"CCID20-14-5-3": "chip 1", "CCID20-14-5-6": "chip 2"}
frames = json.loads((DATA / "frames.json").read_text())


def load(rec):
    """Return (image in ADU as float64, header). ESO serves .fits.Z; gzip reads that format."""
    path = DATA / "raw" / (rec["dp_id"].replace(":", "-") + ".fits.Z")
    raw = subprocess.run(["gzip", "-dc", str(path)], capture_output=True, check=True).stdout
    with fits.open(io.BytesIO(raw)) as h:
        return h[0].data.astype(np.float64), h[0].header


def table(path):
    """Parse the ESO QC1 ASCII table."""
    lines = [l for l in Path(path).read_text().splitlines() if l.strip()]
    names = [c.lstrip("!") for c in lines[0].split()]
    rows = []
    for l in lines[2:]:
        vals = l.split()
        assert len(vals) == len(names), l
        rows.append(dict(zip(names, vals)))
    return rows


def clipped_var(x, k=5.0):
    """Variance after k-sigma clipping about the median, using a robust first scale."""
    med = np.median(x)
    s = 1.4826 * np.median(np.abs(x - med))
    if s == 0:
        s = x.std()
    keep = np.abs(x - med) < k * s
    return x[keep].var(ddof=1), keep


qc_gain = table(DATA / "qc1_detmon.txt")
qc_bias = table(DATA / "qc1_bias.txt")
BOX = 50
results = {}
for chip, label in CHIPS.items():
    recs = sorted((r for r in frames["detmon"] if r["det_chip1id"] == chip), key=lambda r: r["dp_id"])
    bias = [r for r in recs if r["dp_type"].startswith("BIAS")]
    flats = [r for r in recs if r["dp_type"].startswith("FLAT")]
    b0, hdr = load(bias[0])
    ny, nx = b0.shape
    pre = hdr["HIERARCH ESO DET OUT1 PRSCY"]
    ovs = hdr["HIERARCH ESO DET OUT1 OVSCY"]
    assert hdr["HIERARCH ESO DET READ CLOCK"] == "200Kps/2ports/low_gain", hdr["HIERARCH ESO DET READ CLOCK"]
    assert (hdr["HIERARCH ESO DET WIN1 BINX"], hdr["HIERARCH ESO DET WIN1 BINY"]) == (2, 2)

    def level(img):
        return np.median(np.r_[img[:pre].ravel(), img[ny - ovs:].ravel()])

    stack = np.array([b - level(b) for b in (load(r)[0] for r in bias)])
    master = np.median(stack, axis=0)

    # exposures come in consecutive pairs of equal requested time
    pairs = list(zip(flats[0::2], flats[1::2]))
    assert all(abs(float(a["exposure"]) - float(b["exposure"])) < 0.1 for a, b in pairs)
    images = []
    for a, b in pairs:
        fa, fb = (load(r)[0] for r in (a, b))
        images.append((fa - level(fa) - master, fb - level(fb) - master, float(a["exposure"])))

    # boxes: well illuminated in the brightest pair (drops vignetted corners)
    bright = max(images, key=lambda p: np.median(p[0]))[0]
    boxes = [(slice(y, y + BOX), slice(x, x + BOX))
             for y in range(pre + 5, ny - ovs - 5 - BOX, BOX)
             for x in range(5, nx - 5 - BOX, BOX)]
    med = np.array([np.median(bright[s]) for s in boxes])
    good = med > 0.8 * np.percentile(med, 90)
    boxes = [s for s, g in zip(boxes, good) if g]

    # read variance from bias pairs in the same boxes
    rv = np.median([clipped_var((stack[0] - stack[1])[s])[0] / 2 for s in boxes])

    sig, var, vcov, expt = [], [], [], []
    for fa, fb, t in images:
        m, v, vc = [], [], []
        for s in boxes:
            a, b = fa[s], fb[s]
            ma, mb = a.mean(), b.mean()
            d = a - b * (ma / mb)
            d = d - np.median(d)
            vv, keep = clipped_var(d)
            d = np.where(keep, d - d[keep].mean(), 0.0)
            # correlations to neighbouring pixels (charge redistribution), lags up to 3
            cov, nlag = 0.0, 0
            for dy in range(0, 4):
                for dx in range(-3, 4):
                    if dy == 0 and dx <= 0:
                        continue
                    x0, x1 = max(0, -dx), BOX - max(0, dx)
                    cov += 2 * np.mean(d[0:BOX - dy, x0:x1] * d[dy:BOX, x0 + dx:x1 + dx])
                    nlag += 1
            # removing the box mean biases every sample covariance by -variance/N
            cov += 2 * nlag * vv / BOX**2
            m.append(0.5 * (ma + mb))
            v.append(vv / 2)
            vc.append((vv + cov) / 2)
        sig.append(np.median(m))
        var.append(np.median(v))
        vcov.append(np.mean(vc))
        expt.append(t)
    sig, var, vcov, expt = map(np.array, (sig, var, vcov, expt))
    order = np.argsort(sig)
    sig, var, vcov, expt = sig[order], var[order], vcov[order], expt[order]

    def fit(y):
        coef, cov = np.polyfit(sig, y, 1, w=1.0 / y, cov=True)
        gain = 1.0 / coef[0]
        return gain, gain * np.sqrt(cov[0, 0]) / coef[0], coef[1]

    g, ge, c0 = fit(var)
    gc, gce, cc0 = fit(vcov)
    # curvature: intercept fixed to the bias-pair read variance, variance = rv + s/K0 - b s^2
    basis = np.vstack([sig, -sig**2]).T / var[:, None]
    q, qcov = np.linalg.lstsq(basis, (var - rv) / var, rcond=None)[0], None
    res_q = basis @ q - (var - rv) / var
    qcov = np.linalg.inv(basis.T @ basis) * np.sum(res_q**2) / (sig.size - 2)
    g0, g0e = 1 / q[0], np.sqrt(qcov[0, 0]) / q[0]**2
    droop = 100 * (((var - rv) / sig)[-1] / ((var - rv) / sig)[0] - 1)

    qg = [r for r in qc_gain if r["tpl_start"].startswith("2019-02-07T18:22:01") and r["det_chip1_id"] == chip]
    assert len(qg) == 1
    qgain = float(qg[0]["gain"])
    year = np.array([float(r["gain"]) for r in qc_gain if r["det_chip1_id"] == chip])

    ronrecs = sorted((r for r in frames["ronbias"] if r["det_chip1id"] == chip), key=lambda r: r["dp_id"])
    r1, h1 = load(ronrecs[0])
    r2, _ = load(ronrecs[1])
    yc, xc = r1.shape[0] // 2, r1.shape[1] // 2
    diff = (r1 - r2)[yc - 200:yc + 200, xc - 800:xc + 800]
    vclip, keep = clipped_var(diff.ravel())
    ron = np.sqrt(vclip / 2)
    ron_noclip = diff.std(ddof=1) / np.sqrt(2)
    qr = [r for r in qc_bias if r["arcfile"].startswith(ronrecs[0]["dp_id"]) and r["det_chip1_id"] == chip]
    assert len(qr) == 1, (ronrecs[0]["dp_id"], qr)
    qron = float(qr[0]["RON_r"])

    results[chip] = dict(label=label, sig=sig, var=var, vcov=vcov, gain=g, gain_err=ge, intercept=c0, g0=g0,
                         gain_cov=gc, gain_cov_err=gce, qgain=qgain, year=year, ron=ron,
                         ron_noclip=ron_noclip, qron=qron, rv=rv, header_conad=hdr["HIERARCH ESO DET OUT1 CONAD"],
                         header_ron=hdr["HIERARCH ESO DET OUT1 RON"], nboxes=len(boxes), npairs=len(pairs))

    print(f"\n{label} ({chip}): {len(bias)} biases, {len(pairs)} flat pairs, {len(boxes)} boxes of {BOX}x{BOX}")
    print("  exposure_s  signal_ADU  variance_ADU2  with_covariances")
    for e, s, v, w in zip(expt, sig, var, vcov):
        print(f"  {e:9.3f}  {s:10.1f}  {v:13.1f}  {w:13.1f}")
    print(f"  PTC gain (linear fit)       {g:.4f} +/- {ge:.4f} e-/ADU   intercept {c0:.1f} ADU^2 (bias pairs give {rv:.1f})")
    print(f"  PTC gain with covariances   {gc:.4f} +/- {gce:.4f} e-/ADU (lags up to 3 pixels added back), intercept {cc0:.1f}")
    print(f"  curved fit, zero-signal     {g0:.4f} +/- {g0e:.4f} e-/ADU")
    print(f"  variance/signal changes by  {droop:+.1f} % from {sig[0]:.0f} to {sig[-1]:.0f} ADU")
    print(f"  ESO QC1 DETMON, same block  {qgain:.5f}   difference {100*(g/qgain-1):+.2f} %")
    print(f"  ESO QC1 DETMON, 2019        {year.mean():.4f} +/- {year.std(ddof=1):.4f} (n={year.size})")
    print(f"  header DET.OUT1.CONAD       {hdr['HIERARCH ESO DET OUT1 CONAD']}")
    print(f"  read noise (clipped)        {ron:.4f} ADU = {ron*g:.3f} e-  (unclipped {ron_noclip:.4f} ADU, {100*(1-keep.mean()):.4f} % clipped)")
    print(f"  ESO QC1 RON_r, same frames  {qron:.5f} ADU   difference {100*(ron/qron-1):+.2f} %")
    print(f"  header DET.OUT1.RON         {hdr['HIERARCH ESO DET OUT1 RON']} (labelled e-)")

p1 = all(abs(r["gain"] / r["qgain"] - 1) < 0.03 for r in results.values())
p2a = all(abs(r["ron_noclip"] / r["qron"] - 1) < 0.03 for r in results.values())
p2b = all(abs(r["ron"] / r["qron"] - 1) < 0.03 for r in results.values())
verdict = {True: "PASS", False: "FAIL"}
print(f"\n{verdict[p1]}  P1  gain within 3 percent of QC1 on both chips")
print(f"{verdict[p2a]}  P2a read noise, no rejection, within 3 percent (criterion as first written)")
print(f"{verdict[p2b]}  P2b read noise after one 5-MAD-sigma clip, within 3 percent")
(OUT / "result.json").write_text(json.dumps({chip: {key: float(r[key]) for key in
    ("gain", "gain_err", "qgain", "ron", "ron_noclip", "qron", "gain_cov", "gain_cov_err")}
    for chip, r in results.items()}, indent=2))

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
grid = fig.add_gridspec(2, 3, width_ratios=[1, 1, 1.15], height_ratios=[3, 1.25])
axes = np.array([[fig.add_subplot(grid[0, 0]), fig.add_subplot(grid[0, 1])],
                 [fig.add_subplot(grid[1, 0]), fig.add_subplot(grid[1, 1])]])
for col, r in enumerate(results.values()):
    ax, low = axes[0, col], axes[1, col]
    x = np.linspace(0, r["sig"].max() * 1.04, 200)
    ax.plot(x / 1000, (x / r["gain"] + r["intercept"]) / 1000, color=NAVY,
            label=f"fit: {r['gain']:.3f} e$^-$/ADU")
    ax.plot(x / 1000, (x / r["qgain"] + r["intercept"]) / 1000, color=GOLD, ls="--",
            label=f"ESO QC1: {r['qgain']:.3f} e$^-$/ADU")
    ax.plot(r["sig"] / 1000, r["var"] / 1000, "o", color=GREY, ms=6, label="flat pairs")
    ax.set_title(f"{r['label']}  ({100*(r['gain']/r['qgain']-1):+.1f} % from QC1)", fontsize=13)
    ax.legend(frameon=False, fontsize=10, loc="upper left")
    model = r["sig"] / r["gain"] + r["intercept"]
    low.axhline(0, color=NAVY, lw=1)
    low.plot(r["sig"] / 1000, 100 * (r["var"] / model - 1), "o", color=GREY, ms=5)
    low.set_ylim(-5, 5)
    low.set_xlabel("signal (kADU)")
noise = fig.add_subplot(grid[:, 2])
for k, r in enumerate(results.values()):
    for key, offset, marker, colour, label in (
        ("ron_noclip", 0.22, "o", NAVY, "unclipped"),
        ("ron", 0.0, "s", GREY, "5-MAD-sigma clipped"),
        ("qron", -0.22, "D", GOLD, "ESO QC1")):
        value = r[key]
        noise.plot(value, k + offset, marker, color=colour, ms=6, label=label if k == 0 else None)
        noise.text(value + 0.18, k + offset, f"{value:.4f}", va="center", fontsize=9)
noise.set_yticks([0, 1], ["chip 1", "chip 2"])
noise.set_ylim(-0.6, 1.9)
noise.set_xlim(0, 10.2)
noise.set_xlabel("read noise (ADU)", fontsize=11)
noise.set_title("Bias-pair read noise", fontsize=12)
noise.legend(frameon=False, fontsize=9, loc="upper left")
axes[0, 0].set_ylabel("variance (kADU$^2$)")
axes[1, 0].set_ylabel("data over\nline (%)", fontsize=11)
fig.suptitle("VLT FORS2 photon transfer from public raw frames, 2019-02-07", fontsize=15)
fig.tight_layout()
fig.savefig(OUT / "astronomy-instrumentation.png")
print(f"script {time.time() - T0:.1f} s")

```

Output as printed:

```text
Installed 20 packages in 521ms

chip 1 (CCID20-14-5-3): 5 biases, 12 flat pairs, 549 boxes of 50x50
  exposure_s  signal_ADU  variance_ADU2  with_covariances
      0.997      3210.4         2688.5         2675.5
      1.999      6318.2         5297.4         5361.3
      1.994      6391.8         5286.7         5273.7
      2.987      9517.6         7931.4         8045.3
      5.004     16124.5        13458.8        13393.3
      6.007     19182.3        16046.7        15965.0
      9.001     28359.9        23511.4        23757.9
     10.007     32239.0        26477.0        27467.6
     10.999     34906.0        28516.1        28747.7
     10.997     35321.0        28760.0        29620.9
     11.982     38266.4        30962.7        32260.7
     13.997     44449.0        35725.1        36521.4
  PTC gain (linear fit)       1.2228 +/- 0.0061 e-/ADU   intercept 84.3 ADU^2 (bias pairs give 7.1)
  PTC gain with covariances   1.1967 +/- 0.0061 e-/ADU (lags up to 3 pixels added back), intercept 1.3
  curved fit, zero-signal     1.1899 +/- 0.0047 e-/ADU
  variance/signal changes by  -3.8 % from 3210 to 44449 ADU
  ESO QC1 DETMON, same block  1.24561   difference -1.83 %
  ESO QC1 DETMON, 2019        1.2428 +/- 0.0121 (n=27)
  header DET.OUT1.CONAD       1.25
  read noise (clipped)        2.6824 ADU = 3.280 e-  (unclipped 3.4943 ADU, 0.0012 % clipped)
  ESO QC1 RON_r, same frames  2.68021 ADU   difference +0.08 %
  header DET.OUT1.RON         2.7 (labelled e-)

chip 2 (CCID20-14-5-6): 5 biases, 12 flat pairs, 456 boxes of 50x50
  exposure_s  signal_ADU  variance_ADU2  with_covariances
      0.997      3157.0         2681.3         2628.0
      1.999      6207.8         5237.0         5245.5
      1.994      6281.8         5251.6         5275.7
      2.987      9350.2         7873.1         7859.1
      5.004     15829.6        13307.0        13680.0
      6.007     18823.8        15825.8        15907.9
      9.001     27803.9        23194.0        23542.9
     10.007     31598.3        26016.5        26075.1
     10.999     34204.4        28076.1        28704.8
     10.997     34610.9        28376.3        28347.9
     11.982     37486.4        30641.1        31102.0
     13.997     43523.6        35254.0        36787.6
  PTC gain (linear fit)       1.2161 +/- 0.0056 e-/ADU   intercept 104.7 ADU^2 (bias pairs give 8.5)
  PTC gain with covariances   1.1918 +/- 0.0072 e-/ADU (lags up to 3 pixels added back), intercept 0.2
  curved fit, zero-signal     1.1784 +/- 0.0037 e-/ADU
  variance/signal changes by  -4.4 % from 3157 to 43524 ADU
  ESO QC1 DETMON, same block  1.22711   difference -0.90 %
  ESO QC1 DETMON, 2019        1.2219 +/- 0.0174 (n=27)
  header DET.OUT1.CONAD       1.25
  read noise (clipped)        2.8977 ADU = 3.524 e-  (unclipped 8.1971 ADU, 0.0045 % clipped)
  ESO QC1 RON_r, same frames  2.90123 ADU   difference -0.12 %
  header DET.OUT1.RON         3.6 (labelled e-)

PASS  P1  gain within 3 percent of QC1 on both chips
FAIL  P2a read noise, no rejection, within 3 percent (criterion as first written)
PASS  P2b read noise after one 5-MAD-sigma clip, within 3 percent
script 9.2 s
```

The regenerated figure was inspected and replaces the page's previous PNG: 1200 by 672 pixels, 107998 bytes, saved without `bbox_inches`. Its data come from this rerun of the recorded inputs.

## Timing interpretation

### 2026-12-04 rework

The original cold-run timing file was recovered and read in this session:

```text
date Fri Dec  4 01:40:00 PST 2026
exit 0
wall_seconds 175
load_before  1:37  up  1:08, 2 users, load averages: 57.69 49.92 44.92
load_after  1:40  up  1:11, 2 users, load averages: 61.34 54.97 47.95
uv 0.13.1 (62faed335 2026-10-13 aarch64-apple-darwin)
```

The 175 s wall measurement covers environment construction plus the first result, starting with an empty run folder, an empty uv cache and no managed Python in that folder. The internal script timers printed earlier cover only the scripts, so they are shorter. The page displays ceil(175/60) = 3 whole minutes. This is the original cold timing, not the later warm probe or plot rerun; no new cold time is claimed.

The original runner saved its locked scripts and package logs. From each cold bench it invoked `uv run --locked --script work/first-light/first_light.py` with `UV_PYTHON_PREFERENCE=only-managed`, `UV_CACHE_DIR=uv-cache`, `UV_PYTHON_INSTALL_DIR=uv-python`, `TMPDIR=tmp`, `MPLCONFIGDIR=cache/mpl`, `XDG_CACHE_HOME=cache`, and `XDG_CONFIG_HOME=cache/config` (absolute resolutions of these relative paths). It precreated the Lightkurve and Astropy cache/config package directories and used an isolated `home/` directory. These settings are recovered provenance, not a claim that the review had verified them earlier. The original lock is retained with the local run; it is not embedded in this public receipt.
