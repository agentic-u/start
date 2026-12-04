# Zooarchaeology and archaeobotany: Neolithic Anatolia livestock tables receipt

Run on 2026-12-04, macOS 26.2 arm64, Python 3.12.15, uv 0.13.1, from an empty bench folder with an empty uv cache. Verdict: **partial. Criterion A passes, criterion C fails (6 of 10 cells, all 10 required)**. An explanation for C was worked out afterwards and is labelled as such.

## Published result

Arbuckle BS and others. 2014. "Data Sharing Reveals Complexity in the Westward Spread of Domestic Animals across Neolithic Turkey". PLOS ONE 9(6): e99845. https://doi.org/10.1371/journal.pone.0099845 (CC BY). Tables S3 to S6 print mean log size index (LSI), standard deviation and count by assemblage for sheep, goat, cattle and pig. File S2 holds the individual values. Table S2 prints identified-specimen counts, and File S1 Table A holds raw counts.

A correction was published, https://doi.org/10.1371/journal.pone.0107824. It was opened here: it replaces links in the data availability statement and two data DOIs in Table S1. It does not mention the tables compared below.

All files were downloaded from the journal's supplementary-file addresses by the script. No data were taken from services behind bot protection.

## Pass criteria, fixed before the run that tested them

- A: among rows of Tables S3 to S6 that have a matching column of values in File S2, at least 90% reproduce N exactly and the mean to within 0.0005.
- B: every other row is listed, not dropped.
- C: summing File S1 Table A over the level columns headed "EN I" and "EN II" gives the ten Bademagaci cells of Table S2 exactly.

## Result

- A: 131 of 143 comparable rows (91.6%). Sheep 32 of 37, goat 29 of 34, cattle 32 of 34, pig 38 of 38. **Pass**, by a small margin.
- B: 12 rows that disagree and 11 rows with no usable column are listed in the output.
- C: 6 of 10 cells exact. All five EN I cells and EN II sheep match; four EN II cells differ by 14 to 100. **Fail.**
- Explanation tried after C failed: some cells are text such as `99/9*` or `5/1**`. Counting plain and `**` numbers in full, and all `*` numbers of one taxon in one phase together as 1, gives all ten cells. This rule was found by looking at the failure. It is a reading to put to the authors, not a pass.

Queries the run raises, none of them settled here:

- Several counts differ widely, for example Göbekli sheep printed 85 against 29 values, and Uçağızlı goat 154 against 18.
- One assemblage (Köşk EC) has the same printed mean and standard deviation for sheep, goat and cattle; only the sheep values give that mean. Fikirtepe shows the same pattern for sheep and cattle.
- Four standard deviations differ among rows whose count and mean agree.

A difference may mean the printed table was made from a different version of the values, a filter not stated beside the table, or a typing slip. This run cannot tell which. In the figure, the right panel counts agreement on count and standard deviation, so its totals differ from the left panel's.

## Timing

Empty folder to result: 39 s (install 4 s, run 35 s).

## How to rerun

From an empty bench folder holding the script below as `work/first-light/lsi_tables.py`:

```sh
uv run --managed-python --script work/first-light/lsi_tables.py
```

The script header pins the direct packages and sets a cutoff date for the rest, and the versions resolved are listed at the top of the output. The author's run added `--locked` against a saved lockfile, as the script's own comment shows. Without that lockfile, leave the flag off.

## Second-agent review, 2026-12-04

Opened the article, its correction and the publisher's actual Table S2-S6 DOCX files. Table S2's Bademağacı ENII row prints Ovis/Capra 2023, Ovis 283, Capra 186, Bos 899 and Sus 807. Table S3's Bademağacı ENII sheep row prints mean -0.0633, standard deviation 0.22 and N 112. These agree with the printed comparators in the receipt, including the value that differs from the recomputation. The correction addresses data links and Table S1 DOIs, not these comparison tables.

Outcome stays partial: A meets 90% with 131/143 (91.6%), B lists the 12 disagreeing and 11 unmatched rows, and C misses four of ten required exact cells. The post hoc reading yielding ten of ten is a proposed explanation, not a pass. All First light and page firstLight numbers trace to recorded output, criteria or source metadata; one minute rounds 39 seconds. The plot was inspected: its standard-deviation panel tests a different quantity from criterion A and is not evidence of a full pass. No analysis was rerun.

All Sources and page bench/data URLs were attempted. The Italian botanical Zenodo record was readable through web fetch and states 195 assemblages. Direct Zenodo requests returned HTTP 403 for unusual network traffic; record 8519 and its API could not be opened in this review, so its title, licence and current availability remain unverified here. Other URLs resolved to their named official resources. First-light dependency versions are listed; the later probe's `pandas==3.1.2` and `scipy==1.18.1` are direct pins without installation/resolution output or transitive versions. The row-check snippet has no exact command or environment header. The saved first-light lockfile is absent. No personal paths occur in this receipt.

PDF extraction and OCR are absent from this bench. The report-reading menu now requires supplied page-labelled text or spreadsheet exports. The proposed footnote reading needs source-note or author confirmation, and the Italian botanical row discrepancy still needs resolution before rates are interpreted.

## Recorded first-light script

```python
# /// script
# requires-python = "==3.12.*"
# dependencies = ["matplotlib==3.11.2", "openpyxl==3.1.5", "xlrd==2.0.2"]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
"""First light, zooarchaeology: rebuild the published log-size-index (LSI) summary
tables of a multi-author faunal synthesis from the individual values in its
supplement, and rebuild one site's NISP abundance rows from its raw count table.

Arbuckle et al. 2014, PLOS ONE 9(6): e99845, https://doi.org/10.1371/journal.pone.0099845
(open access, CC BY).
Run from the bench root:
    uv run --managed-python --locked --script work/first-light/lsi_tables.py

Pass criteria, fixed before the first run:
  A  among rows of Tables S3 to S6 that have a matching column of values in
     File S2, at least 90 per cent reproduce N exactly and the mean to within
     0.0005 (the tables print four decimals);
  B  every other row is listed, not dropped.
Second check, fixed before its first run:
  C  summing File S1 Table A over the level columns headed "EN I" and "EN II"
     gives the ten Bademagaci cells of Table S2 (Ovis/Capra, Ovis, Capra, Bos,
     Sus, two phases) exactly. Reported cell by cell whatever the outcome.
"""
import hashlib
import pathlib
import re
import statistics
import unicodedata
import urllib.request
import zipfile
import xml.etree.ElementTree as ET

import matplotlib as mpl
import openpyxl
import xlrd

mpl.use("Agg")
import matplotlib.pyplot as plt

DATA = pathlib.Path("data/arbuckle2014")
OUT = pathlib.Path("work/first-light")
DATA.mkdir(parents=True, exist_ok=True)
URL = ("https://journals.plos.org/plosone/article/file?type=supplementary"
       "&id=10.1371/journal.pone.0099845.s{:03d}")
FILES = {"TableS1.docx": 2, "TableS2.docx": 3, "TableS3.docx": 4, "TableS4.docx": 5,
         "TableS5.docx": 6, "TableS6.docx": 7, "FileS1.xls": 13, "FileS2.xlsx": 14}
for name, n in FILES.items():
    p = DATA / name
    if not p.exists():
        req = urllib.request.Request(URL.format(n), headers={"User-Agent": "research-bench"})
        p.write_bytes(urllib.request.urlopen(req, timeout=120).read())
    print(f"{name:13} {p.stat().st_size:8d} bytes  sha256 {hashlib.sha256(p.read_bytes()).hexdigest()[:16]}")

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def docx_table(path):
    root = ET.fromstring(zipfile.ZipFile(path).read("word/document.xml"))
    tbl = root.find(W + "body").find(W + "tbl")
    return [["".join(t.text or "" for t in c.iter(W + "t")).strip() for c in r.findall(W + "tc")]
            for r in tbl.findall(W + "tr")]


def key(s):
    s = unicodedata.normalize("NFKD", s.replace("ı", "i"))
    return re.sub(r"[^a-z]", "", "".join(ch for ch in s if not unicodedata.combining(ch)).lower())


# Names that differ between the tables and the value sheets. Each is a judgement
# made visible; nothing is matched by fuzzy distance.
ALIAS = {"koskec": "koskiiv", "korticktepe": "kortik", "kortiktepe": "kortik",
         "uucakv": "ulucakv", "uucakiv": "ulucakiv", "erbabaiiii": "erbaba",
         "domuztepeiiii": "domuztepe", "catalhoyukearly": "catalhoyukearly",
         "mureybet": "mureybetppna", "pinarbasi": "pinarbasi"}

wb = openpyxl.load_workbook(DATA / "FileS2.xlsx", data_only=True, read_only=True)
SHEET_TABLE = [("Ovis", 0, "TableS3.docx"), ("Capra", 1, "TableS4.docx"),
               ("Bos", 2, "TableS5.docx"), ("Sus", 3, "TableS6.docx")]
values, n_values, text_cells = {}, 0, 0
for taxon, idx, _ in SHEET_TABLE:
    rows = list(wb.worksheets[idx].iter_rows(values_only=True))
    head = next(i for i, r in enumerate(rows) if str(r[0]).strip().lower() == "site")
    for col, site in enumerate(rows[head]):
        if col == 0 or not site:
            continue
        cells = [r[col] for r in rows[head + 1:] if col < len(r) and r[col] not in (None, "")]
        nums = [float(c) for c in cells if isinstance(c, (int, float))]
        text_cells += len(cells) - len(nums)
        values[(taxon, key(str(site)))] = (str(site).strip(), nums)
        n_values += len(nums)
print(f"\nindividual LSI values in File S2: {n_values} in {len(values)} site columns"
      f" | non-numeric cells skipped: {text_cells}")


def num(s):
    try:
        return float(s.replace("−", "-").replace(",", ""))
    except ValueError:
        return None


results, unmatched = [], []
for taxon, _, fname in SHEET_TABLE:
    for row in docx_table(DATA / fname)[1:]:
        site, mean, sd, n = row[0], num(row[1]), num(row[2]), num(row[3])
        if not site or mean is None or n is None:
            continue
        k = key(site)
        col = values.get((taxon, k)) or values.get((taxon, ALIAS.get(k, k)))
        if col is None or not col[1]:
            unmatched.append((taxon, site, int(n), "no column of that name" if col is None
                              else "column present but empty"))
            continue
        v = col[1]
        m = statistics.fmean(v)
        s = statistics.stdev(v) if len(v) > 1 else None
        results.append(dict(taxon=taxon, site=site, column=col[0], n_pub=int(n), n=len(v),
                            mean_pub=mean, mean=m, sd_pub=sd, sd=s))

ok = [r for r in results if r["n"] == r["n_pub"] and abs(r["mean"] - r["mean_pub"]) <= 0.0005]
bad = [r for r in results if r not in ok]
share = len(ok) / len(results)
print(f"\n== Tables S3-S6 against File S2: {len(results)} comparable rows")
for taxon, _, _ in SHEET_TABLE:
    t = [r for r in results if r["taxon"] == taxon]
    print(f"  {taxon:6} rows {len(t):3d}  N and mean reproduced {sum(r in ok for r in t):3d}")
print(f"N and mean reproduced: {len(ok)} of {len(results)} ({100 * share:.1f} per cent)")
print("\nrows that do not reproduce (published | recomputed):")
for r in bad:
    print(f"  {r['taxon']:5} {r['site']:20} N {r['n_pub']:5d} | {r['n']:5d}   "
          f"mean {r['mean_pub']:8.4f} | {r['mean']:8.4f}   sd {r['sd_pub']} | "
          f"{'-' if r['sd'] is None else round(r['sd'], 4)}")
sd_rows = [r for r in ok if r["sd_pub"] is not None and r["sd"] is not None]
sd_bad = [r for r in sd_rows if abs(r["sd"] - r["sd_pub"]) > 0.0015]
print(f"\nof rows whose N and mean agree, sd printed for {len(sd_rows)}; "
      f"sd off by more than 0.0015 (printed to 3 decimals) in {len(sd_bad)}:")
for r in sd_bad:
    print(f"  {r['taxon']:5} {r['site']:20} N {r['n']:5d}  sd {r['sd_pub']} | {r['sd']:.4f}")
print(f"\ntable rows with an LSI mean but no column of values under that name: {len(unmatched)}")
for u in unmatched:
    print("  ", u)

# the same mean printed for different sites is worth a question
seen = {}
for r in results:
    seen.setdefault((r["mean_pub"], r["sd_pub"]), []).append(r)
print("\nidentical printed mean and sd on more than one row:")
for k2, g in seen.items():
    if len(g) > 1:
        print("  ", k2, [(r["taxon"], r["site"], f"recomputed {r['mean']:.4f}") for r in g])

print("\nA", "PASS" if share >= 0.9 else "FAIL", "| B listed above")

# ------------------------------------------------------------ NISP from raw counts
sh = xlrd.open_workbook(DATA / "FileS1.xls").sheet_by_name("Table A NISP")
hrow = next(r for r in range(sh.nrows) if str(sh.cell_value(r, 1)).strip() == "animal species")
phase_cols = {p: [c for c in range(sh.ncols) if str(sh.cell_value(hrow, c)).strip() == p]
              for p in ("EN I", "EN II")}
TAXA = {"Ovis/Capra": "Capra/Ovis", "Ovis": "Ovis ammon/sheep", "Capra": "Capra aegagrus/goat",
        "Bos": "cattle", "Sus": "Sus scrofa/pig"}
s2 = docx_table(DATA / "TableS2.docx")
head2 = s2[0]
bad_site = [r for r in s2 if key(r[0]).startswith("bademagaci")]
print("\n== Table S2 rows for Bademagaci against File S1 Table A")
exact = cells_n = 0
for row in bad_site:
    phase = "EN II" if "ENII" in row[0].replace(" ", "") else "EN I" if "ENI" in row[0].replace(" ", "") else None
    if phase is None:
        continue
    for col_name, species in TAXA.items():
        got = sum(float(sh.cell_value(r, c) or 0)
                  for r in range(hrow + 1, sh.nrows)
                  if str(sh.cell_value(r, 0)).strip() == species
                  for c in phase_cols[phase]
                  if isinstance(sh.cell_value(r, c), float))
        pub = num(row[head2.index(col_name)])
        cells_n += 1
        exact += got == pub
        print(f"  {row[0]:22} {col_name:11} published {pub:7.0f} | summed {got:7.0f}"
              f"{'' if got == pub else '   differs by %+.0f' % (got - pub)}")
print(f"cells exact: {exact} of {cells_n}")
print("C", "PASS" if cells_n == 10 and exact == 10 else "FAIL")

# ------------------------------------------------------------ why C failed
# Worked out after the failure, so it explains and does not pass anything.
# Some cells are text, for example 99/9* or 5/1**. The sheet's notes say
# "*" marks elements from the same individuals and "**" other preservation.
# Rule tried: plain and "**" numbers count in full; all "*" parts of one taxon
# in one phase count together as 1.
print("\n== explanation tried after C failed: text cells in File S1 Table A")
again = 0
for row in bad_site:
    phase = "EN II" if "ENII" in row[0].replace(" ", "") else "EN I" if "ENI" in row[0].replace(" ", "") else None
    if phase is None:
        continue
    for col_name, species in TAXA.items():
        total, starred, texts = 0, False, []
        for r in range(hrow + 1, sh.nrows):
            if str(sh.cell_value(r, 0)).strip() != species:
                continue
            for c in phase_cols[phase]:
                v = sh.cell_value(r, c)
                if isinstance(v, float):
                    total += int(v)
                elif str(v).strip():
                    texts.append(str(v).strip())
                    for part in str(v).split("/"):
                        n_, stars = int(part.strip().rstrip("*")), part.count("*")
                        if stars == 1:
                            starred = True
                        else:
                            total += n_
        total += starred
        pub = num(row[head2.index(col_name)])
        again += total == pub
        if texts:
            print(f"  {row[0]:22} {col_name:11} text cells {texts} -> {total} | published {pub:.0f}")
print(f"cells exact with the text cells read this way: {again} of {cells_n}")

# ------------------------------------------------------------ figure
NAVY, GOLD, GREY = "#1c2545", "#d49a00", "#8a8f9c"
mpl.rcParams.update({
    "figure.figsize": (10, 5.6), "figure.dpi": 120, "savefig.dpi": 120,
    "figure.facecolor": "#fbf9f4", "axes.facecolor": "#fbf9f4", "savefig.facecolor": "#fbf9f4",
    "font.size": 13, "axes.titlesize": 13, "axes.labelsize": 13,
    "axes.edgecolor": "#1c2545", "axes.labelcolor": "#1c2545", "text.color": "#1c2545",
    "xtick.color": "#1c2545", "ytick.color": "#1c2545",
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": False,
    "lines.linewidth": 1.6,
})
fig, (a1, a2) = plt.subplots(1, 2)
fig.subplots_adjust(left=0.115, right=0.98, bottom=0.13, top=0.84, wspace=0.28)
for ax, field, title in ((a1, "mean", "mean LSI"), (a2, "sd", "standard deviation")):
    pts = [r for r in results if r[field] is not None and r[field + "_pub"] is not None]
    tol = 0.0005 if field == "mean" else 0.0015
    good = [r for r in pts if r["n"] == r["n_pub"] and abs(r[field] - r[field + "_pub"]) <= tol]
    off = [r for r in pts if r not in good]
    lo = min(min(r[field], r[field + "_pub"]) for r in pts) - 0.01
    hi = max(max(r[field], r[field + "_pub"]) for r in pts) + 0.01
    ax.plot([lo, hi], [lo, hi], color=GOLD, lw=1.4, label="published = recomputed")
    ax.plot([r[field + "_pub"] for r in good], [r[field] for r in good], "o", color=NAVY, ms=5,
            label=f"agrees ({len(good)})")
    ax.plot([r[field + "_pub"] for r in off], [r[field] for r in off], "D", mfc="none", mec=NAVY,
            mew=1.5, ms=7, label=f"query ({len(off)})")
    far = sorted(off, key=lambda r: -abs(r[field] - r[field + "_pub"]))[:3]
    # label offsets in points, chosen by rank so the three labels do not collide
    place = ([(-18, 30), (24, -24), (22, -22)] if field == "mean"
             else [(-20, 32), (34, 6), (-14, -22)])
    for r, (dx, dy) in zip(far, place):
        ax.annotate(f"{r['site']} {r['taxon']}", (r[field + "_pub"], r[field]),
                    textcoords="offset points", xytext=(dx, dy),
                    ha="right" if dx < 0 else "left", fontsize=8.5, color="#6b6f7c",
                    arrowprops=dict(arrowstyle="-", color=GREY, lw=0.7, shrinkB=5))
    ax.set_xlim(lo, hi)
    ax.set_ylim(lo, hi)
    ax.set_title(title)
    ax.set_xlabel("printed in Tables S3 to S6")
    ax.legend(frameon=False, fontsize=9.5, loc="upper left")
a1.set_ylabel("recomputed from File S2")
fig.suptitle("Neolithic Anatolian livestock size: summary rows rebuilt from the raw values",
             x=0.02, ha="left", fontsize=15)
fig.savefig(OUT / "archaeology-environmental.png")
print("figure written")
```

## Output

```text
cold run environmental, 2026-12-04 01:42 PST, macOS 26.2 arm64, uv 0.13.1 (62faed335 2026-10-13 aarch64-apple-darwin)
Downloading cpython-3.12.15-macos-aarch64-none (download) (23.9MiB)
 Downloaded cpython-3.12.15-macos-aarch64-none (download)
Creating script environment at: <uv cache>/environments-v2/lsi-tables-d18bb091c8269b09
Resolved 14 packages in 1ms
Downloading numpy (5.3MiB)
Downloading pillow (4.6MiB)
Downloading matplotlib (8.9MiB)
Downloading fonttools (3.6MiB)
 Downloaded fonttools
 Downloaded pillow
 Downloaded numpy
 Downloaded matplotlib
Prepared 14 packages in 1.50s
Installed 14 packages in 36ms
 + contourpy==1.4.0
 + cycler==0.12.1
 + et-xmlfile==2.0.0
 + fonttools==4.69.1
 + kiwisolver==1.5.1
 + matplotlib==3.11.2
 + numpy==2.5.5
 + openpyxl==3.1.5
 + packaging==26.4
 + pillow==13.0.0
 + pyparsing==3.3.3
 + python-dateutil==4.0.0
 + tzdata==2026.6
 + xlrd==2.0.2
install exit 0 seconds 4
Matplotlib is building the font cache; this may take a moment.
<uv cache>/environments-v2/lsi-tables-d18bb091c8269b09/lib/python3.12/site-packages/openpyxl/worksheet/_reader.py:329: UserWarning: Unknown extension is not supported and will be removed
  warn(msg)
TableS1.docx    183001 bytes  sha256 c436542d6ba2cee7
TableS2.docx    149725 bytes  sha256 c054ebf0e00e8ad1
TableS3.docx    115927 bytes  sha256 5a881f094acc094a
TableS4.docx    119488 bytes  sha256 b447f543417bd1b4
TableS5.docx    121772 bytes  sha256 11ad8e6086acb8b5
TableS6.docx    123997 bytes  sha256 f0cd1a93a343ced5
FileS1.xls      273408 bytes  sha256 08a53db68984ef55
FileS2.xlsx     576819 bytes  sha256 e8a09e6474ed9f70

individual LSI values in File S2: 9559 in 149 site columns | non-numeric cells skipped: 1

== Tables S3-S6 against File S2: 143 comparable rows
  Ovis   rows  37  N and mean reproduced  32
  Capra  rows  34  N and mean reproduced  29
  Bos    rows  34  N and mean reproduced  32
  Sus    rows  38  N and mean reproduced  38
N and mean reproduced: 131 of 143 (91.6 per cent)

rows that do not reproduce (published | recomputed):
  Ovis  Mureybet Natufian    N     8 |     7   mean   0.0299 |   0.0300   sd None | 0.0171
  Ovis  Göbekli              N    85 |    29   mean   0.0666 |   0.0666   sd None | 0.0265
  Ovis  Cafer                N    21 |    25   mean   0.0281 |   0.0300   sd 0.025 | 0.0262
  Ovis  Karain               N   286 |   286   mean   0.0244 |   0.0224   sd 0.027 | 0.0273
  Ovis  Aşıklı               N    12 |    12   mean   0.0346 |   0.0399   sd None | 0.0233
  Capra Uçağızlı             N   154 |    18   mean   0.0365 |   0.0366   sd None | 0.0441
  Capra Cafer                N    25 |    35   mean   0.0357 |   0.0183   sd 0.023 | 0.0356
  Capra Aşıklı               N     7 |     7   mean   0.0323 |   0.0334   sd None | 0.0263
  Capra Köşk EC              N    40 |    40   mean  -0.0417 |  -0.0515   sd 0.075 | 0.0387
  Capra Fikirtepe            N    22 |    22   mean  -0.0435 |  -0.0442   sd 0.035 | 0.041
  Bos   Köşk EC              N   164 |   164   mean  -0.0417 |  -0.0196   sd 0.075 | 0.0434
  Bos   Fikirtepe            N   214 |   214   mean  -0.0435 |  -0.0424   sd 0.034 | 0.0332

of rows whose N and mean agree, sd printed for 127; sd off by more than 0.0015 (printed to 3 decimals) in 4:
  Ovis  Bademağacı ENII      N   112  sd 0.22 | 0.0228
  Capra Höyücek              N     6  sd 0.073 | 0.0196
  Sus   Çatalhöyük TP        N     2  sd 0.085 | 0.0183
  Sus   Fikirtepe            N    14  sd 0.034 | 0.0356

table rows with an LSI mean but no column of values under that name: 11
   ('Capra', 'Asiab', 25, 'no column of that name')
   ('Capra', 'ZC Shanidar', 20, 'no column of that name')
   ('Capra', 'Shanidar Mousterian', 26, 'no column of that name')
   ('Bos', 'Göbekli', 376, 'no column of that name')
   ('Bos', 'Cafer', 25, 'no column of that name')
   ('Bos', 'Aşıklı', 131, 'no column of that name')
   ('Bos', 'Musular', 316, 'no column of that name')
   ('Bos', 'Pinarbaşı B', 2, 'no column of that name')
   ('Sus', 'Göbekli', 34, 'no column of that name')
   ('Sus', 'Köşk MC', 4, 'no column of that name')
   ('Sus', 'Erbaba III-I', 51, 'column present but empty')

identical printed mean and sd on more than one row:
   (-0.0417, 0.075) [('Ovis', 'Köşk EC', 'recomputed -0.0417'), ('Capra', 'Köşk EC', 'recomputed -0.0515'), ('Bos', 'Köşk EC', 'recomputed -0.0196')]
   (-0.0435, 0.034) [('Ovis', 'Fikirtepe', 'recomputed -0.0435'), ('Bos', 'Fikirtepe', 'recomputed -0.0424')]

A PASS | B listed above

== Table S2 rows for Bademagaci against File S1 Table A
  Bademağacı ENI         Ovis/Capra  published     732 | summed     732
  Bademağacı ENI         Ovis        published      80 | summed      80
  Bademağacı ENI         Capra       published      39 | summed      39
  Bademağacı ENI         Bos         published     341 | summed     341
  Bademağacı ENI         Sus         published     316 | summed     316
  Bademağacı ENII        Ovis/Capra  published    2023 | summed    1923   differs by -100
  Bademağacı ENII        Ovis        published     283 | summed     283
  Bademağacı ENII        Capra       published     186 | summed     169   differs by -17
  Bademağacı ENII        Bos         published     899 | summed     884   differs by -15
  Bademağacı ENII        Sus         published     807 | summed     793   differs by -14
cells exact: 6 of 10
C FAIL

== explanation tried after C failed: text cells in File S1 Table A
  Bademağacı ENII        Ovis/Capra  text cells ['99/9*'] -> 2023 | published 2023
  Bademağacı ENII        Capra       text cells ['2*/11', '2*/2', '2*', '2*/3'] -> 186 | published 186
  Bademağacı ENII        Bos         text cells ['2/1**', '4**', '1/1**', '5/1**'] -> 899 | published 899
  Bademağacı ENII        Sus         text cells ['1*', '3/1*', '4/1*', '4/1*', '1/1*', '1*', '1/1*'] -> 807 | published 807
cells exact with the text cells read this way: 10 of 10
figure written
run exit 0 seconds 35
total seconds 39
```

## Earlier runs

- The first run crashed on a site column that is present but empty (Erbaba pig). It is now listed as unmatched.
- The second run gave the same A and C verdicts without the explanation block. The block was added after C failed and changes neither verdict.

## Menu asks run afterwards

Script (`work/probes/menu_probe.py`), run after first light in the same bench:

```python
# /// script
# requires-python = "==3.12.*"
# dependencies = ["numpy==2.5.5", "openpyxl==3.1.5", "pandas==3.1.2", "scipy==1.18.1", "xlrd==2.0.2"]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
"""Run the asks listed in the zooarchaeology and archaeobotany pack.
From the bench root, after first light:
    uv run --managed-python --script work/probes/menu_probe.py
"""
import collections
import json
import pathlib
import urllib.request

import numpy as np
import openpyxl
import pandas as pd
import xlrd
from scipy import stats

D = pathlib.Path("data")


def fetch(name, url):
    p = D / name
    p.parent.mkdir(parents=True, exist_ok=True)
    if not p.exists():
        req = urllib.request.Request(url, headers={"User-Agent": "research-bench"})
        p.write_bytes(urllib.request.urlopen(req, timeout=180).read())
    print(name, p.stat().st_size, "bytes from", url)
    return p


wb = openpyxl.load_workbook(D / "arbuckle2014/FileS2.xlsx", data_only=True, read_only=True)


def sheet(i):
    rows = list(wb.worksheets[i].iter_rows(values_only=True))
    head = next(k for k, r in enumerate(rows) if str(r[0]).strip().lower() == "site")
    return {str(s).strip(): np.array([r[c] for r in rows[head + 1:] if c < len(r) and isinstance(r[c], (int, float))])
            for c, s in enumerate(rows[head]) if c and s}


sus = sheet(3)
big = sorted((k for k in sus if len(sus[k]) >= 100), key=lambda k: -len(sus[k]))[:2]
a, b = sus[big[0]], sus[big[1]]
u = stats.mannwhitneyu(a, b)
rng = np.random.default_rng(1)
for k, v in zip(big, (a, b)):
    boot = rng.choice(v, (5000, len(v))).mean(axis=1)
    print(f"Sus LSI {k}: n {len(v)}, mean {v.mean():.4f}, bootstrap 95% {np.percentile(boot, 2.5):.4f} to "
          f"{np.percentile(boot, 97.5):.4f}")
print("Mann-Whitney U p between them:", float(u.pvalue))

sh = xlrd.open_workbook(D / "arbuckle2014/FileS1.xls").sheet_by_name("Table B Tooth aging")
head = next(r for r in range(sh.nrows) if str(sh.cell_value(r, 0)).strip() == "species")
cols = [str(sh.cell_value(head, c)).strip() for c in range(sh.ncols)]
recs = [{cols[c]: str(sh.cell_value(r, c)).strip() for c in range(sh.ncols) if cols[c]}
        for r in range(head + 1, sh.nrows) if str(sh.cell_value(r, 0)).strip()]
print("tooth-wear records:", len(recs), "| by species:", dict(collections.Counter(x["species"] for x in recs)))
m3 = collections.Counter(x["M/3"] for x in recs if x["species"] == "C/O" and x.get("M/3"))
print("caprine M3 cells:", sum(m3.values()), "| most common codes:", m3.most_common(8))

nisp = xlrd.open_workbook(D / "arbuckle2014/FileS1.xls").sheet_by_name("Table A NISP")
h = next(r for r in range(nisp.nrows) if str(nisp.cell_value(r, 1)).strip() == "animal species")
for phase in ("EN I", "EN II"):
    pc = [c for c in range(nisp.ncols) if str(nisp.cell_value(h, c)).strip() == phase]
    counts = collections.Counter()
    for r in range(h + 3, nisp.nrows):
        sp = str(nisp.cell_value(r, 0)).strip()
        if sp and "indeterminata" not in sp.lower():
            counts[sp] += sum(v for c in pc if isinstance(v := nisp.cell_value(r, c), float))
    x = np.array([v for v in counts.values() if v > 0])
    p = x / x.sum()
    print(f"{phase}: identified specimens in numeric cells {int(x.sum())}, taxon strings {len(x)}, "
          f"Shannon H {-(p * np.log(p)).sum():.3f}")

bot = pd.read_csv(fetch("zenodo14767877/Bot_Dataset.csv",
                        "https://zenodo.org/api/records/14767877/files/Bot_Dataset.csv/content"),
                  sep=";", low_memory=False)
meta = ["site_code", "site_name", "Site_Type", "region_name"]
print("Italian 1st-millennium botanical table:", bot.shape, "| rows by region:", bot.region_name.value_counts().head(4).to_dict())
crops = [c for c in bot.columns if c.startswith(("Triticum", "Hordeum", "Secale", "Panicum", "Avena"))]
ubi = {c: pd.to_numeric(bot[c], errors="coerce").fillna(0).gt(0).mean() for c in crops}
print("ubiquity across rows, top six:", {k: round(float(v), 3) for k, v in sorted(ubi.items(), key=lambda kv: -kv[1])[:6]})

n = fetch("neotoma/faunal_datasets.json",
          "https://api.neotomadb.org/v2.0/data/datasets?datasettype=vertebrate%20fauna&limit=25")
j = json.loads(n.read_text())
data = j.get("data", [])
print("Neotoma vertebrate fauna query returned", len(data), "items; keys of first:", list(data[0])[:6] if data else None)

fetch("zenodo8519/record.json", "https://zenodo.org/api/records/8519")
r = json.loads((D / "zenodo8519/record.json").read_text())
files = r.get("files", [])
print("Zenodo 8519:", r["metadata"]["title"], "| files:", [f["key"] for f in files])
if files:
    p = fetch("zenodo8519/" + files[0]["key"], files[0]["links"]["self"])
    t = p.read_text(encoding="latin-1").splitlines()
    print("rows", len(t), "| first line:", t[0][:160])
```

Output:

```text
<uv cache>/environments-v2/menu-probe-040bda371b0c8c49/lib/python3.12/site-packages/openpyxl/worksheet/_reader.py:329: UserWarning: Unknown extension is not supported and will be removed
  warn(msg)
Sus LSI Ilipinar VIII: n 164, mean -0.0704, bootstrap 95% -0.0786 to -0.0620
Sus LSI Ilipinar IX: n 143, mean -0.0693, bootstrap 95% -0.0798 to -0.0592
Mann-Whitney U p between them: 0.4145655321710371
tooth-wear records: 484 | by species: {'C/O': 330, 'Sus': 124, 'Bos': 30}
caprine M3 cells: 206 | most common codes: [('x', 70), ('g', 50), ('e', 23), ('c', 15), ('E', 11), ('h', 9), ('C', 5), ('d', 5)]
EN I: identified specimens in numeric cells 1598, taxon strings 17, Shannon H 1.533
EN II: identified specimens in numeric cells 4439, taxon strings 32, Shannon H 1.699
zenodo14767877/Bot_Dataset.csv 219247 bytes from https://zenodo.org/api/records/14767877/files/Bot_Dataset.csv/content
Italian 1st-millennium botanical table: (239, 63) | rows by region: {'Lombardia': 52, 'Campania': 29, 'Emilia-Romagna': 28, 'Puglia': 26}
ubiquity across rows, top six: {'Triticum aestivum/durum': 0.636, 'Hordeum vulgare': 0.623, 'Triticum dicoccum': 0.448, 'Panicum milliaceum': 0.339, 'Triticum monococcum': 0.297, 'Avena sp': 0.289}
neotoma/faunal_datasets.json 18110 bytes from https://api.neotomadb.org/v2.0/data/datasets?datasettype=vertebrate%20fauna&limit=25
Neotoma vertebrate fauna query returned 25 items; keys of first: ['site']
zenodo8519/record.json 3712 bytes from https://zenodo.org/api/records/8519
Zenodo 8519: Archaeobotanical results from Ballynacarriga 3, Cork, Ireland | files: ['Ballynacarriga_archaeobotanical_open_data.csv']
zenodo8519/Ballynacarriga_archaeobotanical_open_data.csv 4896 bytes from https://zenodo.org/api/records/8519/files/Ballynacarriga_archaeobotanical_open_data.csv/content
rows 34 | first line: Sample,14,16,21,57,65,78,83,90,97,98,101,104,110,119,130,139,154,160,182,187,195,196,198,201,203,210,215,228,230,234,235,244,270,271,272,279,287,289,291,293,296
```

Records behind the botanical probes: https://zenodo.org/records/14767877 ("Archaeobotanical data from the Italian peninsula in the 1st millennium CE", CC BY 4.0) and https://zenodo.org/records/8519 ("Archaeobotanical results from Ballynacarriga 3, Cork, Ireland", CC BY 4.0). The ubiquity figures above are the share of table rows with a value above zero, among the cereal columns the probe selected; vine, walnut and other plants are outside that selection.

## Row check on the Italian botanical table

The record's description speaks of 195 carpological assemblages and 40 plant taxa. The downloaded file does not have that shape, so it was counted:

```python
import sys

import pandas as pd

b = pd.read_csv(sys.argv[1], sep=";", low_memory=False)
print("shape", b.shape)
print("rows with a site name:", b.site_name.notna().sum())
print("rows with every cell empty:", b.isna().all(axis=1).sum())
print("distinct site_code:", b.site_code.nunique(), "| repeated codes:", int(b.site_code.duplicated().sum()))
meta = list(b.columns[: b.columns.get_loc("Triticum aestivum/durum")])
taxa = b.columns[len(meta):]
counts = b[taxa].apply(pd.to_numeric, errors="coerce")
print("metadata columns:", len(meta), "| taxon columns:", len(taxa))
print("rows with no positive taxon value:", int((~counts.gt(0).any(axis=1)).sum()))
print("fully duplicated rows:", int(b.duplicated().sum()))
print("non-numeric text in taxon columns:", int((b[taxa].notna() & counts.isna()).sum().sum()))
named = b[b.site_name.notna()]
print("ubiquity among named rows, top six:",
      named[taxa].apply(pd.to_numeric, errors="coerce").fillna(0).gt(0).mean().sort_values(ascending=False).head(6).round(3).to_dict())
```

Run with `pandas==3.1.2`, passing the path of `Bot_Dataset.csv`:

```text
shape (239, 63)
rows with a site name: 239
rows with every cell empty: 0
distinct site_code: 123 | repeated codes: 116
metadata columns: 21 | taxon columns: 42
rows with no positive taxon value: 0
fully duplicated rows: 1
non-numeric text in taxon columns: 0
ubiquity among named rows, top six: {'Vitis vinifera': 0.665, 'Triticum aestivum/durum': 0.636, 'Hordeum vulgare': 0.623, 'Cerealia ind': 0.561, 'Juglans regia': 0.456, 'Triticum dicoccum': 0.448}
```

239 rows and 42 taxon columns against 195 and 40, with one row repeated exactly. The reason was not established here. It is a question for the data authors before any rate is quoted.


## Bench probe

2026-12-04 rework. One shared superset environment qualifies the four archaeology benches. Every package named in this pack was imported and called; none was removed. The xlrd call reads the original File S1.xls from the environmental bench; keep that relative input or supply that published workbook at the stated path. All caches stay inside the run folder.

Command, from the shared bench root:

```sh
env UV_CACHE_DIR="$PWD/uv-cache" UV_PYTHON_INSTALL_DIR="$PWD/uv-python" MPLCONFIGDIR="$PWD/mpl" XDG_CACHE_HOME="$PWD/cache" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 uv run --managed-python --script bench_probe.py > logs/rework-bench-probe.log 2> logs/rework-bench-install.log
```

Script (`bench_probe.py`):

```python
# /// script
# requires-python = "==3.12.15"
# dependencies = ["networkx==3.7", "matplotlib==3.11.2", "numpy==2.5.5",
# "scipy==1.18.1", "pillow==13.0.0", "pyproj==3.8.0", "rasterio==1.5.2",
# "openpyxl==3.1.5", "xlrd==2.0.2", "pandas==3.1.2", "iosacal==0.7.0"]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
"""Shared bench qualification for field, landscape, chronology and environmental."""
import importlib.metadata as md
import pathlib
import platform
import subprocess

import networkx as nx
import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
import numpy as np
from scipy import stats
from PIL import Image
from pyproj import Transformer
import rasterio
from rasterio.io import MemoryFile
from rasterio.transform import from_origin
import openpyxl
import xlrd
import pandas as pd
from iosacal import R

out = pathlib.Path("work/rework")
out.mkdir(parents=True, exist_ok=True)
print("Python", platform.python_version(), platform.system(), platform.machine())
print(subprocess.check_output(["uv", "--version"], text=True).strip())
for name in ["networkx", "matplotlib", "numpy", "scipy", "pillow", "pyproj",
             "rasterio", "openpyxl", "xlrd", "pandas", "iosacal"]:
    print(name, md.version(name))
g = nx.DiGraph([(1, 2), (2, 3), (1, 3)])
print("networkx reduced edges", sorted(nx.transitive_reduction(g).edges()))
print("numpy mean", np.mean([1., 2., 3.]))
print("scipy Mann-Whitney", stats.mannwhitneyu([1, 2, 3], [4, 5, 6]).pvalue)
fig, ax = plt.subplots()
ax.plot([1, 2, 3], [1, 4, 9])
fig.savefig(out / "bench_probe.png")
plt.close(fig)
with Image.open(out / "bench_probe.png") as im:
    print("matplotlib figure read by pillow", im.size, im.mode)
print("pyproj origin", Transformer.from_crs(4326, 3857, always_xy=True).transform(0, 0))
with MemoryFile() as mem:
    with mem.open(driver="GTiff", width=2, height=2, count=1, dtype="float32",
                  crs="EPSG:26915", transform=from_origin(100, 200, 1, 1)) as dst:
        dst.write(np.array([[1, 2], [3, 4]], dtype="float32"), 1)
    with mem.open() as src:
        print("rasterio mean", src.read(1).mean(), "CRS", src.crs)
wb = openpyxl.Workbook()
wb.active.append(["count", 372])
wb.save(out / "bench_probe.xlsx")
print("openpyxl roundtrip", openpyxl.load_workbook(out / "bench_probe.xlsx").active["B1"].value)
book = xlrd.open_workbook("bench-environmental/data/arbuckle2014/FileS1.xls")
print("xlrd sheet", book.sheet_by_name("Table A NISP").name)
print("pandas grouped sum", pd.DataFrame({"phase": ["A", "A", "B"], "n": [2, 3, 4]}).groupby("phase").n.sum().to_dict())
print("iosacal IntCal20 TEST-1 1000 +/- 30 BP", [(int(i.from_year), int(i.to_year), round(float(i.conf_perc), 3)) for i in R(1000, 30, "TEST-1").calibrate("intcal20").intervals[95]])
print("all bench calls completed")
```

Standard output:

```text
Python 3.12.15 Darwin arm64
uv 0.13.1 (62faed335 2026-10-13 aarch64-apple-darwin)
networkx 3.7
matplotlib 3.11.2
numpy 2.5.5
scipy 1.18.1
pillow 13.0.0
pyproj 3.8.0
rasterio 1.5.2
openpyxl 3.1.5
xlrd 2.0.2
pandas 3.1.2
iosacal 0.7.0
networkx reduced edges [(1, 2), (2, 3)]
numpy mean 2.0
scipy Mann-Whitney 0.1
matplotlib figure read by pillow (640, 480) RGBA
pyproj origin (0.0, 0.0)
rasterio mean 2.5 CRS EPSG:26915
openpyxl roundtrip 372
xlrd sheet Table A NISP
pandas grouped sum {'A': 5, 'B': 4}
iosacal IntCal20 TEST-1 1000 +/- 30 BP [(956, 901, 0.564), (869, 797, 0.389)]
all bench calls completed
```

Installation output:

```text
Downloading networkx (2.0MiB)
Downloading rasterio (22.4MiB)
Downloading pandas (10.7MiB)
Downloading scipy (19.5MiB)
Downloading numpy (5.3MiB)
Downloading fonttools (3.6MiB)
Downloading pyproj (4.8MiB)
Downloading pillow (4.6MiB)
Downloading matplotlib (8.9MiB)
 Downloaded networkx
 Downloaded fonttools
 Downloaded pillow
 Downloaded pyproj
 Downloaded numpy
 Downloaded matplotlib
 Downloaded pandas
 Downloaded scipy
 Downloaded rasterio
Installed 24 packages in 198ms
```


## Botanical row-check rerun

2026-12-04 rework. The previously printed row-check now has its full inline environment header and exact command recorded. It reads the original Bot_Dataset.csv from https://zenodo.org/records/14767877, placed at bench-environmental/data/zenodo14767877/Bot_Dataset.csv. The run again gives 239 rows, 42 taxon columns and one duplicate row. This confirms the computation; it does not explain the repository description or change the partial outcome.

Command, from the shared bench root:

```sh
env UV_CACHE_DIR="$PWD/uv-cache" UV_PYTHON_INSTALL_DIR="$PWD/uv-python" MPLCONFIGDIR="$PWD/mpl" XDG_CACHE_HOME="$PWD/cache" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 uv run --managed-python --script scripts/bot_rows.py bench-environmental/data/zenodo14767877/Bot_Dataset.csv > logs/rework-bot-rows.log 2> logs/rework-bot-install.log
```

Script:

```python
# /// script
# requires-python = "==3.12.*"
# dependencies = ["pandas==3.1.2"]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
"""Why does the Italian botanical table hold more rows than the record describes?"""
import sys

import pandas as pd

b = pd.read_csv(sys.argv[1], sep=";", low_memory=False)
print("shape", b.shape)
print("rows with a site name:", b.site_name.notna().sum())
print("rows with every cell empty:", b.isna().all(axis=1).sum())
print("distinct site_code:", b.site_code.nunique(), "| repeated codes:", int(b.site_code.duplicated().sum()))
meta = list(b.columns[: b.columns.get_loc("Triticum aestivum/durum")])
taxa = b.columns[len(meta):]
counts = b[taxa].apply(pd.to_numeric, errors="coerce")
print("metadata columns:", len(meta), "| taxon columns:", len(taxa))
print("rows with no positive taxon value:", int((~counts.gt(0).any(axis=1)).sum()))
print("fully duplicated rows:", int(b.duplicated().sum()))
print("non-numeric text in taxon columns:", int((b[taxa].notna() & counts.isna()).sum().sum()))
named = b[b.site_name.notna()]
print("ubiquity among named rows, top six:",
      named[taxa].apply(pd.to_numeric, errors="coerce").fillna(0).gt(0).mean().sort_values(ascending=False).head(6).round(3).to_dict())
```

Standard output:

```text
shape (239, 63)
rows with a site name: 239
rows with every cell empty: 0
distinct site_code: 123 | repeated codes: 116
metadata columns: 21 | taxon columns: 42
rows with no positive taxon value: 0
fully duplicated rows: 1
non-numeric text in taxon columns: 0
ubiquity among named rows, top six: {'Vitis vinifera': 0.665, 'Triticum aestivum/durum': 0.636, 'Hordeum vulgare': 0.623, 'Cerealia ind': 0.561, 'Juglans regia': 0.456, 'Triticum dicoccum': 0.448}
```

Installation output:

```text
Installed 4 packages in 220ms
```


## Displayed minutes and rework status

2026-12-04. The page displays 1 whole minutes, rounding up the original recorded 39 seconds from an empty folder through environment build and the successful first-light run. This is not the duration of the later bench probe or the whole investigation, and it excludes earlier failed attempts. No new cold timing was substituted. First-light criteria and the original partial outcome are unchanged. The new Bench probe closes the missing import-and-call evidence for this pack; the old review notes above describe the state before rework. PDF/OCR-dependent asks still require supplied text or spreadsheets.


## Standalone bench probe

2026-12-04. Repeated the complete bench qualification after replacing the dependency on another bench's workbook with a direct public PLOS supplement download (273,408 bytes in the original source record). This script creates its own work directory and test files. No earlier first-light run is needed. The original shared probe above is retained; this standalone form is the command to use from a new bench folder with uv available. It completes all eleven package calls with the same printed versions.

```sh
env UV_CACHE_DIR="$PWD/uv-cache" UV_PYTHON_INSTALL_DIR="$PWD/uv-python" MPLCONFIGDIR="$PWD/mpl" XDG_CACHE_HOME="$PWD/cache" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 uv run --managed-python --script bench_probe.py > logs/rework-bench-standalone.log 2> logs/rework-bench-standalone-install.log
```

Create `logs/` before redirecting output (or omit redirection). Full script:

```python
# /// script
# requires-python = "==3.12.15"
# dependencies = ["networkx==3.7", "matplotlib==3.11.2", "numpy==2.5.5",
# "scipy==1.18.1", "pillow==13.0.0", "pyproj==3.8.0", "rasterio==1.5.2",
# "openpyxl==3.1.5", "xlrd==2.0.2", "pandas==3.1.2", "iosacal==0.7.0"]
# [tool.uv]
# exclude-newer = "2026-12-04T00:00:00Z"
# ///
"""Shared bench qualification for field, landscape, chronology and environmental."""
import importlib.metadata as md
import pathlib
import platform
import subprocess
import urllib.request

import networkx as nx
import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
import numpy as np
from scipy import stats
from PIL import Image
from pyproj import Transformer
import rasterio
from rasterio.io import MemoryFile
from rasterio.transform import from_origin
import openpyxl
import xlrd
import pandas as pd
from iosacal import R

out = pathlib.Path("work/rework")
out.mkdir(parents=True, exist_ok=True)
print("Python", platform.python_version(), platform.system(), platform.machine())
print(subprocess.check_output(["uv", "--version"], text=True).strip())
for name in ["networkx", "matplotlib", "numpy", "scipy", "pillow", "pyproj",
             "rasterio", "openpyxl", "xlrd", "pandas", "iosacal"]:
    print(name, md.version(name))
g = nx.DiGraph([(1, 2), (2, 3), (1, 3)])
print("networkx reduced edges", sorted(nx.transitive_reduction(g).edges()))
print("numpy mean", np.mean([1., 2., 3.]))
print("scipy Mann-Whitney", stats.mannwhitneyu([1, 2, 3], [4, 5, 6]).pvalue)
fig, ax = plt.subplots()
ax.plot([1, 2, 3], [1, 4, 9])
fig.savefig(out / "bench_probe.png")
plt.close(fig)
with Image.open(out / "bench_probe.png") as im:
    print("matplotlib figure read by pillow", im.size, im.mode)
print("pyproj origin", Transformer.from_crs(4326, 3857, always_xy=True).transform(0, 0))
with MemoryFile() as mem:
    with mem.open(driver="GTiff", width=2, height=2, count=1, dtype="float32",
                  crs="EPSG:26915", transform=from_origin(100, 200, 1, 1)) as dst:
        dst.write(np.array([[1, 2], [3, 4]], dtype="float32"), 1)
    with mem.open() as src:
        print("rasterio mean", src.read(1).mean(), "CRS", src.crs)
wb = openpyxl.Workbook()
wb.active.append(["count", 372])
wb.save(out / "bench_probe.xlsx")
print("openpyxl roundtrip", openpyxl.load_workbook(out / "bench_probe.xlsx").active["B1"].value)
sheet = out / "FileS1.xls"
if not sheet.exists():
    sheet.write_bytes(urllib.request.urlopen(
        "https://journals.plos.org/plosone/article/file?type=supplementary&id=10.1371/journal.pone.0099845.s013",
        timeout=60).read())
book = xlrd.open_workbook(sheet)
print("xlrd sheet", book.sheet_by_name("Table A NISP").name)
print("pandas grouped sum", pd.DataFrame({"phase": ["A", "A", "B"], "n": [2, 3, 4]}).groupby("phase").n.sum().to_dict())
print("iosacal IntCal20 TEST-1 1000 +/- 30 BP", [(int(i.from_year), int(i.to_year), round(float(i.conf_perc), 3)) for i in R(1000, 30, "TEST-1").calibrate("intcal20").intervals[95]])
print("all bench calls completed")
```

Standard output:

```text
Python 3.12.15 Darwin arm64
uv 0.13.1 (62faed335 2026-10-13 aarch64-apple-darwin)
networkx 3.7
matplotlib 3.11.2
numpy 2.5.5
scipy 1.18.1
pillow 13.0.0
pyproj 3.8.0
rasterio 1.5.2
openpyxl 3.1.5
xlrd 2.0.2
pandas 3.1.2
iosacal 0.7.0
networkx reduced edges [(1, 2), (2, 3)]
numpy mean 2.0
scipy Mann-Whitney 0.1
matplotlib figure read by pillow (640, 480) RGBA
pyproj origin (0.0, 0.0)
rasterio mean 2.5 CRS EPSG:26915
openpyxl roundtrip 372
xlrd sheet Table A NISP
pandas grouped sum {'A': 5, 'B': 4}
iosacal IntCal20 TEST-1 1000 +/- 30 BP [(956, 901, 0.564), (869, 797, 0.389)]
all bench calls completed
```

Standard error was empty.




