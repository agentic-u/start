# Vera C. Rubin: cold PROFILE test

Access date: 2026-12-03 Pacific; request timestamps are UTC in the saved ledger. No biography or scientific claim below is supplied from model memory. Numerical thresholds are test choices, not retrieved facts.

## Identity and database counts

The opened paper names Vera C. Rubin at Carnegie Department of Terrestrial Magnetism with Ford and Thonnard; this matches OpenAlex A5075169706 and the Semantic Scholar author linked by the same DOI, while social-science and observatory namesakes are excluded.

ORCID returned zero matches. OpenAlex returned seven candidates: the Carnegie record, social-science namesakes and observatory organisations. A5047506597 has Cannabis and Culture and Caribbean Studies; A5056245132 mixes social-science reviews and Russian history records. A5080510945 has two Gamow-related astronomy records and remains a possible split. Do not add these profile counts together. The paper byline and DOI establish the main match. Semantic Scholar was reached through the paper DOI after its author search returned HTTP 429. The shared PREFACE DOI 10.1111/j.1749-6632.1960.tb39111.x occurs in its profile and the excluded OpenAlex social-science profile, demonstrating a merge problem.

- OpenAlex: 279 works, 14478 citations, h-index 41 on 2026-12-03. These are raw profile counts, not cleaned personal totals.
- Semantic Scholar: 208 works, 9559 citations, h-index 35 on 2026-12-03. These are raw profile counts, not cleaned personal totals.

The works endpoint reports 275 records while the author summary reports 279. Both responses are preserved; this discrepancy is not reconciled. The selected works pages omit topics, so the full field list in PROFILE step 2 was not fulfilled.

## Requests and raw files

- `https://api.openalex.org/authors?search=Vera%20Rubin&per-page=10&select=id,display_name,works_count,cited_by_count,summary_stats,last_known_institutions,orcid` returned HTTP 200: seven author candidates and raw citation metrics; saved as `sources/record/oa.json`.
- `https://pub.orcid.org/v3.0/expanded-search/?q=given-names:Vera%20AND%20family-name:Rubin` returned HTTP 200: empty expanded-search results; saved as `sources/record/orcid.json`.
- `https://api.semanticscholar.org/graph/v1/author/search?query=Vera%20Rubin&fields=name,affiliations,paperCount,citationCount,hIndex,url&limit=10` returned HTTP 429: rate-limit error; saved as `sources/record/ss.json`.
- `https://astroweb.cwru.edu/SPARC/` returned HTTP 200: data archive links and source description; saved as `sources/record/sparc.html`.
- `https://ui.adsabs.harvard.edu/abs/1980ApJ...238..471R/abstract` returned HTTP 202: empty ADS abstract response; saved as `sources/record/paper.html`.
- `https://astroweb.cwru.edu/SPARC/SPARC_Lelli2016c.mrt` returned HTTP 200: galaxy catalogue and Vflat values; saved as `sources/record/table.mrt`.
- `https://articles.adsabs.harvard.edu/pdf/1980ApJ...238..471R` returned HTTP 200: truncated scan, not parseable; saved as `sources/record/paper.pdf`.
- `https://api.openalex.org/works?filter=author.id:A5047506597&per-page=20` returned HTTP 200: social-science namesake bibliography; saved as `sources/record/other.json`.
- `https://astroweb.cwru.edu/SPARC/Rotmod_LTG.zip` returned HTTP 200: truncated archive, not parseable; saved as `sources/record/rot.zip`.
- `https://api.openalex.org/works?filter=author.id:A5075169706&per-page=200&sort=cited_by_count:desc` returned HTTP 200: truncated works response, not parseable; saved as `sources/record/works.json`.
- `https://api.crossref.org/works/10.1086/158003` returned HTTP 200: requested paper bibliographic metadata; saved as `sources/record/paper-record.json`.
- `https://api.semanticscholar.org/graph/v1/paper/DOI:10.1086/158003?fields=title,authors,abstract,year` returned HTTP 200: paper DOI-to-author linkage, abstract withheld; saved as `sources/record/ss2.json`.
- `https://astroweb.cwru.edu/SPARC/Rotmod_LTG.zip` returned HTTP 200: complete rotation-curve archive; saved as `sources/record/rot-full.zip`.
- `https://api.openalex.org/works?filter=author.id:A5075169706,publication_year:1980&per-page=20&select=id,doi,title,publication_year,authorships,abstract_inverted_index,primary_location` returned HTTP 200: researcher records from the requested paper year, including abstracts; saved as `sources/record/sample.json`.
- `https://api.openalex.org/works?filter=author.id:A5075169706&per-page=200&select=id,doi,title,publication_year,authorships,cited_by_count,primary_location&sort=cited_by_count:desc` returned HTTP 200: first 200 of 275 works; saved as `sources/record/works-small.json`.
- `https://api.semanticscholar.org/graph/v1/author/49103319?fields=name,affiliations,paperCount,citationCount,hIndex,papers.title,papers.year,papers.externalIds` returned HTTP 200: author metrics and works, with contamination; saved as `sources/record/ss-author.json`.
- `https://doi.org/10.1086/158003` returned HTTP 202: empty DOI landing response; saved as `sources/record/doi.html`.
- `https://api.openalex.org/works?filter=author.id:A5075169706&per-page=200&page=2&select=id,doi,title,publication_year,authorships,cited_by_count,primary_location&sort=cited_by_count:desc` returned HTTP 200: remaining 75 works; saved as `sources/record/works-page2.json`.
- `https://articles.adsabs.harvard.edu/pdf/1980ApJ...238..471R` returned HTTP 200: complete requested paper scan; saved as `sources/record/paper-full.pdf`.
- `https://api.openalex.org/works?filter=author.id:A5056245132%7CA5080510945&per-page=20&select=id,title,publication_year,authorships,doi` returned HTTP 200: eight records in two ambiguous profiles; saved as `sources/record/splits.json`.
- `https://astroweb.cwru.edu/SPARC/BTFR_Lelli2016a.mrt` returned HTTP 200: published baryonic Tully-Fisher data, not used in calculation; saved as `sources/record/btfr.mrt`.
- `https://arxiv.org/pdf/astro-ph/0103102` returned HTTP 200: LSB halo-density preprint full text; saved as `sources/record/lsb.pdf`.
- `https://arxiv.org/pdf/1307.7116` returned HTTP 200: star-formation preprint full text; saved as `sources/record/recent.pdf`.
- `https://api.crossref.org/works/10.1086/162866` returned HTTP 429: rate-limited, empty response; saved as `sources/record/top1985.json`.
- `https://api.crossref.org/works/10.1086/182804` returned HTTP 429: rate-limited, empty response; saved as `sources/record/top1978.json`.
- `https://api.crossref.org/works/10.1086/320262` returned HTTP 200: LSB paper bibliographic metadata; saved as `sources/record/top2001.json`.
- `https://api.crossref.org/works/10.1086/150317` returned HTTP 200: Andromeda paper bibliographic metadata; saved as `sources/record/top1970.json`.
- `https://arxiv.org/pdf/1606.09251` returned HTTP 200: SPARC methods preprint full text; saved as `sources/record/sparc-paper.pdf`.
- `https://www.aanda.org/articles/aa/full_html/2022/09/aa43916-22/aa43916-22.html` returned HTTP 403: access denied, not opened; saved as `sources/record/modern.html`.

The initial Python HTTPS attempts failed certificate verification before a response existed; curl with normal certificate verification succeeded. Initial 60-second downloads of works.json, rot.zip and paper.pdf were truncated. Parsing failures were kept; complete replacements have distinct names. No credentials or email addresses were sent.

## Research map from opened text

### Outer spiral rotation and mass distribution (1980)

Rubin, Ford and Thonnard 1980, ApJ 238, 471-487. Major-axis optical spectra show non-declining outer curves; section VIII says only the largest galaxies are flat, while many still rise.

### Inner density profiles of low surface brightness galaxies (2001)

de Blok, McGaugh, Bosma and Rubin 2001, DOI 10.1086/320262. The opened preprint derives halo density slopes from high-resolution rotation curves and tests sensitivity to spatial resolution and beam smearing.

### Star formation and exponential outer disks (2013)

Hunter et al. 2013, AJ 146, 92. Deep H-alpha, optical and 2MASS photometry with neutral-hydrogen maps compare local star formation and gravitational stability in NGC 801 and UGC 2885.

The rotation paper sections II-III describe optical spectroscopy at Kitt Peak and image-tube measurements; sections VII-VIII address large disks and mass beyond the optical image. SPARC supplies open tabulated HI plus H-alpha curves and baryonic contributions; these are modern reductions, not the original optical plates. The LSB preprint sections 2-3 transform rotation curves into spherical halo densities under minimum-disk assumptions; spatial resolution is a stated limitation. The star-formation paper sections 2 and 5 name Hall, KPNO and WSRT observations, WHISP archival HI, 2MASS, and the Miriad reduction package. No code repository was identified in these opened passages. The opened SPARC methods preprint sections 2-3 describes catalogue distances, inclination and hybrid rotation curves; Vflat is a published flat-part estimator rather than the mean used here.

Open questions, exact excerpts from the opened papers:

- Rubin et al., section VIII, p. 486: "Is the luminous matter only a minor component of the total galaxy mass?"
- Hunter et al., section 5, preprint p. 22: "Perhaps clumps in dIrr galaxies play the role of scattering centers to make the disks exponential".

The first quote motivates extended HI measurements; the second leaves the mechanism for exponential disks unresolved in that paper. These are historical questions, not claims that they remain unanswered today. Where the field moved: the opened SPARC site and catalogue demonstrate later open HI plus H-alpha compilation, but a current literature survey for all threads was not completed.

Questions that would have been asked: which candidate records are yours, where is your own permitted paper library, what is wrong in this map, and what work is absent from it? The subject is deceased per the test prompt; no answers are invented.

## First light

The opened ADS scan, abstract and section VII explicitly identify UGC 2885 in the sample. It appears as UGC02885 in the SPARC catalogue and archive. Section VIII corrects the shorthand that all curves are flat: most still rise, and only the largest are flat at the measured outer radii. Table 1, p. 472, was rendered and rotated for visual inspection: U2885 has adopted Vmax = 280 km/s, inclination 65 degrees and distance 118 Mpc. Table 3, p. 479, gives a smoothed 280 km/s at 62 and 84 kpc. The modern outer mean is 13 km/s or 4.64 percent higher than the historical adopted Vmax, but the estimators, adopted distances and inclination differ. No uncertainty is printed beside that historical Vmax.

The sample in Table 1 is NGC 4605, 1035, 4062, 2742, 701, 2608, 3495, 1087, UGC 3691, NGC 4682, 3672, 1421, 2715, 4321, IC 467, NGC 7541, 7664, 2998, 753, 801 and UGC 2885. The saved table image is table1-rotated.png.

Before computing: select UGC02885 only if membership in the opened Rubin paper is verified. Define outer half by radius >= (minimum radius + maximum radius)/2. Pass if (maximum velocity - minimum velocity)/mean velocity < 0.20, the outer endpoint is closer to a constant velocity than to a point-mass Keplerian prediction normalised at the first outer-half point, and the outer-half mean is within 10 percent of SPARC Vflat. These are descriptive tolerances, not a significance test. Retain measurement errors, and do not claim that a point-mass curve models an extended luminous disk.


The SPARC text columns are radius in kpc, observed rotation velocity and its error in km/s, then gas/disk/bulge contributions and surface brightnesses. The catalogue byte-column description does not match the spacing of this returned row; the failed fixed-width parse is retained in the execution history, and the successful parser uses the whitespace-separated columns.

All source paths in this receipt are relative to the test run folder, rather than to this Markdown file. Run from that folder after fetching the exact URLs above with `py/bin/python fetch.py filename URL`. Install numpy, matplotlib, pillow and pypdf with the test prompt's uv environment and cache settings. Download the archive as rot-full.zip and the catalogue as table.mrt. Then run `py/bin/python analyse.py` and `py/bin/python plot.py`. The elapsed minutes field is wall time since the first saved request, including installation and retrieval, not an isolated calculation timer.

Fetcher:

```python
import urllib.request, urllib.error, json, pathlib, sys, datetime, subprocess
root=pathlib.Path(__file__).parent
def fetch(name,url):
    request=urllib.request.Request(url,headers={'Accept':'application/json' if 'orcid' in url else '*/*','User-Agent':'public-research-test/1.0'})
    r=subprocess.run(['curl','-L','--max-time','300','-sS','-H','Accept: application/json' if 'orcid' in url else 'Accept: */*','-o',str(root/name),'-w','%{http_code}\n%{url_effective}',url],capture_output=True,text=True)
    status,final=r.stdout.split('\n',1); data=(root/name).read_bytes()
    with (root/'requests.jsonl').open('a') as f: f.write(json.dumps(dict(file=name,url=url,final=final,status=status,date=datetime.datetime.now(datetime.timezone.utc).isoformat()))+'\n')
    print(name,status,len(data),r.returncode,r.stderr)
if __name__=='__main__': fetch(sys.argv[1],sys.argv[2])
```

The data-selection and calculation script is:

```python
from pathlib import Path
import json,zipfile,statistics,math
r=Path(__file__).parent
z=zipfile.ZipFile(r/'rot-full.zip'); z.extract('UGC02885_rotmod.dat',r)
rows=[list(map(float,l.split())) for l in (r/'UGC02885_rotmod.dat').read_text().splitlines() if l.strip() and not l.startswith('#')]
outer=[p for p in rows if p[0]>=(rows[0][0]+rows[-1][0])/2]
mean=statistics.mean(p[1] for p in outer); spread=(max(p[1] for p in outer)-min(p[1] for p in outer))/mean
sem=math.sqrt(sum(p[2]**2 for p in outer))/len(outer)
kepler=outer[0][1]*math.sqrt(outer[0][0]/outer[-1][0])
cat=next(l for l in (r/'table.mrt').read_text().splitlines() if l.strip().startswith('UGC02885'))
vflat=float(cat.split()[15]); err=float(cat.split()[16])
result=dict(n=len(rows),outer_n=len(outer),radius=[outer[0][0],outer[-1][0]],mean=mean,measurement_sem=sem,spread=spread,published=vflat,published_error=err,relative_difference=abs(mean-vflat)/vflat,endpoint=outer[-1][1],constant_endpoint=outer[0][1],kepler_endpoint=kepler)
result['pass']=spread<.20 and abs(outer[-1][1]-outer[0][1])<abs(outer[-1][1]-kepler) and abs(mean-vflat)/vflat<.10
(r/'result.json').write_text(json.dumps(result,indent=2)); print(json.dumps(result,indent=2))
```

Output:

```json
{
  "n": 19,
  "outer_n": 10,
  "radius": [
    38.97,
    74.07
  ],
  "mean": 293.0,
  "measurement_sem": 3.162277660168379,
  "spread": 0.05802047781569966,
  "published": 289.5,
  "published_error": 12.0,
  "relative_difference": 0.012089810017271158,
  "endpoint": 298.0,
  "constant_endpoint": 281.0,
  "kepler_endpoint": 203.82166757969972,
  "pass": true
}
```

Pass. Outer mean 293.0 ± 3.16 km/s (measurement-only standard error) versus SPARC 289.5 ± 12.0 km/s. The outer range is 5.80 percent and the mean difference 1.21 percent. At the last radius the observed value is 298.0 km/s; the anchored constant is 281.0 and the point-mass prediction 203.82 km/s. The point-mass contrast assumes the gravitating visible mass is enclosed within the anchor radius; an extended luminous disk is not literally a point mass. This is not an independent-data measurement of dark matter or a statistical rejection of every baryonic mass model.

Historical comparison: Table 1 Vmax is 280 km/s, read visually from the saved scan. The modern mean is 4.64 percent higher. This comparison is descriptive because the estimators and geometric assumptions differ. The gold line uses the SPARC value.

The independent arithmetic path in check.py used numpy.loadtxt, a radius mask, numpy.mean and numpy.ptp and returned 293.0 and 0.05802047781569966, matching the standard-library result. This checks arithmetic, not data provenance or astronomy independently.

The plot script is:

```python
from pathlib import Path
import os,json,math
r=Path(__file__).parent
os.environ['MPLCONFIGDIR']=str(r/'mpl')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from PIL import Image
rows=[list(map(float,l.split())) for l in (r/'UGC02885_rotmod.dat').read_text().splitlines() if l.strip() and not l.startswith('#')]
s=json.loads((r/'result.json').read_text()); x=[p[0] for p in rows]
plt.rcParams.update({'font.size':13,'axes.spines.top':False,'axes.spines.right':False,'figure.facecolor':'#fbf9f4','axes.facecolor':'#fbf9f4'})
fig,ax=plt.subplots(figsize=(10,5.6),dpi=120)
ax.errorbar(x,[p[1] for p in rows],yerr=[p[2] for p in rows],fmt='o',color='#1c2545',capsize=3,label='SPARC observed rotation')
ax.axhline(s['published'],color='#d49a00',label=f"SPARC flat velocity: {s['published']} ± {s['published_error']} km/s")
outer=[p for p in rows if p[0]>=s['radius'][0]]
ax.plot([p[0] for p in outer],[outer[0][1]*math.sqrt(outer[0][0]/p[0]) for p in outer],'--',color='#8a8f9c',label='Keplerian: visible matter enclosed inside anchor radius')
ax.set(title='UGC 2885 rotation curve',xlabel='Radius (kpc)',ylabel='Rotation velocity (km/s)')
ax.legend(loc='lower right',fontsize=11); fig.subplots_adjust(left=.10,right=.97,bottom=.14,top=.90)
path=r/'profile-vera-rubin.png'; fig.savefig(path,dpi=120)
im=Image.open(path); assert im.size==(1200,672); assert path.stat().st_size<200000
print(im.size,path.stat().st_size,matplotlib.__version__)
```

## Self-audit against the bar

The numerical first light is computed from saved open data and passes its stated tolerances. It corroborates the historical non-decline result with modern data. It does not reproduce the original observational reduction, complete every PROFILE step, or independently validate the full career map. Failed URLs remain failures, so the strict every-URL-resolves bar is not met.

- Not all five most cited papers were opened; only the requested paper plus the LSB and star-formation papers were read in full-text extracts.
- No complete career map or thread-by-thread current literature survey was completed. The map below is limited to three opened papers.
- The original paper gives no uncertainty beside its adopted UGC 2885 Vmax of 280 km/s in Table 1; it is not the same estimator or radial scale as the modern outer-half mean.
- OpenAlex A5080510945 has two astronomy-related records and is a possible split, not an accepted merge; no combined h-index was computed.
- Semantic Scholar contains the same PREFACE DOI as the excluded social-science OpenAlex profile, plus later observatory-related entries. Its h-index is an uncorrected database value.
- No local private papers or reference library were opened; no living person was asked to confirm identity.
- The strict every-URL-resolves bar falls short for the empty ADS abstract response and the initial Semantic Scholar rate limit. Both are retained as failures.
- The result is modern-data corroboration, not reproduction of the original spectra, reduction pipeline or exact historical velocity.
- Distance and inclination uncertainty and correlated measurement errors are not included in the quoted measurement-only standard error; no dark-matter model was fitted.

## Problems in PROFILE.md

- An ORCID iD does not settle identity at once: the identifier must be authenticated or matched to the supplied person and works.
- Stopping when identity is certain conflicts with the requested cross-index h-index comparison and split-profile audit.
- No pagination instructions, required API fields, rate-limit handling, response-completeness checks or budget bound are supplied for the full works list.
- No machine-readable identity decision records uncertain matches, rejected candidates, merges or contaminated profiles; the person cannot correct the demonstration.
- The last five years is ambiguous for a deceased researcher, especially when indexes attribute observatory work or later digitisation dates to that person.
- Three to seven threads and updates for every active thread impose breadth before the amount of opened evidence or a stopping rule is known.
- The sources table blurs fields: h-index needs OpenAlex summary_stats.h_index, Semantic Scholar needs fields=hIndex; arXiv is a preprint index rather than an author identity authority.
- Step 5 requests original data and method, then permits a standard result; it needs an explicit label for modern-data corroboration versus original-result reproduction.
- There is no instruction to preregister the estimator, radial interval, numerical tolerance or shared systematic errors, and no required independent check format.
- The public instruction assumes a living consenting subject and lacks a deceased-public-figure path; the test prompt supplied that adaptation.
- A researcher correction can settle personal intent and identity claims but cannot override external measurements or bibliographic evidence without preserving the conflict.

Raw-response location (relative to the test run folder): `sources/record`. The raw response ledger is `requests.jsonl`; complete calculations are `result.json`; the preregistered criterion is `criterion.md`. Plot verification: 1200 by 672 pixels, 62996 bytes, Matplotlib 3.11.2. Resolved package versions are in requirements.lock.txt.
