---
field: astronomy
slug: instrumentation
name: Instruments, observing and pipelines
revision: draft-1
first_light: run 2026-12-04, macOS arm64, partial (gain within 3 percent; unclipped read noise 3.4943 and 8.1971 instead of 2.68021 and 2.90123 ADU)
---

# Instruments, observing and pipelines

## Who this is for

People who build, characterise and run astronomical instruments: detector testing, calibration plans, reduction pipelines, exposure-time estimates, observation preparation and proposals. Signals: CCD, photon transfer curve, gain, read noise, linearity, flat field, zero point, ETC, OB, Phase 1 and Phase 2, FORS2, ccdproc. If the question is the science in a light curve, use `exoplanets` or `time-domain`; interferometer calibration belongs to `radio`; X-ray and gamma-ray response files to `high-energy`.

## Bench

Python 3.12.15 managed by uv 0.13.1. All seven packages below were imported and called in the receipt's dated Bench probe. The first result needs only the first four and runs with its own pinned header. The raw-frame reader was exercised with Apple gzip 475.

| Package | Pinned | For |
| --- | --- | --- |
| `numpy` | 2.5.5 | Frame arithmetic and statistics |
| `astropy` | 8.0.3 | FITS, units, times, coordinates |
| `matplotlib` | 3.11.2 | Figures |
| `requests` | 2.34.2 | Archive and database queries |
| `ccdproc` | 2.5.1 | Combining and calibrating CCD frames |
| `photutils` | 3.1.1 | Aperture photometry and source measurement |
| `astroplan` | 0.10.1 | Twilight, airmass and observability |

Open archives, none needing an account:

- ESO Science Archive: ADQL through TAP (`https://archive.eso.org/tap_obs/sync`, table `dbo.raw`); public raw files from `https://dataportal.eso.org/dataPortal/file/<dp_id>`, served as `.fits.Z`, which the system `gzip -dc` reads.
- ESO QC1 database: the observatory's pipeline measurements per exposure, browsable on the web and queryable by form POST to `https://archive.eso.org/qc1/qc1_cgi`.
- SVO Filter Profile Service: transmission curves by facility and instrument.
- Las Cumbres Observatory archive: public frames through `https://archive-api.lco.global/frames/`.

AGENTS.md notes:

- A detector number belongs to a chip, a read mode, a binning and a date. State all four.
- State whether a gain is e-/ADU or its inverse. ESO headers carry both `DET.OUT1.CONAD` (e-/ADU) and `DET.OUT1.GAIN`.
- Header gain and read noise are setup values, not measurements.
- Say how outliers were rejected whenever a noise figure is quoted, and give the number without rejection too.
- ESO file names carry UT. QC1 `civil_date` can be a day earlier than the date in the file name; match rows on file name or template start.

## First light

Measure the conversion factor and read noise of both MIT CCDs of VLT FORS2 from public raw frames, and compare with ESO's own quality-control values for the same exposures.

1. Query the ESO archive for the detector-monitoring template `FORS2_img_tec_detLin` that started 2019-02-07T18:22:01 (58 frames, read mode 200Kps/2ports/low_gain, binning 2x2) and the first two daytime biases per chip from 09:12 UT. Download, 194 MB.
2. Query QC1 tables `fors2_detmon` and `fors2_bias` for the same exposures.
3. Remove the overscan level and a master bias; in 50x50 pixel boxes take half the variance of each flat-pair difference against the mean signal; fit a straight line.
4. Take the difference of the two daytime biases in the central 1600x400 pixels; standard deviation over root 2.

Partial against the original criteria: gain within 3 percent of QC1 on both chips passes; read noise without rejection within 3 percent fails. Last run: gain 1.2228 and 1.2161 e-/ADU against 1.24561 and 1.22711. Unclipped read noise is 3.4943 and 8.1971 ADU against 2.68021 and 2.90123. A one-pass 5-MAD-sigma clip gives 2.6824 and 2.8977 ADU, rejecting 0.0012 and 0.0045 percent of pixels. That rule was added after the failure was seen; it does not turn the original test into a pass. ESO's raw-bias algorithm describes no rejection.

Show the person the two transfer curves with residuals, both sets of numbers and the QC1 links. Then show that variance over signal falls by about 4 percent up to 44000 ADU, and ask how they would treat it. Scripts, output and times: `research/receipts/astronomy-instrumentation.md`.

## Menu

### They would expect

1. "Make master bias and master flats for this night and tell me what you rejected." Staff queries the archive for the night's calibrations, combines with ccdproc, and reports frame lists and rejected pixels. Checked against frame headers and QC1 for the same files.
2. "Measure gain and read noise for this detector in this mode." The first-light method on their template. Checked against the observatory database or their lab values, with and without rejection.
3. "Do aperture photometry on this standard field and give me the zero point." Staff measures with photutils against a catalogue they name. Checked by scatter between stars and a second aperture size.
4. "Which of my targets are observable from Paranal that night, and when?" astroplan twilight, airmass and constraints. Checked by reproducing one altitude independently with astropy.
5. "Get me the throughput curves for the filters I am proposing." SVO filter service. Checked against the observatory's instrument page.
6. "Find every public raw frame taken with this instrument setup." ADQL on ESO TAP. Checked by counting against the template's expected sequence.

### They would not expect

1. "Run the transfer curve on every monitoring block for a whole year and show me the drift." Staff loops over templates, compares each with its QC1 row, and plots both. Needs about 190 MB per block; say the total before downloading.
2. "Measure the pixel correlations and tell me how much our gain is biased." Covariances against signal and lag. Checked by the intercept returning to the bias variance.
3. "Reduce this night twice, with two independent pipelines, and show me where they differ." A second agent works from the raw frames without seeing the first one's numbers; a second pipeline needs its own installation and verification first.
4. "Read the QC1 history of this parameter and find every step, then match it to the instrument's logged interventions." Staff queries years of QC1 rows and reads the history tables on the QC pages.
5. "Inject known flux into our frames and tell me what the pipeline loses." Synthetic sources or ramps added to raw frames, recovered end to end.
6. "Check every number in the detector table of our proposal against the archive." Each value traced to a frame or database row, with the ones that cannot be traced listed.

## How this field checks work

- Compare with the observatory's own measurement on the same exposures before comparing with a handbook value.
- Residuals of every fit are plotted, not only the fit.
- Pairs of identical exposures remove fixed pattern; lamp drift is checked through the pair's mean ratio.
- A result is repeated with different box sizes, signal ranges and rejection thresholds, and the spread is reported.
- Calibration frames are matched on chip, read mode, binning and date from headers, never from file names.

## Traps

- Taking header `RON` as measured: chip CCID20-14-5-3 says 2.70 e- in the header; the frames give 3.28 e-.
- Fitting a linear transfer curve and ignoring correlated pixels: here the intercept is 84 to 105 ADU^2 where the bias pairs give 7 to 9, and the gain shifts by about 2 percent when covariances are included.
- A few hot or struck pixels setting a standard deviation (8.2 ADU against 2.9 on chip 2).
- Vignetted regions of FORS2 chip 2 included in flat statistics.
- Mixing chips: each FORS2 raw file here is one CCD; sort by `DET CHIP1 ID`.
- Assuming QC1 column names; the ASCII output is space-aligned, and column lists differ between tables.

## Deeper

- ESO's own reduction recipes and instrument pipelines: a separate, larger install that has not been run here.
- The ESO exposure time calculators at https://etc.eso.org/ for proposal estimates.
- Gemini's archive (https://archive.gemini.edu/) for other detectors; proprietary data need their own login.
- Their lab's detector bench: their frames, their read-out electronics, read-only unless they say otherwise.
- Infrared arrays: up-the-ramp fitting and persistence need their own first result before any claim.

## Sources

- ESO archive programmatic access: https://archive.eso.org/programmatic/
- ESO Science Archive: https://archive.eso.org/cms.html
- FORS2 QC1, detector monitoring: https://www.eso.org/observing/dfo/quality/FORS2/qc/detmon_qc1.html
- FORS2 QC1, bias and read noise: https://www.eso.org/observing/dfo/quality/FORS2/qc/bias_qc1.html
- QC1 database browser: https://archive.eso.org/qc1/qc1_cgi?action=qc1_browse_table&table=fors2_detmon
- FORS2 instrument: https://www.eso.org/sci/facilities/paranal/instruments/fors.html
- ESO ETC: https://etc.eso.org/
- ccdproc: https://docs.astropy.org/projects/ccdproc/en/latest/
- photutils: https://docs.astropy.org/projects/photutils/en/stable/
- astroplan: https://astroplan.readthedocs.io/en/latest/
- astropy: https://www.astropy.org/
- SVO Filter Profile Service: https://svo2.cab.inta-csic.es/theory/fps/
- LCO archive: https://archive.lco.global/
- Gemini archive: https://archive.gemini.edu/
- uv: https://docs.astral.sh/uv/
- Janesick 2007, Photon Transfer, SPIE: https://doi.org/10.1117/3.725073
- Antilogus et al. 2014, JINST 9, C03048: https://doi.org/10.1088/1748-0221/9/03/C03048
- Astier et al. 2019, A&A 629, A36: https://arxiv.org/abs/1905.08677
