# Solar system and small bodies: Eris recovery receipt

Run on 2026-12-04, macOS 26.2 arm64, Python 3.12.15, from an empty bench folder with an empty uv cache and no installed Python. Verdict: **pass** (P1, P2, P3 and the stated controls). The 3.4-formal-sigma difference in q remains visible; q was not among the original pass criteria.

## Published values

JPL's orbit and ephemeris for (136199) Eris, read by the script only after the search and the fit:

- Small-Body Database, solution 103, 4064 observations from 1954-09-03 to 2026-02-06, osculating elements at JD 2461200.5 TDB. https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=136199&full-prec=true
- Horizons topocentric positions for site I41 at each exposure, and the barycentric state at JD 2458377.5. https://ssd-api.jpl.nasa.gov/doc/horizons.html

The object itself was announced in Brown, Trujillo and Rabinowitz 2005, ApJ 635, L97 (https://arxiv.org/abs/astro-ph/0508633). The linking idea follows HelioLinC (Holman et al. 2018, AJ 156, 135, https://arxiv.org/abs/1805.02638); this is a small independent implementation, not their code. Data: ZTF public science-image PSF catalogues from IRSA (https://irsa.ipac.caltech.edu/Missions/ztf.html; Bellm et al. 2019, https://arxiv.org/abs/1902.01932; Masci et al. 2019, https://arxiv.org/abs/1902.01872).

## What this is and is not

The search region, ZTF field 399, CCD 9, quadrant 4, September and October 2018, was **chosen because it contains Eris**. The search receives detections, times and the observer's position, and nothing about Eris. This is a recovery test of a linker on a known bright object (median r 18.45). It is not a discovery and says nothing about completeness near the survey limit. The injection control adds sources to catalogues, not to images.

## Pass criteria

Written before the search was first run, on 2026-12-03:

```text
# Solar system first light: criteria written before the search was run (2026-12-03)

Target of the recovery test: (136199) Eris, a distant dwarf planet.
Search region (chosen to contain Eris, and said so): ZTF field 399, CCD 9, quadrant 4.
Window: 2018-09-01 to 2018-10-31, zg and zr public science images, infobits = 0,
one image per night (deepest), limiting magnitude > 19.5.
The search is given detections, times and the Earth's position. It is not given
Eris's position, motion, distance or brightness.

P1  The search over barycentric distance 25 to 150 au returns exactly one linked
    track seen on at least 10 distinct nights with rms residual <= 1.0 arcsec.
P2  That track's detections agree with JPL Horizons topocentric positions
    (site I41) with median separation < 0.5 arcsec.
P3  An orbit fitted only to ZTF astrometry (2018 track, extended to later seasons
    by its own predictions) agrees with JPL: barycentric distance at the first
    epoch within 0.5 percent, inclination within 0.05 deg, ascending node within
    0.1 deg, semimajor axis within 5 percent (osculating, same epoch).
Controls: (a) scrambled image times must give no track meeting P1;
    (b) synthetic movers injected into the same detection lists, recovered fraction reported.
```

## Result

| Quantity | Computed | JPL |
| --- | --- | --- |
| Tracks passing the search | 1 (26 nights, rms 0.164 arcsec) | |
| Median separation, 2018 detections at I41 | 0.131 arcsec (max 0.870) | 0 |
| Barycentric distance at JD 2458377.5 | 96.1025 au | 96.1044 au |
| a (au) | 67.93817 +/- 0.00364 | 67.93395 |
| e | 0.43839 +/- 0.00005 | 0.43824 |
| i (deg) | 43.92545 +/- 0.00022 | 43.92583 |
| node (deg) | 36.00489 +/- 0.00009 | 36.00477 |
| argument of perihelion (deg) | 150.73034 +/- 0.02706 | 150.79492 |
| q (au) | 38.15480 +/- 0.00235 | 38.16267 |

Fit: 111 ZTF detections over 7.37 yr, rms 0.118 arcsec, reduced chi2 0.50. The formal errors do not include systematics: q differs by 3.4 and e by 3.0 of them, and the 2018 detections sit on average 0.09 arcsec west and 0.13 arcsec north of JPL. The cause of that offset was not investigated.

Controls: with image times shuffled, three trials gave 0, 0, 0 tracks. Of 100 synthetic movers injected into the same catalogues (each present in each image with probability 0.85), 100 were recovered with no mixed tracks; the one further track in that run is made of the real detections, Eris again.

## How to rerun

Put the four files below in `work/first-light/`, then, from the bench:

```sh
uv run --managed-python --script work/first-light/first_light.py
```

Data go to `data/`. The recorded run used a lock file; the header's cutoff date line was added afterwards, and resolving with it gives exactly the versions installed in that run. The season-by-season extension queries IRSA live, so a later public release can change which images are chosen.

## first_light.py

```python
# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = [
#     "numpy==2.5.5",
#     "scipy==1.18.1",
#     "astropy==8.0.3",
#     "jplephem==2.24",
#     "rebound==5.2.3",
#     "matplotlib==3.11.2",
#     "requests==2.34.2",
# ]
# [tool.uv]
# exclude-newer = "2026-12-04T10:00:00Z"
# ///
"""First light, solar system: recover Eris from public ZTF catalogues without its ephemeris.

usage: uv run --locked --script first_light.py
search.py links movers knowing nothing about Eris; orbit.py then fits an orbit to the ZTF
positions, extends it season by season, and only afterwards asks JPL.
"""
import subprocess
import sys
import time
from pathlib import Path

T0 = time.time()
here = Path(__file__).resolve().parent
data = here.parents[1] / "data" / "ztf"
for script in ("search.py", "orbit.py"):
    subprocess.run([sys.executable, "-u", str(here / script), str(data), str(here)], check=True)
    print(f"{script} finished at {time.time() - T0:.0f} s\n", flush=True)
print(f"first light wall time {time.time() - T0:.0f} s")
```

## ztf.py

```python
"""Public ZTF science-image catalogues from IRSA: query, download, load. No account."""
import io
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import requests
from astropy.io import fits
from astropy.table import Table
from astropy.time import Time
from astropy.coordinates import EarthLocation, get_body_barycentric
import astropy.units as u

SEARCH = "https://irsa.ipac.caltech.edu/ibe/search/ztf/products/sci"
BASE = "https://irsa.ipac.caltech.edu/ibe/data/ztf/products/sci"
PALOMAR = EarthLocation.from_geodetic(243.1402 * u.deg, 33.3572755 * u.deg, 1665.52 * u.m)  # site I41
AU_KM = 149597870.7
SESSION = requests.Session()
SESSION.headers["User-Agent"] = "research-bench/0.1"


def get(url, params=None, tries=8):
    """GET with backoff: IRSA answers 503 for short spells."""
    for k in range(tries):
        try:
            r = SESSION.get(url, params=params, timeout=180)
            r.raise_for_status()
            return r
        except Exception:
            if k == tries - 1:
                raise
            time.sleep(min(60, 5 * 2**k))


def search(**params):
    params["ct"] = "csv"
    text = get(SEARCH, params).text
    return Table.read(text, format="ascii.csv")


def best_per_night(t, start_jd, stop_jd, minmag=19.5):
    """Deepest zg or zr image of each night in a window, quality bits clear."""
    keep = ((t["obsjd"] >= start_jd) & (t["obsjd"] < stop_jd) & (t["infobits"] == 0)
            & ((t["filtercode"] == "zg") | (t["filtercode"] == "zr")) & (t["maglimit"] > minmag))
    t = t[keep]
    night = np.floor(np.asarray(t["obsjd"]) - 0.7).astype(int)    # a Palomar night
    idx = [np.where(night == n)[0][np.argmax(t["maglimit"][night == n])] for n in np.unique(night)]
    return t[idx]


def url_of(row, suffix="psfcat.fits"):
    s = str(row["filefracday"])
    name = (f"ztf_{s}_{int(row['field']):06d}_{row['filtercode']}_c{int(row['ccdid']):02d}"
            f"_{row['imgtypecode']}_q{int(row['qid'])}_{suffix}")
    return f"{BASE}/{s[:4]}/{s[4:8]}/{s[8:]}/{name}", name


def download(images, outdir):
    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    def one(row):
        url, name = url_of(row)
        path = outdir / name
        if not path.exists():
            part = path.with_suffix(".part")
            part.write_bytes(get(url).content)
            part.rename(path)
        return path

    with ThreadPoolExecutor(3) as ex:
        return list(ex.map(one, images))


def unit(ra, dec):
    ra, dec = np.radians(ra), np.radians(dec)
    return np.stack([np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)], axis=-1)


def load(images, paths, snr_min=5.0):
    """One flat record array of detections, with mid-exposure TDB time and observer position (au, ICRS)."""
    mid = Time(np.asarray(images["obsjd"]) + np.asarray(images["exptime"]) / 2 / 86400, format="jd", scale="utc")
    earth = get_body_barycentric("earth", mid, ephemeris="builtin").xyz.to_value(u.au).T
    topo = PALOMAR.get_gcrs_posvel(mid)[0].xyz.to_value(u.au).T
    obs = earth + topo
    out = []
    for i, (row, path) in enumerate(zip(images, paths)):
        with fits.open(path, memmap=False) as h:
            zp = h[0].header["MAGZP"]
            d = h[1].data
            m = (d["snr"] >= snr_min) & (d["flags"] == 0)
            rec = np.zeros(m.sum(), dtype=[("img", "i4"), ("t", "f8"), ("utc", "f8"), ("ra", "f8"), ("dec", "f8"),
                                           ("mag", "f4"), ("snr", "f4"), ("seeing", "f4"), ("band", "U2"),
                                           ("obs", "f8", 3)])
            rec["img"], rec["t"], rec["utc"] = i, mid.tdb.jd[i], mid.utc.jd[i]
            rec["ra"], rec["dec"] = d["ra"][m], d["dec"][m]
            rec["mag"], rec["snr"] = d["mag"][m] + zp, d["snr"][m]
            rec["seeing"], rec["band"], rec["obs"] = row["seeing"], row["filtercode"], obs[i]
            out.append(rec)
    return np.concatenate(out)


def stationary(det, radius_arcsec=1.5, min_gap_days=0.5):
    """True where another detection sits within radius_arcsec on a different night."""
    from scipy.spatial import cKDTree
    x = unit(det["ra"], det["dec"])
    tree = cKDTree(x)
    pairs = tree.query_pairs(np.radians(radius_arcsec / 3600), output_type="ndarray")
    far = np.abs(det["t"][pairs[:, 0]] - det["t"][pairs[:, 1]]) > min_gap_days
    flag = np.zeros(len(det), bool)
    flag[pairs[far].ravel()] = True
    return flag
```

## search.py

```python
"""Blind search for slow, distant movers in one ZTF quadrant over one autumn.

Heliocentric-transform linking in the spirit of HelioLinC (Holman et al. 2018, AJ 156, 135):
assume a barycentric distance, move every unexplained detection to the barycentre at that
distance, and look for sets of detections that then move uniformly. The search sees only
detections, times and the observer's position.
"""
import json
import sys
import time
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares
from scipy.spatial import cKDTree

import ztf

T0 = time.time()
DATA = Path(sys.argv[1] if len(sys.argv) > 1 else "data/ztf")
OUT = Path(sys.argv[2] if len(sys.argv) > 2 else "work/first-light")
OUT.mkdir(parents=True, exist_ok=True)
GM = 2.9591220828559093e-4            # au^3 d^-2, Sun
AS = 180 / np.pi * 3600               # arcsec per radian
FIELD, CCD, QID = 399, 9, 4
START, STOP = 2458362.5, 2458423.5    # 2018-09-01 to 2018-11-01 UT
D_MIN, D_MAX, GSTEP = 25.0, 150.0, 2.0e-4
MIN_NIGHTS, MAX_RMS = 10, 1.0


def tangent_basis(ra0, dec0):
    c = ztf.unit(ra0, dec0)
    east = np.array([-np.sin(np.radians(ra0)), np.cos(np.radians(ra0)), 0.0])
    north = np.cross(c, east)
    return c, east, north


def helio(det_u, det_obs, gamma, basis):
    """Tangent-plane position (rad) of each detection as seen from the barycentre, if at distance 1/gamma."""
    c, e, n = basis
    gamma = np.atleast_1d(gamma)
    b = np.einsum("ij,ij->i", det_obs, det_u)
    rho = -b + np.sqrt(b * b - np.einsum("ij,ij->i", det_obs, det_obs) + 1.0 / gamma**2)
    x = (det_obs + rho[:, None] * det_u) * gamma[:, None]
    w = x @ c
    return np.stack([(x @ e) / w, (x @ n) / w], axis=1)


def fit_track(idx, g0, u, obs, t, tref, basis):
    """Least squares for (x0, y0, vx, vy, gamma); returns parameters and residuals in arcsec."""
    def res(q):
        p = helio(u[idx], obs[idx], np.full(len(idx), q[4] * 1e-2), basis)
        return ((p - q[None, 0:2] * 1e-3 - q[None, 2:4] * 1e-5 * (t[idx] - tref)[:, None]) * AS).ravel()

    p = helio(u[idx], obs[idx], np.full(len(idx), g0), basis)
    a = np.vstack([np.ones(len(idx)), t[idx] - tref]).T
    coef = np.linalg.lstsq(a, p, rcond=None)[0]
    q0 = np.r_[coef[0] / 1e-3, coef[1] / 1e-5, g0 / 1e-2]
    sol = least_squares(res, q0)
    return sol.x, sol.fun.reshape(-1, 2)


def search(det, verbose=False):
    """det: detections not explained by anything stationary. Returns accepted tracks."""
    u = ztf.unit(det["ra"], det["dec"])
    obs, t = det["obs"], det["t"]
    basis = tangent_basis(np.median(det["ra"]), np.median(det["dec"]))
    tref = 0.5 * (t.min() + t.max())
    imgs = np.unique(det["img"])
    members = {i: np.where(det["img"] == i)[0] for i in imgs}
    when = {i: t[members[i][0]] for i in imgs}
    combos = [(i, j) for i in imgs for j in imgs if 1.5 <= when[j] - when[i] <= 12.0]
    night = np.floor(det["utc"] - 0.7).astype(int)
    candidates = []
    for gamma in np.arange(1 / D_MAX, 1 / D_MIN + GSTEP, GSTEP):
        d = 1 / gamma
        wmax = np.sqrt(2 * GM / d) / d                      # fastest bound orbit, rad/day
        pos = helio(u, obs, np.full(len(det), gamma), basis)
        trees = {i: cKDTree(pos[members[i]]) for i in imgs}
        a_idx, b_idx = [], []
        for i, j in combos:
            dt = when[j] - when[i]
            hits = trees[j].query_ball_point(pos[members[i]], wmax * dt)
            for k, h in enumerate(hits):
                if h:
                    a_idx.append(np.full(len(h), members[i][k]))
                    b_idx.append(members[j][h])
        if not a_idx:
            continue
        a_idx, b_idx = np.concatenate(a_idx), np.concatenate(b_idx)
        vel = (pos[b_idx] - pos[a_idx]) / (t[b_idx] - t[a_idx])[:, None]
        p0 = pos[a_idx] - vel * (t[a_idx] - tref)[:, None]
        state = np.hstack([p0, vel * 20.0]) * AS            # arcsec; velocity as drift over 20 d
        tree = cKDTree(state)
        count = tree.query_ball_point(state, 20.0, return_length=True, workers=-1)
        used = np.zeros(len(state), bool)
        for s in np.argsort(-count):
            if count[s] < 12:
                break
            if used[s]:
                continue
            near = tree.query_ball_point(state[s], 20.0)
            used[near] = True
            ids = np.unique(np.r_[a_idx[near], b_idx[near]])
            if np.unique(night[ids]).size >= 6:
                candidates.append((count[s], gamma, ids, state[s] / AS))
    candidates.sort(key=lambda c: -c[0])
    if verbose:
        print(f"  raw clusters to refine: {len(candidates)}")
    tracks, claimed = [], []
    for score, gamma, ids, st in candidates:
        if any(np.isin(ids, c).mean() > 0.5 for c in claimed):
            continue
        # start from the best detection per image nearest the cluster's line, then grow
        g = gamma
        p = helio(u[ids], obs[ids], np.full(len(ids), g), basis)
        off = np.linalg.norm(p - st[None, 0:2] - st[None, 2:4] / 20.0 * (t[ids] - tref)[:, None], axis=1) * AS
        ids = ids[off < 30]
        sel = np.array([], int)
        for tol in (25.0, 8.0, 3.0, 2.0, 2.0):
            if np.unique(det["img"][ids]).size < 4:
                break
            q, r = fit_track(ids, g, u, obs, t, tref, basis)
            g = q[4] * 1e-2
            pos = helio(u, obs, np.full(len(det), g), basis)
            off = np.linalg.norm(pos - q[None, 0:2] * 1e-3 - q[None, 2:4] * 1e-5 * (t - tref)[:, None], axis=1) * AS
            ids = np.array([members[i][np.argmin(off[members[i]])] for i in imgs
                            if off[members[i]].min() < tol], int)
            sel = ids
        if np.unique(det["img"][ids]).size < 4:
            continue
        q, r = fit_track(sel, g, u, obs, t, tref, basis)
        rms = np.sqrt(np.mean(np.sum(r**2, axis=1)))
        nn = np.unique(night[sel]).size
        if nn >= MIN_NIGHTS and rms <= MAX_RMS and not any(np.isin(sel, c["ids"]).mean() > 0.5 for c in tracks):
            gam = q[4] * 1e-2
            speed = np.hypot(q[2], q[3]) * 1e-5
            tracks.append(dict(ids=sel, nights=nn, rms=float(rms), distance_au=float(1 / gam),
                               rate_arcsec_day=float(speed * AS), vx=float(q[2] * 1e-5 * AS),
                               vy=float(q[3] * 1e-5 * AS), tref=float(tref)))
            claimed.append(sel)
    return tracks


def inject(det, rng, n=100, efficiency=0.85, noise_arcsec=0.15):
    """Add synthetic bound movers to the real detection list; return the new list and truth labels."""
    imgs = np.unique(det["img"])
    first = {i: det[det["img"] == i][0] for i in imgs}
    basis = tangent_basis(np.median(det["ra"]), np.median(det["dec"]))
    c, e, nvec = basis
    tref = 0.5 * (det["t"].min() + det["t"].max())
    half = np.radians(0.30)
    extra, label = [], []
    for k in range(n):
        d = 1 / rng.uniform(1 / 140, 1 / 28)
        w = rng.uniform(0.35, 0.9) * np.sqrt(GM / d) / d * rng.choice([1.0, 1.2])
        ang = rng.uniform(0, 2 * np.pi)
        p0 = rng.uniform(-half, half, 2)
        for i in imgs:
            if rng.random() > efficiency:
                continue
            f = first[i]
            p = p0 + w * np.array([np.cos(ang), np.sin(ang)]) * (f["t"] - tref)
            x = c + p[0] * e + p[1] * nvec
            x = x / np.linalg.norm(x) * d
            v = x - f["obs"]
            v /= np.linalg.norm(v)
            ra = np.degrees(np.arctan2(v[1], v[0])) % 360
            dec = np.degrees(np.arcsin(v[2]))
            rec = f.copy()
            rec["ra"] = ra + rng.normal(0, noise_arcsec) / 3600 / np.cos(np.radians(dec))
            rec["dec"] = dec + rng.normal(0, noise_arcsec) / 3600
            extra.append(rec)
            label.append(k)
    new = np.concatenate([det, np.array(extra, dtype=det.dtype)])
    truth = np.r_[np.full(len(det), -1), label]
    return new, truth


if __name__ == "__main__":
    images = ztf.search(WHERE=f"field={FIELD} AND ccdid={CCD} AND qid={QID} AND obsjd BETWEEN {START} AND {STOP}")
    images = ztf.best_per_night(images, START, STOP)
    paths = ztf.download(images, DATA)
    images.write(OUT / "images_2018.csv", format="ascii.csv", overwrite=True)
    det = ztf.load(images, paths)
    t_data = time.time()
    flag = ztf.stationary(det)
    moving = det[~flag]
    print(f"images {len(images)} ({sum(images['filtercode']=='zr')} zr, {sum(images['filtercode']=='zg')} zg), "
          f"median limiting mag {np.median(images['maglimit']):.2f}")
    print(f"detections S/N>=5: {len(det)}; not repeated at the same place on another night: {len(moving)}")
    tracks = search(moving, verbose=True)
    t_search = time.time()
    print(f"search over {D_MIN:.0f}-{D_MAX:.0f} au: {len(tracks)} track(s) with >= {MIN_NIGHTS} nights and rms <= {MAX_RMS} arcsec")
    out = []
    for k, tr in enumerate(tracks):
        s = moving[tr["ids"]]
        s = s[np.argsort(s["t"])]
        mr = s["mag"][s["band"] == "zr"]
        mg = s["mag"][s["band"] == "zg"]
        print(f" track {k+1}: {tr['nights']} nights, rms {tr['rms']:.3f} arcsec, barycentric distance {tr['distance_au']:.2f} au, "
              f"rate {tr['rate_arcsec_day']:.3f} arcsec/day, median r {np.median(mr) if mr.size else np.nan:.2f}, "
              f"median g {np.median(mg) if mg.size else np.nan:.2f}")
        out.append({**{k2: v for k2, v in tr.items() if k2 != "ids"},
                    "detections": [dict(utc=float(x["utc"]), tdb=float(x["t"]), ra=float(x["ra"]), dec=float(x["dec"]),
                                        mag=float(x["mag"]), snr=float(x["snr"]), band=str(x["band"]),
                                        seeing=float(x["seeing"]), obs=[float(v) for v in x["obs"]]) for x in s]})

    # control (a): the same detections with the image times shuffled
    rng = np.random.default_rng(20261203)
    imgs = np.unique(moving["img"])
    first = {i: moving[moving["img"] == i][0] for i in imgs}
    nulls = []
    for trial in range(3):
        perm = dict(zip(imgs, rng.permutation(imgs)))
        s = moving.copy()
        for i in imgs:
            m = moving["img"] == i
            for key in ("t", "utc", "obs"):
                s[key][m] = first[perm[i]][key]
        nulls.append(len(search(s)))
    print(f"control, image times shuffled, 3 trials: tracks passing = {nulls}")

    # control (b): injection and recovery
    new, truth = inject(moving, rng, n=100)
    found = search(new)
    recovered, spurious = set(), 0
    for tr in found:
        lab = truth[tr["ids"]]
        vals, counts = np.unique(lab[lab >= 0], return_counts=True)
        if vals.size and counts.max() >= 0.8 * len(lab):
            recovered.add(int(vals[np.argmax(counts)]))
        elif (lab >= 0).sum() > 0:
            spurious += 1
    real_again = sum(1 for tr in found if (truth[tr["ids"]] < 0).all())
    print(f"control, 100 synthetic movers injected (detected per image with p=0.85): recovered {len(recovered)}/100, "
          f"mixed-up tracks {spurious}, tracks made only of real detections {real_again}")
    json.dump(dict(images=len(images), detections=int(len(det)), unexplained=int(len(moving)), tracks=out,
                   null_tracks=nulls, injected=100, recovered=len(recovered), spurious=spurious,
                   data_seconds=t_data - T0, search_seconds=t_search - t_data), open(OUT / "search.json", "w"), indent=1)
    print(f"data {t_data-T0:.1f} s, search {t_search-t_data:.1f} s, with controls {time.time()-T0:.1f} s")
```

## orbit.py

```python
"""Fit an orbit to the ZTF astrometry alone, extend it season by season, then compare with JPL.

Dynamics: barycentric test particle; Sun (with the four inner planets' mass) and the four giant
planets started from JPL DE440s and integrated with REBOUND IAS15. Light time applied.
"""
import json
import re
import sys
import time
from pathlib import Path

import numpy as np
import rebound
import requests
from jplephem.spk import SPK
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
import matplotlib
matplotlib.use("Agg")
import matplotlib as mpl
import matplotlib.pyplot as plt
from astropy.time import Time

import ztf

T0 = time.time()
DATA = Path(sys.argv[1] if len(sys.argv) > 1 else "data/ztf")
OUT = Path(sys.argv[2] if len(sys.argv) > 2 else "work/first-light")
DE_URL = "https://naif.jpl.nasa.gov/pub/naif/generic_kernels/spk/planets/de440s.bsp"
GM_URL = "https://naif.jpl.nasa.gov/pub/naif/generic_kernels/pck/gm_de440.tpc"
AU_KM, DAY = 149597870.7, 86400.0
C = 299792.458 * DAY / AU_KM
AS = 180 / np.pi * 3600

de_path = DATA.parent / "de440s.bsp"
if not de_path.exists():
    de_path.write_bytes(ztf.get(DE_URL).content)
kernel = SPK.open(str(de_path))
gm_text = ztf.get(GM_URL).text
GM = {i: float(re.search(rf"BODY{i}_GM\s*=\s*\(\s*([0-9.E+D-]+)", gm_text).group(1).replace("D", "E"))
      * DAY**2 / AU_KM**3 for i in (1, 2, 3, 4, 5, 6, 7, 8, 10)}


def body(i, jd):
    r, v = kernel[0, i].compute_and_differentiate(jd)
    return r / AU_KM, v / AU_KM


def propagate(state, epoch, times):
    """Barycentric position and velocity of the test particle at the requested TDB Julian dates."""
    pos, vel = np.zeros((len(times), 3)), np.zeros((len(times), 3))
    for sign in (1, -1):
        sel = np.where(sign * (times - epoch) >= 0)[0] if sign > 0 else np.where(times < epoch)[0]
        if not sel.size:
            continue
        sel = sel[np.argsort(sign * times[sel])]
        sim = rebound.Simulation()
        sim.G = 1.0
        for i, m in ((10, GM[10] + GM[1] + GM[2] + GM[3] + GM[4]), (5, GM[5]), (6, GM[6]), (7, GM[7]), (8, GM[8])):
            r, v = body(i, epoch)
            sim.add(m=m, x=r[0], y=r[1], z=r[2], vx=v[0], vy=v[1], vz=v[2])
        sim.N_active = 5
        sim.add(m=0.0, x=state[0], y=state[1], z=state[2], vx=state[3], vy=state[4], vz=state[5])
        sim.integrator = "ias15"
        sim.dt = sign * 10.0
        for k in sel:
            sim.integrate(times[k] - epoch)
            p = sim.particles[5]
            pos[k], vel[k] = (p.x, p.y, p.z), (p.vx, p.vy, p.vz)
    return pos, vel


def predict(state, epoch, det):
    """Unit vectors from the observer to the object, light time corrected."""
    pos, vel = propagate(state, epoch, det["t"])
    tau = np.linalg.norm(pos - det["obs"], axis=1) / C
    d = pos - vel * tau[:, None] - det["obs"]
    return d / np.linalg.norm(d, axis=1)[:, None]


def offsets(state, epoch, det):
    """(observed - predicted) in arcsec, east and north."""
    p = predict(state, epoch, det)
    o = ztf.unit(det["ra"], det["dec"])
    ra, dec = np.radians(det["ra"]), np.radians(det["dec"])
    east = np.stack([-np.sin(ra), np.cos(ra), np.zeros_like(ra)], 1)
    north = np.stack([-np.sin(dec) * np.cos(ra), -np.sin(dec) * np.sin(ra), np.cos(dec)], 1)
    d = o - p
    return np.stack([(d * east).sum(1), (d * north).sum(1)], 1) * AS


def sigma(det):
    return np.hypot(0.07, 0.6 * det["seeing"] / det["snr"])


SCALE = np.array([1.0, 1.0, 1.0, 1e-4, 1e-4, 1e-4])


def fit(det, guess, epoch, radial_prior=False, max_nfev=60):
    def res(q):
        r = (offsets(q * SCALE, epoch, det) / sigma(det)[:, None]).ravel()
        if radial_prior:                     # a two-month arc does not fix the line-of-sight speed
            x, v = q[:3] * SCALE[:3], q[3:] * SCALE[3:]
            vr = x @ v / np.linalg.norm(x)
            r = np.r_[r, vr / (0.5 * np.sqrt(GM[10] / np.linalg.norm(x)))]
        return r

    sol = least_squares(res, guess / SCALE, max_nfev=max_nfev, diff_step=1e-7)
    cov = np.linalg.pinv(sol.jac.T @ sol.jac)
    chi2r = np.sum(sol.fun**2) / max(sol.fun.size - 6, 1)
    return sol.x * SCALE, cov * np.outer(SCALE, SCALE), chi2r


def position_sigma(state, cov, epoch, det):
    """Largest 1-sigma axis of the predicted position, arcsec, per row of det."""
    base = predict(state, epoch, det)
    jac = []
    w, vec = np.linalg.eigh(cov)
    for k in range(6):                       # propagate along covariance eigenvectors
        step = vec[:, k] * np.sqrt(max(w[k], 0))
        jac.append((predict(state + step, epoch, det) - base) * AS)
    c = np.einsum("kni,knj->nij", np.array(jac), np.array(jac))
    return np.sqrt(np.linalg.eigvalsh(c)[:, -1])


# ---- 1. the 2018 track from the blind search
found = json.load(open(OUT / "search.json"))
assert len(found["tracks"]) == 1, "expected one track"
tr = found["tracks"][0]
arc = np.zeros(len(tr["detections"]), dtype=[("t", "f8"), ("utc", "f8"), ("ra", "f8"), ("dec", "f8"),
                                              ("mag", "f4"), ("snr", "f4"), ("seeing", "f4"), ("band", "U2"),
                                              ("obs", "f8", 3), ("season", "i4")])
for i, d in enumerate(tr["detections"]):
    arc[i] = (d["tdb"], d["utc"], d["ra"], d["dec"], d["mag"], d["snr"], d["seeing"], d["band"], d["obs"], 2018)
epoch = float(np.round(arc["t"].mean())) + 0.5
mid = np.argmin(np.abs(arc["t"] - epoch))
d0 = tr["distance_au"]
n = ztf.unit(arc["ra"][mid], arc["dec"][mid])
x0 = arc["obs"][mid] + d0 * n                 # observer plus range, then scaled to distance d0
x0 *= d0 / np.linalg.norm(x0)
n0 = x0 / d0
ra0, dec0 = np.arctan2(n0[1], n0[0]), np.arcsin(n0[2])
east = np.array([-np.sin(ra0), np.cos(ra0), 0])
north = np.cross(n0, east)
v0 = d0 * (tr["vx"] * east + tr["vy"] * north) / AS
guess = np.r_[x0, v0]
state, cov, chi2r = fit(arc, guess, epoch, radial_prior=True, max_nfev=200)
rms = np.sqrt(np.mean(offsets(state, epoch, arc) ** 2) * 2)
r18 = np.linalg.norm(state[:3])
print(f"2018 arc: {len(arc)} detections, {np.ptp(arc['t']):.0f} d, rms {rms:.3f} arcsec, barycentric distance {r18:.2f} au")

# ---- 2. extend: each later season is searched where the current orbit says to look
history = []
for year in range(2019, 2026):
    start, stop = Time(f"{year}-07-01").jd, Time(f"{year + 1}-02-01").jd
    probe = arc[:1].copy()
    probe["t"] = Time(f"{year}-10-15").tdb.jd
    probe["obs"] = ztf.get_body_barycentric("earth", Time(f"{year}-10-15"), ephemeris="builtin").xyz.to_value("au")
    u = predict(state, epoch, probe)[0]
    ra_p, dec_p = np.degrees(np.arctan2(u[1], u[0])) % 360, np.degrees(np.arcsin(u[2]))
    images = ztf.search(POS=f"{ra_p:.4f},{dec_p:.4f}")
    images = ztf.best_per_night(images, start, stop)
    images = images[np.argsort(-images["maglimit"])][:24]
    images = images[np.argsort(images["obsjd"])]
    if len(images) < 6:
        print(f"{year}: only {len(images)} usable nights, skipped")
        continue
    det = ztf.load(images, ztf.download(images, DATA))
    det = det[~ztf.stationary(det)]
    one = np.array([det[det["img"] == i][0] for i in np.unique(det["img"])], dtype=det.dtype)
    ps = position_sigma(state, cov, epoch, one)
    radius = np.clip(5 * ps.max(), 6.0, 1200.0)
    full = np.zeros(len(det), dtype=arc.dtype)
    for key in det.dtype.names:
        if key in arc.dtype.names:
            full[key] = det[key]
    full["season"] = year
    off = offsets(state, epoch, full)
    near = np.hypot(*off.T) < radius
    typical = {b: np.median(arc["mag"][arc["band"] == b]) for b in ("zg", "zr")}
    near &= np.abs(full["mag"] - np.array([typical[b] for b in full["band"]])) < 0.5
    cand = np.where(near)[0]
    img = det["img"]

    def matches(s, o, tol):
        """one detection per image, nearest to the predicted position"""
        r = np.hypot(*o.T)
        out = []
        for i in np.unique(img[cand]):
            m = cand[img[cand] == i]
            k = m[np.argmin(r[m])]
            if r[k] < tol:
                out.append(k)
        return np.array(out, int)

    # seeds whose offset is shared, to first order, by detections on other nights
    tree = cKDTree(off[cand])
    support = np.array([np.unique(img[cand[tree.query_ball_point(off[k], max(8.0, 0.15 * np.hypot(*off[k])))]]).size
                        for k in cand])
    best = None
    for k in cand[np.argsort(-support)][:60]:
        s, cv, _ = fit(np.r_[arc, full[k:k + 1]], state, epoch, radial_prior=True, max_nfev=25)
        o = offsets(s, epoch, full)
        got = matches(s, o, 8.0)
        if got.size < 4:
            continue
        s, cv, _ = fit(np.r_[arc, full[got]], s, epoch, radial_prior=True, max_nfev=40)
        o = offsets(s, epoch, full)
        got = matches(s, o, 1.5)
        if best is None or got.size > best[0].size:
            best = (got, s)
        if got.size >= 0.7 * len(images):
            break
    if best is None or best[0].size < 5:
        print(f"{year}: no consistent set found ({len(images)} images, search radius {radius:.0f} arcsec)")
        continue
    got, s = best
    arc_new = np.r_[arc, full[got]]
    prior = np.ptp(arc_new["t"]) < 400
    state, cov, chi2r = fit(arc_new, s, epoch, radial_prior=prior, max_nfev=200)
    r = np.hypot(*offsets(state, epoch, arc_new).T)
    keep = r < np.maximum(4 * sigma(arc_new), 0.6)
    arc = arc_new[keep]
    state, cov, chi2r = fit(arc, state, epoch, radial_prior=prior, max_nfev=200)
    rms = np.sqrt(np.mean(np.sum(offsets(state, epoch, arc) ** 2, 1)))
    history.append((year, float(radius), int(got.size), len(images)))
    print(f"{year}: search radius {radius:6.1f} arcsec, matched {got.size:2d} of {len(images):2d} nights; "
          f"arc {np.ptp(arc['t'])/365.25:4.2f} yr, {len(arc):3d} detections, rms {rms:.3f} arcsec")
t_fit = time.time()

# ---- 3. compare with JPL (only now is anything about the true orbit read)
sbdb = requests.get("https://ssd-api.jpl.nasa.gov/sbdb.api", params={"sstr": "136199", "full-prec": "true"},
                    timeout=120).json()
orb = sbdb["orbit"]
pub = {el["name"]: (float(el["value"]), float(el["sigma"])) for el in orb["elements"]}
ep_pub = float(orb["epoch"])


def elements(st):
    pos, vel = propagate(st, epoch, np.array([ep_pub]))
    sr, sv = body(10, ep_pub)
    r, v = pos[0] - sr, vel[0] - sv
    ob = np.radians(84381.448 / 3600)
    rot = np.array([[1, 0, 0], [0, np.cos(ob), np.sin(ob)], [0, -np.sin(ob), np.cos(ob)]])
    r, v = rot @ r, rot @ v
    mu = GM[10]
    h = np.cross(r, v)
    ev = np.cross(v, h) / mu - r / np.linalg.norm(r)
    a = 1 / (2 / np.linalg.norm(r) - v @ v / mu)
    node = np.cross([0, 0, 1], h)
    inc = np.degrees(np.arccos(h[2] / np.linalg.norm(h)))
    om = np.degrees(np.arctan2(node[1], node[0])) % 360
    w = np.degrees(np.arccos(node @ ev / np.linalg.norm(node) / np.linalg.norm(ev)))
    if ev[2] < 0:
        w = 360 - w
    ecc = np.linalg.norm(ev)
    return np.array([a, ecc, inc, om, w, a * (1 - ecc)])


val = elements(state)
w_, vec = np.linalg.eigh(cov)
jac = np.array([elements(state + vec[:, k] * np.sqrt(max(w_[k], 0))) - val for k in range(6)])
err = np.sqrt((jac**2).sum(0) * max(chi2r, 1.0))
print(f"\nfit: {len(arc)} detections over {np.ptp(arc['t'])/365.25:.2f} yr, rms {rms:.3f} arcsec, reduced chi2 {chi2r:.2f}")
print(f"heliocentric ecliptic J2000 elements at JD {ep_pub} TDB (JPL solution {orb['orbit_id']}, "
      f"{orb['n_obs_used']} observations {orb['first_obs']} to {orb['last_obs']})")
table = {}
for name, key, v, s in zip(("a (au)", "e", "i (deg)", "node (deg)", "peri (deg)", "q (au)"),
                           ("a", "e", "i", "om", "w", "q"), val, err):
    p, ps_ = pub[key]
    table[key] = dict(computed=float(v), sigma=float(s), jpl=p, jpl_sigma=ps_)
    print(f"  {name:11s} computed {v:12.5f} +/- {s:9.5f}   JPL {p:12.5f}   diff {v-p:+10.5f} ({(v-p)/s:+5.1f} sigma)")

r = requests.get("https://ssd.jpl.nasa.gov/api/horizons.api", timeout=180, params=dict(
    format="text", COMMAND="'136199;'", CENTER="'500@0'", EPHEM_TYPE="'VECTORS'", TLIST=f"'{epoch}'",
    OUT_UNITS="'AU-D'", VEC_TABLE="'2'", REF_PLANE="'FRAME'", CSV_FORMAT="'YES'", OBJ_DATA="'NO'"))
hz = np.array([float(x) for x in r.text.split("$$SOE")[1].split("$$EOE")[0].strip().split(",")[2:8]])
pos, _ = propagate(state, epoch, np.array([epoch]))
dist, dist_jpl = np.linalg.norm(pos[0]), np.linalg.norm(hz[:3])
print(f"barycentric distance at JD {epoch}: computed {dist:.4f} au, JPL Horizons {dist_jpl:.4f} au "
      f"({100*(dist/dist_jpl-1):+.3f} %)")
p3 = (abs(dist / dist_jpl - 1) < 0.005 and abs(val[2] - pub["i"][0]) < 0.05
      and abs(val[3] - pub["om"][0]) < 0.1 and abs(val[0] / pub["a"][0] - 1) < 0.05)
print("PASS P3 orbit agrees with JPL within the stated tolerances:", bool(p3))

# P2: the blind track against the JPL ephemeris, topocentric, at the exposure times
det18 = tr["detections"]
tlist = " ".join(f"{d['utc']:.7f}" for d in det18)
r = requests.post("https://ssd.jpl.nasa.gov/api/horizons_file.api", timeout=180, data={"format": "text"}, files={
    "input": ("q.txt", "!$$SOF\nCOMMAND='136199;'\nCENTER='I41'\nMAKE_EPHEM='YES'\nEPHEM_TYPE='OBSERVER'\n"
              "TLIST_TYPE='JD'\nTIME_TYPE='UT'\nQUANTITIES='1'\nANG_FORMAT='DEG'\nEXTRA_PREC='YES'\n"
              "CSV_FORMAT='YES'\nOBJ_DATA='NO'\nTLIST=\n" + "\n".join(f"'{d['utc']:.7f}'" for d in det18) + "\n")})
body_ = r.text.split("$$SOE")[1].split("$$EOE")[0].strip().splitlines()
assert len(body_) == len(det18), r.text[:2000]
jpl = np.array([[float(l.split(",")[3]), float(l.split(",")[4])] for l in body_])
obs_ = np.array([[d["ra"], d["dec"]] for d in det18])
dx = (obs_[:, 0] - jpl[:, 0]) * np.cos(np.radians(jpl[:, 1])) * 3600
dy = (obs_[:, 1] - jpl[:, 1]) * 3600
sep = np.hypot(dx, dy)
p2 = np.median(sep) < 0.5
print(f"blind 2018 track minus JPL Horizons at I41: median separation {np.median(sep):.3f} arcsec, "
      f"max {sep.max():.3f}; mean offset east {dx.mean():+.3f}, north {dy.mean():+.3f}")
print("PASS P1 exactly one track:", len(found["tracks"]) == 1)
print("PASS P2 median separation from JPL below 0.5 arcsec:", bool(p2))

res = offsets(state, epoch, arc)
json.dump(dict(elements=table, distance=dist, distance_jpl=float(dist_jpl), n=int(len(arc)),
               arc_years=float(np.ptp(arc["t"]) / 365.25), rms=float(rms), chi2r=float(chi2r),
               history=history, median_sep_2018=float(np.median(sep)), max_sep_2018=float(sep.max()),
               passed=[len(found["tracks"]) == 1, bool(p2), bool(p3)], sbdb_orbit_id=orb["orbit_id"],
               sbdb_epoch=ep_pub), open(OUT / "orbit.json", "w"), indent=1)
np.savez(OUT / "arc.npz", arc=arc, res=res, state=state, epoch=epoch)

# ---- figure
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
images = ztf.search(WHERE="field=399 AND ccdid=9 AND qid=4 AND obsjd BETWEEN 2458362.5 AND 2458423.5")
images = ztf.best_per_night(images, 2458362.5, 2458423.5)
det = ztf.load(images, ztf.download(images, DATA))
det = det[~ztf.stationary(det)]
fig, (a, b) = plt.subplots(1, 2, gridspec_kw={"width_ratios": [1.25, 1]})
a.plot(det["ra"], det["dec"], ".", ms=1.6, color=GREY, alpha=0.55, label=f"{len(det):,} unexplained detections")
a.plot(jpl[:, 0], jpl[:, 1], "-", color=GOLD, lw=5, alpha=0.8, label="JPL Horizons path of Eris")
a.plot(obs_[:, 0], obs_[:, 1], "o", ms=3.8, color=NAVY, label=f"blind linked track, {len(det18)} nights")
a.set_xlim(det["ra"].max() + 0.02, det["ra"].min() - 0.02)
a.set_ylim(det["dec"].min() - 0.02, det["dec"].max() + 0.30)
a.set_xlabel("right ascension (deg)")
a.set_ylabel("declination (deg)")
a.legend(frameon=False, fontsize=10, loc="upper right")
a.set_title("one ZTF quadrant, Sep to Oct 2018", fontsize=12)
th = np.linspace(0, 2 * np.pi, 200)
b.plot(0.5 * np.cos(th), 0.5 * np.sin(th), color=GREY, lw=0.8, ls=":")
b.plot(0, 0, "+", ms=18, mew=2.5, color=GOLD, label="JPL position")
b.plot(dx, dy, "o", ms=5, color=NAVY, label="ZTF detection minus JPL")
b.set_aspect("equal")
lim = 1.1 * max(np.abs(dx).max(), np.abs(dy).max(), 0.55)   # every detection stays on the panel
b.set_xlim(lim, -lim)
b.set_ylim(-lim, lim * 1.35)
b.set_xlabel("east offset (arcsec)")
b.set_ylabel("north offset (arcsec)")
b.legend(frameon=False, fontsize=10, loc="upper right")
b.set_title(f"median separation {np.median(sep):.2f} arcsec", fontsize=12)
el = table
fig.suptitle("Eris recovered from public ZTF catalogues without its ephemeris", fontsize=15)
fig.text(0.5, 0.012, f"orbit from {len(arc)} ZTF positions, {np.ptp(arc['t'])/365.25:.1f} yr:  "
         f"a = {el['a']['computed']:.2f} au (JPL {el['a']['jpl']:.2f}),  e = {el['e']['computed']:.4f} ({el['e']['jpl']:.4f}),  "
         f"i = {el['i']['computed']:.3f} deg ({el['i']['jpl']:.3f})", ha="center", fontsize=11)
fig.tight_layout(rect=(0, 0.045, 1, 1))
fig.savefig(OUT / "astronomy-solar-system.png")
print(f"fit and extension {t_fit - T0:.0f} s, script {time.time() - T0:.0f} s")
```

After the recorded run, the plotting lines of `orbit.py` were changed so that the one detection 0.87 arcsec from JPL stays inside its panel, and the title was reworded. `orbit.py` was then repeated on the run's saved track and data; the figure published with this receipt is from that repeat.

## Output

```text
images 26 (8 zr, 18 zg), median limiting mag 20.96
detections S/N>=5: 59168; not repeated at the same place on another night: 2586
  raw clusters to refine: 30
search over 25-150 au: 1 track(s) with >= 10 nights and rms <= 1.0 arcsec
 track 1: 26 nights, rms 0.164 arcsec, barycentric distance 96.04 au, rate 2.864 arcsec/day, median r 18.45, median g 19.04
control, image times shuffled, 3 trials: tracks passing = [0, 0, 0]
control, 100 synthetic movers injected (detected per image with p=0.85): recovered 100/100, mixed-up tracks 0, tracks made only of real detections 1
data 46.8 s, search 4.0 s, with controls 83.4 s
search.py finished at 137 s

2018 arc: 26 detections, 60 d, rms 0.168 arcsec, barycentric distance 96.03 au
2019: search radius   90.1 arcsec, matched  6 of 24 nights; arc 1.30 yr,  32 detections, rms 0.158 arcsec
2020: search radius    6.0 arcsec, matched 12 of 24 nights; arc 2.22 yr,  44 detections, rms 0.143 arcsec
2021: search radius    6.0 arcsec, matched 12 of 24 nights; arc 3.19 yr,  56 detections, rms 0.134 arcsec
2022: search radius    6.0 arcsec, matched 24 of 24 nights; arc 4.14 yr,  80 detections, rms 0.118 arcsec
2023: search radius    6.0 arcsec, matched 12 of 24 nights; arc 5.20 yr,  92 detections, rms 0.115 arcsec
2024: search radius    6.0 arcsec, matched  8 of 24 nights; arc 6.12 yr, 100 detections, rms 0.115 arcsec
2025: search radius    6.0 arcsec, matched 11 of 24 nights; arc 7.37 yr, 111 detections, rms 0.118 arcsec

fit: 111 detections over 7.37 yr, rms 0.118 arcsec, reduced chi2 0.50
heliocentric ecliptic J2000 elements at JD 2461200.5 TDB (JPL solution 103, 4064 observations 1954-09-03 to 2026-02-06)
  a (au)      computed     67.93817 +/-   0.00364   JPL     67.93395   diff   +0.00422 ( +1.2 sigma)
  e           computed      0.43839 +/-   0.00005   JPL      0.43824   diff   +0.00015 ( +3.0 sigma)
  i (deg)     computed     43.92545 +/-   0.00022   JPL     43.92583   diff   -0.00038 ( -1.7 sigma)
  node (deg)  computed     36.00489 +/-   0.00009   JPL     36.00477   diff   +0.00012 ( +1.3 sigma)
  peri (deg)  computed    150.73034 +/-   0.02706   JPL    150.79492   diff   -0.06459 ( -2.4 sigma)
  q (au)      computed     38.15480 +/-   0.00235   JPL     38.16267   diff   -0.00788 ( -3.4 sigma)
barycentric distance at JD 2458377.5: computed 96.1025 au, JPL Horizons 96.1044 au (-0.002 %)
PASS P3 orbit agrees with JPL within the stated tolerances: True
blind 2018 track minus JPL Horizons at I41: median separation 0.131 arcsec, max 0.870; mean offset east -0.086, north +0.128
PASS P1 exactly one track: True
PASS P2 median separation from JPL below 0.5 arcsec: True
fit and extension 298 s, script 318 s
orbit.py finished at 484 s

first light wall time 484 s
```

## Packages installed

```text
astropy==8.0.3, astropy-iers-data==0.2026.11.30.0.36.9, certifi==2026.11.20, charset-normalizer==3.5.3, contourpy==1.4.0, cycler==0.12.1, fonttools==4.69.1, idna==3.21, jplephem==2.24, kiwisolver==1.5.1, matplotlib==3.11.2, numpy==2.5.5, packaging==26.4, pillow==13.0.0, pyerfa==2.0.1.5, pyparsing==3.3.3, python-dateutil==4.0.0, pyyaml==6.0.4, rebound==5.2.3, requests==2.34.2, scipy==1.18.1, tzdata==2026.6, urllib3==2.8.0
```

## Time and size

Apple silicon laptop, 10 cores, 16 GB, internal SSD, while other jobs were running (one-minute load average 67 at the start, 84 at the end). uv 0.13.1.

- Empty folder to result: 543 s.
- Blind search, including 47 s of downloads: 51 s. Its two controls: 83 s.
- Orbit fit and seven-season extension, including downloads: 298 s.
- Data: 87 MB (DE440s kernel 33 MB, ZTF catalogues the rest). Python and packages: under 100 MB of downloads.

## Second-agent review, 2026-12-04

Review snapshot before the rework below. Its missing-probe and cache-provenance items are addressed in the later Bench probe and Timing interpretation sections; original run evidence and outcomes remain intact.

Opened https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=136199&full-prec=true directly. Solution 103, epoch 2461200.5, equinox J2000, 4064 observations, first 1954-09-03 and last 2026-02-06 match. The elements read were a 67.93394687853566 au, e .4382385347971672, i 43.9258279471791 deg, node 36.00477044417249 deg, peri 150.7949235840312 deg and q 38.16267353549761 au. These match the recorded JPL column at its stated precision.

P1 passes (one track, 26 nights, 0.164 arcsec against at least 10 nights and at most 1.0 arcsec); P2 passes (0.131 against 0.5 arcsec); P3 passes (distance -0.002 percent against 0.5 percent, inclination difference -0.00038 against 0.05 deg, node +0.00012 against 0.1 deg, a +0.00422 au against 5 percent). All three shuffled controls give zero tracks, and injected recovery is reported as 100/100. q differs by 3.4 formal sigma but is not a criterion. The field was selected around Eris; the supplied search code does not use the published orbit to choose a track. Later seasons are selected by the fitted orbit before comparison with JPL.

All First light and page firstLight numbers trace to Output or Time and size; 9 minutes rounds 543 s. The 96.04 au distance is the linker's short-arc estimate, while 96.1025 au is the extended orbit's comparison distance. No analysis was rerun. All Sources and page bench/data URLs were opened and resolve to the named sources. `astroquery` is absent from installed packages; ASSIST, find_orb and Sorcha are explicitly later tools, not exercised here.

All four scripts are present and use relative paths. The original lock file, exact cold-run cache/environment commands, saved source responses and timing transcript are not included. The script queries live IRSA, SBDB and Horizons; later versions may change its data and comparison. Its later cutoff's equivalence to the original lock is unverified. A future managed-script run must configure caches and managed Python inside the bench. The plot was inspected unchanged; it shows the outlying detection and identifies the linking stage as blind, but the page and this receipt disclose target-based field selection.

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

## Timing interpretation

### 2026-12-04 rework

The original cold-run timing file was recovered and read in this session:

```text
date Fri Dec  4 01:58:47 PST 2026
exit 0
wall_seconds 543
load_before  1:49  up  1:20, 2 users, load averages: 66.59 64.39 56.91
load_after  1:58  up  1:29, 2 users, load averages: 84.34 88.28 74.49
uv 0.13.1 (62faed335 2026-10-13 aarch64-apple-darwin)
```

The 543 s wall measurement covers environment construction plus the first result, starting with an empty run folder, an empty uv cache and no managed Python in that folder. The internal script timers printed earlier cover only the scripts, so they are shorter. The page displays ceil(543/60) = 10 whole minutes. This is the original cold timing, not the later warm probe or plot rerun; no new cold time is claimed.

The original runner saved its locked scripts and package logs. From each cold bench it invoked `uv run --locked --script work/first-light/first_light.py` with `UV_PYTHON_PREFERENCE=only-managed`, `UV_CACHE_DIR=uv-cache`, `UV_PYTHON_INSTALL_DIR=uv-python`, `TMPDIR=tmp`, `MPLCONFIGDIR=cache/mpl`, `XDG_CACHE_HOME=cache`, and `XDG_CONFIG_HOME=cache/config` (absolute resolutions of these relative paths). It precreated the Lightkurve and Astropy cache/config package directories and used an isolated `home/` directory. These settings are recovered provenance, not a claim that the review had verified them earlier. The original lock is retained with the local run; it is not embedded in this public receipt.
