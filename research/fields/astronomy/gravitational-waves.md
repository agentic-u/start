---
field: astronomy
slug: gravitational-waves
name: Gravitational waves
revision: draft-1
first_light: run 2026-12-04, macOS arm64, partial (chirp mass passes and revised SNR meets tolerance; original SNR fails and frequency cutoff changed afterwards)
---

# Gravitational waves

## Who this is for

People who work on compact binary coalescences and detector strain: searches, matched filtering, data quality, parameter estimation, populations. Signals: GWOSC, strain, PSD, glitch, template bank, chirp mass, network SNR, false alarm rate, GWTC, LALSuite, PyCBC, Bilby. Gamma-ray burst counterparts are `high-energy`; kilonovae, `time-domain`; pulsar timing arrays, `radio`; numerical relativity, `theory`; detector hardware, `instrumentation`.

## Bench

Python 3.12 in `env/py`. Before installing or importing anything, follow the receipt's cache setup: create the bench-local directories first and set uv, Astropy, XDG, Matplotlib and temporary paths inside the bench. Keep ephemerides and clock downloads there too. The receipt's first-light environment is separate from this larger menu bench.

Install from the bench root:

```
uv venv env/py --python 3.12
uv pip install --python env/py/bin/python numpy==2.3.5 scipy==1.18.1 astropy==8.0.3 lalsuite==8.0.2 gwosc==0.8.3 gwpy==4.1.0 pycbc==2.12.1 bilby==2.8.3 dynesty==3.1.0 h5py==3.16.0 matplotlib==3.11.2 certifi==2026.11.20
```

This resolves NumPy 2.3.5 and SciPy 1.18.1 (PyCBC holds NumPy back). The first-light script declares its own smaller environment.

| Package | For |
| --- | --- |
| `lalsuite` | Waveforms (LALSimulation) |
| `pycbc` | Matched filtering and PSD estimation; the second code here |
| `gwpy` | Time series and Q transforms |
| `gwosc` | Event times and file locations |
| `bilby`, `dynesty` | Bayesian inference; only a toy sampling was run |
| `h5py`, `numpy`, `scipy`, `matplotlib` | Strain files, filtering, figures |
| `astropy` | Units and coordinate support |
| `certifi` | A CA bundle for Python builds that ship none |

Open data, no account: GWOSC strain and event records, and the LIGO document server's noise-subtracted L1 file for GW170817.

AGENTS.md notes for this subfield:

- Say detector frame or source frame for every mass. State the redshift used to convert.
- Times are GPS seconds. State the sample rate and the band in which the file is valid.
- State how the PSD was estimated, the segment, the window and any gate.
- Say single-detector or network SNR, and matched-filter or optimal.
- Name the catalogue release and event version, the waveform approximant and the priors.
- A loud trigger is not a false alarm rate.

## First light

Recover the detector-frame chirp mass and matched-filter SNR of GW170817 from public strain.

Published (Abbott et al. 2019, PRX 9, 011001): detector-frame chirp mass 1.1975 +0.0001 −0.0001 solar masses (low-spin prior), matched-filter SNR 32.4.

1. Fetch the 4096 s H1 and L1 files at 4096 Hz from GWOSC (about 130 MB each).
2. Estimate each PSD with a median Welch average; take 512 s around the event.
3. Locate the Livingston glitch in whitened data and gate it.
4. Filter a grid of non-spinning TaylorF2 templates from 23 to 1600 Hz; combine detectors in quadrature within the light travel time.
5. Controls: ungated L1, LIGO's noise-subtracted L1, and the loudest value away from the event.

Pass, stated beforehand: chirp mass within 0.0005 of 1.1975; H1+L1 SNR within 32.4 ± 1.5.

Run on 2026-12-04: chirp mass 1.1975; H1 18.65, L1 25.17, network 31.33. Glitch 1.012 s before the event time. Ungated L1 24.71; noise-subtracted L1 27.35, network 33.10; loudest value elsewhere 5.53. Partial. Empty folder to revised result: 216 s. The first attempt, integrated to 2000 Hz, gave 28.54 against 32.4 ± 1.5 and failed. The upper frequency cutoff was changed to 1600 Hz after that failure. The GWOSC paper supports excluding the anti-alias roll-off, but this changes an analysis choice, not just an invalid input file. Acceptance thresholds stayed fixed; both criteria pass numerically in the revised run. Script and log: `research/receipts/astronomy-gravitational-waves.md`.

Show the SNR peaks, the chirp mass curve with the published value, the controls, and the failed first attempt. Say that this is a grid search, not parameter estimation.

## Menu

### They would expect

1. "Make me a Q scan of Livingston around the merger." Staff uses GWpy. On this bench the loudest tile is 1.02 s before the event time, at the glitch. Check: against Figure 2 of the discovery paper.
2. "Check the Hanford SNR with PyCBC." Same data and template through PyCBC's filter and PSD tools. On this bench: 18.65 from both.
3. "List every event with a secondary under three solar masses." Staff pulls the GWOSC cumulative event list. On this bench: 9 of 282 events with a secondary mass, on 2026-12-04. Check: release and version beside each.
4. "Get me the Virgo file for this event." Staff resolves the URL with the `gwosc` client and checks the data for gaps and quality before use.
5. "Show me what the gate costs compared with the noise-subtracted file." Three filters on L1, side by side, as above.
6. "How loud does this template get when there is no signal?" Staff scans off-source samples and reports the maximum, labelled as a sanity check, not a background estimate.

### They would not expect

1. "Run this filter on every binary neutron star candidate in the catalogue and table ours beside theirs." Staff estimates downloads and runtime before looping over public strain, keeps misses, and marks events where spins or higher modes make this template inadequate.
2. "Inject a known signal into off-source strain a few hundred times and tell me our bias." Time a small batch first, then injections through the same gate and PSD code, with the recovered distribution.
3. "Have a second agent write the matched filter from scratch without our code or numbers." Two implementations, differences traced.
4. "Estimate the PSD five ways and sweep the frequency limits, and show me what moves." Keep each choice and its effect, including the failed 2000 Hz analysis.
5. "Compare every event's parameters across catalogue releases and list the ones that moved." Staff reads each version from GWOSC and tables changes with the release names.
6. "Set up parameter estimation for this event with my priors, and tell me the cost before you start." Staff times one likelihood in Bilby, states expected hours, and waits. No astrophysical PE was run on this bench.

## How this field checks work

- Data quality and glitches near the event are examined before any filter output is believed.
- Significance comes from a measured background, such as time slides, not from SNR alone.
- A result is repeated with a second pipeline or waveform, and systematics between them are quoted.
- Injections through the same code show what the analysis recovers.
- Posteriors come with priors, sampler settings and convergence.

## Traps

- GWOSC 4 kHz strain is valid only to about 1700 Hz. The roll-off above makes measured noise look tiny and inflates a template norm that runs to Nyquist.
- The L1 glitch overlaps this signal. Gated, ungated and noise-subtracted data give different SNRs; say which.
- The GWOSC event record for GW170817 lists a source-frame chirp mass (1.186) and redshift (0.01); the number reproduced here is detector frame.
- Long strain downloads drop. Resume and verify length.
- With dynesty, Bilby 2.8.3 warned that it ignored the `seed` argument in favour of its own `rstate`. Read warnings before claiming reproducibility.
- Quadrature of single-detector peaks without a time-of-flight cut overstates network SNR.

## Deeper

- Full parameter estimation with Bilby or PyCBC inference: a long compute job, timed before it starts.
- A real search with a template bank and time slides over long stretches: bulk strain downloads and probably a cluster, with their yes for every submission.
- Population inference from released posterior samples.
- Collaboration data and tools behind a login stay theirs.

## Sources

- Abbott et al. 2019, properties of GW170817: https://arxiv.org/abs/1805.11579
- Abbott et al. 2017, discovery: https://arxiv.org/abs/1710.05832
- GWOSC open data description: https://arxiv.org/abs/1912.11716
- GWOSC: https://gwosc.org/
- GW170817 event record: https://gwosc.org/eventapi/json/GWTC-1-confident/GW170817/v3/
- Cumulative event list: https://gwosc.org/eventapi/json/GWTC/
- Noise-subtracted L1 file: https://dcc.ligo.org/public/0146/P1700349/001/L-L1_LOSC_CLN_4_V1-1187007040-2048.hdf5
- LALSuite: https://lscsoft.docs.ligo.org/lalsuite/
- PyCBC: https://pycbc.org/
- GWpy: https://gwpy.github.io/
- gwosc client: https://gwosc.readthedocs.io/
- Bilby: https://bilby-dev.github.io/bilby/
- dynesty: https://dynesty.readthedocs.io/
- uv: https://docs.astral.sh/uv/
