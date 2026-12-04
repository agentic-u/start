---
field: astronomy
slug: time-domain
name: Transients and time-domain astronomy
revision: draft-1
first_light: run 2026-12-04, macOS arm64, partial (standardised scatter and all three fitted coefficients matched; initial count 2219 against 2629 passed only after a class-label fix, and an earlier light-curve refit put 79 of 100 within one published sigma against 90 required)
---

# Transients and time-domain astronomy

## Who this is for

People who find, classify and model transients: supernovae, kilonovae, tidal disruption events and novae, the alert streams that report them, and light-curve fitting at scale. Signals: ZTF, Rubin or LSST alerts, ATLAS, TNS, brokers, forced photometry, SALT, rise time, photometric classification, follow-up triage. For periodic stars as stellar physics use `stars`. For supernova cosmology parameter inference use `cosmology`. For gravitational-wave strain use `gravitational-waves`. For X-ray and gamma-ray transients use `high-energy`. For fast radio bursts use `radio`.

## Bench

Python 3.12.15 managed by uv. `uv run --script work/first-light/timedomain.py` builds the standardisation environment. For the full menu, run the pinned shared bench probe in the receipt; every package below was imported and called, including a synthetic light-curve fit, on 2026-12-04.

| Package | For |
| --- | --- |
| `sncosmo` 2.13.2, `extinction` 0.4.10 | SALT and other supernova models, fitting, simulated light curves, Milky Way dust |
| `iminuit` 2.33.0 | Minimisation |
| `remotezip` 0.12.6 | Reading single files out of a large remote zip by byte range |
| `requests` 2.34.2 | Broker web services |
| `astropy` 8.0.3, `numpy` 2.3.5, `scipy` 1.18.1, `pandas` 2.3.3, `matplotlib` 3.11.2 | Tables, coordinates, cosmology, fits, figures |

Open data used without an account:

- ZTF SN Ia DR2: parameter tables, host tables and forced-photometry light curves (https://ztfcosmo.in2p3.fr/; the archive is about 1.4 GB, read it by range).
- Fink: ZTF alerts at `https://api.ztf.fink-portal.org`, Rubin alerts at `https://api.lsst.fink-portal.org`.
- ALeRCE: `https://api.alerce.online/ztf/v1/`, light curves with non-detections and classifier probabilities.

Needs their own credentials: ZTF forced photometry at IPAC, ATLAS forced photometry, and programmatic access to the Transient Name Server.

AGENTS.md notes for this subfield:

- Say which time system: JD, MJD, observer-frame or rest-frame phase, and the epoch phase is measured from.
- Say which photometry: alert (difference image), forced difference-image, or reference-corrected total.
- Keep non-detections and negative fluxes.
- State the model and its version (SALT2-T21 and SALT3 are different parameter scales).
- State the Galactic reddening map value, law and R_V.
- Spectroscopic classification and photometric classification are reported as different things.

## First light

Standardise the ZTF DR2 Type Ia supernovae from the release tables: recover the Hubble residual scatter, then fit the stretch, colour and environment coefficients yourself.

Published: Rigault et al. 2025, A&A 694, A1, ZTF SN Ia DR2: Overview (arXiv:2409.04346): 2629 non-peculiar SNe Ia pass the basic cuts, with scatter 0.33 mag (nMAD) before standardisation and 0.165 mag nMAD, 0.209 mag standard deviation, after it. Ginolin et al. 2025, A&A 695, A140 (arXiv:2405.20965), volume-limited sample of 938: α = 0.161 ± 0.010, β = 3.05 ± 0.06, γ = 0.143 ± 0.025 mag.

Steps:

1. Read `snia_data.csv` and `localhost_data.csv` out of the release archive by byte range.
2. Keep objects with both quality flags and class `snia` or `snia-cosmo` (both are non-peculiar). Count those whose light-curve parameters the release withholds.
3. Move redshifts to the CMB frame, take flat ΛCDM distances with Ωm = 0.315, and apply the published coefficients, with the local g − z colour step.
4. For z < 0.06, fit α, β, γ by total χ² with the log determinant term, iterating the intrinsic scatter, and reject outliers once by Chauvenet's criterion.

Pass, stated before the script was first run: count within 40 of 2629; unstandardised nMAD within 0.020 mag of 0.33; standardised nMAD within 0.010 of 0.165 and standard deviation within 0.020 of 0.209; α within 0.020, β within 0.12 and γ within 0.050 of the fitted values above.

Result on 2026-12-04: 2628 objects, 2614 with released parameters. Scatter 0.330 mag before, 0.165 nMAD and 0.210 standard deviation after. Fit of 933: α = 0.162 ± 0.007, β = 3.097 ± 0.037, γ = 0.144 ± 0.016. Partial: initial count 2219 against 2629, corrected after changing the class selection; an earlier 100-light-curve refit reached 79 against 90 required and was replaced by this standardisation task. Scripts, outputs, run history and additional scatter comparisons: `research/receipts/astronomy-time-domain.md`.

Show the figure and coefficients. Errors here come from χ² curvature, the paper's from sampling. This standardises released SALT2 parameters; it does not refit light curves.

## Menu

### They would expect

1. "Pull the full alert history for this object and plot it with the limits." Staff retrieves the history available from Fink and ALeRCE, states coverage gaps, keeps non-detections and labels photometry types.
2. "Fit this SN Ia and give me x1, c, t0 and peak magnitude with errors." Staff fits with a named SALT version, shows residuals by band, and repeats with a second.
3. "What do the broker classifiers say about this candidate, and why might they be wrong?" Staff reads the probabilities, the cross-matches and the light curve, and says what spectrum or epoch would settle it.
4. "Give me new Rubin extragalactic candidates and a short list worth following up." Staff pulls tagged alerts from Fink, applies your cuts and shows why each one survived.
5. "Get forced photometry at this position back to before discovery." Needs your IPAC or ATLAS account; staff prepares the request and you approve it.
6. "What has been written about this event?" Staff searches arXiv, opens each hit and cites only what it read.

### They would not expect

1. "Refit the whole volume-limited sample with SALT2 and SALT3 and show me which objects move, and why." Hundreds of fits, each kept with diagnostics and sorted by disagreement. Start the minimiser from `mjd_max_init` in the file header and check the first-pass window.
2. "Simulate thousands of light curves at the real cadence and noise and tell me what my cuts throw away." Staff builds them with sncosmo from the released photometry's sampling and reports recovery against redshift and colour.
3. "Look at every light curve that failed or fit badly and tell me what is wrong with each." Suspected subtraction, classification, redshift and sampling problems, each with its plot and any evidence needed to decide.
4. "Drop one band, then one phase window, and show me which parameters were hanging on them." A table per object and a sample-level summary.
5. "Have a second agent classify these candidates from the light curves alone, then compare with the brokers." Disagreements are the follow-up list.
6. "Read the papers I send you on this class and tabulate rise time, peak magnitude and host redshift with page numbers." Values it cannot find are left empty.

## How this field checks work

- A fitter is run on objects with published parameters before it is used on new ones.
- Efficiency claims rest on injected or simulated light curves with the real cadence and noise.
- Cutouts and residuals are looked at before a candidate is believed.
- A type is claimed from a spectrum; anything else is called a photometric classification.

## Traps

- Taking the brightest high signal-to-noise point as peak time: forced photometry carries spikes far from the event, which pinned fits at their bounds in our refit.
- Treating `snia-cosmo` as the whole non-peculiar DR2 sample; `snia` is non-peculiar too.
- Rows with flags set but empty parameters: the release withholds some nearby objects.
- Reading an alert magnitude as total flux when the reference image contains the source or its host.
- Mixing JD (Fink) with MJD (ALeRCE and the DR2 light curves).
- Comparing x1 across surveys without offsets: the DR2 overview suggests Δx1 = −0.14 for its pocket-effect shift.
- Using DR2 for cosmological parameters. The overview discourages it.
- Inventing a TNS or ZTF name. Resolve it against a broker.

## Deeper

- Physical modelling of kilonovae, TDEs and interacting supernovae with redback or MOSFiT; heavier installs and long sampling runs.
- Their group's broker filters, written and tested on archived alerts before anything is deployed.
- Rubin data beyond alerts, through their data-rights account.
- Follow-up triggers on their own facilities: the staff drafts, they submit.

## Sources

- ZTF SN Ia DR2: https://ztfcosmo.in2p3.fr/
- DR2 overview, Rigault et al. 2025, A&A 694, A1: https://arxiv.org/abs/2409.04346
- Published overview (DOI; publisher access returned 403 during review): https://doi.org/10.1051/0004-6361/202450388
- Published overview, institutional full-text copy: https://researchonline.ljmu.ac.uk/id/eprint/25817/1/ZTF%20SN%20Ia%20DR2%20Overview.pdf
- Ginolin et al., stretch and steps: https://arxiv.org/abs/2405.20965
- Ginolin et al., colour: https://arxiv.org/abs/2406.02072
- Planck 2018 I (solar dipole): https://arxiv.org/abs/1807.06205
- sncosmo: https://sncosmo.readthedocs.io/
- extinction: https://extinction.readthedocs.io/
- iminuit: https://scikit-hep.org/iminuit/
- remotezip: https://github.com/gtsystem/python-remotezip
- Astropy: https://www.astropy.org/
- uv: https://docs.astral.sh/uv/
- Fink: https://fink-broker.org/
- Fink ZTF API: https://api.ztf.fink-portal.org/
- Fink Rubin API: https://api.lsst.fink-portal.org/
- ALeRCE: https://science.alerce.online/
- ZTF data releases at IRSA: https://irsa.ipac.caltech.edu/data/ZTF/docs/releases/
- ATLAS forced photometry: https://fallingstar-data.com/forcedphot/
- Transient Name Server (anonymous access returned 403 during review): https://www.wis-tns.org/
- redback: https://redback.readthedocs.io/
- MOSFiT: https://mosfit.readthedocs.io/
