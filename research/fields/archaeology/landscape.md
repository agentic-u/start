---
field: archaeology
slug: landscape
name: Landscape, GIS and remote sensing
revision: draft-1
first_light: run 2026-12-04, macOS arm64, pass
---

# Landscape, GIS and remote sensing

## Who this is for

Landscape and survey archaeologists who work from LiDAR, aerial and satellite imagery, fieldwalking data and elevation models, and who map, measure and model across areas. Signals: DTM and DSM, hillshade, local relief model, sky-view, point cloud, viewshed, least-cost path, Tobler, NDVI, cropmarks, survey units, site distribution, predictive model, QGIS. Context records belong to `field`, underwater and bathymetric work to `maritime`, agent-based and network modelling as the main method to `computational`, national registers to `heritage`.

## Bench

Python 3.12.15 run with uv 0.13.1. Each script carries its own pinned dependencies in its header. The receipt's dated Bench probe imports and calls every package below.

| Package | For |
| --- | --- |
| `rasterio==1.5.2` | Reading windows of large cloud GeoTIFFs and writing GeoTIFFs a GIS can load |
| `pyproj==3.8.0` | Coordinate reference systems |
| `numpy==2.5.5` | Terrain arithmetic and viewsheds |
| `scipy==1.18.1` | Filtering, connected footprints, least-cost paths |
| `matplotlib==3.11.2` | Hillshades and figures |
| `pillow==13.0.0` | Fitting a hillshade figure into a small palette without losing line colours |

Open sources, none needing an account:

- USGS 3DEP 1 m elevation (United States): cloud GeoTIFFs under https://prd-tnm.s3.amazonaws.com/ and an index service at https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer.
- Copernicus DEM 30 m (global surface model): https://registry.opendata.aws/copernicus-dem/.
- Sentinel-2 L2A through the Earth Search catalogue: https://earth-search.aws.element84.com/v1.

AGENTS.md notes:

- State horizontal reference system, vertical datum, cell size, acquisition dates and product name for every raster.
- Say whether a model is bare earth (DTM) or surface (DSM). Never subtract across datums without converting.
- Read a window, not a tile. Keep the window's bounds and hash.
- A shape in a model is a candidate, recorded as a candidate, until someone checks it by the project's rules.
- Withhold coordinates, extents and anything that would reconstruct a location, unless the person says it is public and permitted.

## First light

**Re-measure the volume of Mound A at Poverty Point, Louisiana, from public 1 m LiDAR.** A public monument and World Heritage property, and a place of Native American heritage.

Published value: approximately 238,500 m3 of earth, taken from the secondary source Grooms, Ward & Kidder 2023, Antiquity 97: 1453-1469, section "Overview of the Poverty Point culture", https://doi.org/10.15184/aqy.2023.155, citing Ortmann & Kidder 2013. The 2013 full text could not be opened; its measurement method remains unverified.

Pass criterion, stated before running: base plane fitted to ground 160-230 m out, footprint above 0.5 m, volume within 15% of the published value, footprint inside the clip.

Result: 252,771 m3, +6.0%. The first attempt failed because the clip cut the footprint; it was re-centred and widened with the method unchanged.

Steps:

1. Read a 1,000 m window of the 1 m product; record product name, datum and hash.
2. Find the summit; fit the base plane; take the connected footprint.
3. Sum volume. Check the footprint stays inside the window.
4. Repeat with other bases and thresholds and list which ones spill.
5. Draw the hillshade with the footprint beside the spread.

Script, full output and probes: `research/receipts/archaeology-landscape.md`. Measured: a little over a minute from an empty folder.

What to show: the hillshade and outline first, then the number, then the choices it depends on.

## Menu

### They would expect

1. "Make hillshades from eight directions and a local relief model for this area." GeoTIFF and figures. Check: features compared across directions.
2. "Measure this earthwork's volume." Base plane, footprint, spread. Check: footprint drawn and inside the window.
3. "What can be seen from this summit?" Line-of-sight on bare earth (about 90% of cells within 450 m on the test mound). Check: observer height stated, vegetation ignored.
4. "How long would it take to walk from here to there?" Tobler least-cost path both ways. Check: barriers and water are yours to add.
5. "List the low-cloud Sentinel-2 scenes over my survey area this summer and map NDVI." Catalogue query and window read. Check: scene identifiers and dates.
6. "Which elevation products cover my area?" Index query with datums. Check: product pages opened.

### They would not expect

1. "Redo my volume with every defensible base and say which sentences survive." Here eight choices gave 203,580 to 256,319 m3 and two spilled. Check: each footprint drawn.
2. "Does the measured footprint reach the edge of my clip?" Automatic edge test. The first attempt here failed it and also missed the true summit. Check: inspect the summit search area separately; the script does not automatically prove it contains the true summit.
3. "Compare the relief in the 1 m and 30 m models over the same square." Matched-window probe: 29.222 m in LiDAR and 32.740 m in Copernicus, using native cells with centres inside the same projected square. Check: unlike surfaces and datums are named; this does not measure lost earthwork volume.
4. "Run a viewshed from every cell along this ridge and rank them." Many repeated sightlines. Needs your points. Check: spot checks in a GIS.
5. "Process every tile across my district the same way and log what failed." Batch with a manifest. Needs disk and time stated first. Check: reruns of random tiles.
6. "Read the survey reports and tell me what ground each one actually covered." Coverage table with page references. Needs supplied page-labelled text; PDF extraction and OCR require additional tools. Check: you open the pages.

## How this field checks work

- Test a detector or measurement on a known feature before an unknown one.
- Report sensitivity to base, threshold, filter radius and illumination.
- Keep the unsearched and unreadable areas visible; absence of a shape is not absence of remains.
- Candidates are checked against records and then on the ground under permission.

## Traps

- A footprint that leaves the window still produces a number.
- A summit search too narrow returns a high point that is not the summit.
- Low thresholds join a mound to the surrounding terrace and quadruple the volume.
- Comparing a surface model with a bare-earth model as if both were ground.
- Geographic coordinates fed to a distance or area calculation.
- Publishing a map, tile index or file name that gives away an unprotected site.
- A search of known-site layers that finds nothing proves nothing.
- The first import of compiled GIS libraries on a slow external disk can stall for many minutes. Work on a local disk.

## Deeper

- QGIS (https://qgis.org/) to inspect the GeoTIFFs the staff writes.
- Point-cloud reclassification where a national bare-earth model smooths low earthworks. Needs the point files and much more disk.
- Predictive modelling from your survey results, with biases in survey coverage modelled. Needs your data, kept local.
- Outside the United States, your national elevation service, after reading its licence.

## Sources

- https://doi.org/10.15184/aqy.2023.155
- https://api.crossref.org/works/10.1002/gea.21430
- https://www.usgs.gov/3d-elevation-program/
- https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer?f=pjson
- https://apps.nationalmap.gov/downloader/
- https://registry.opendata.aws/copernicus-dem/
- https://registry.opendata.aws/sentinel-2-l2a-cogs/
- https://earth-search.aws.element84.com/v1
- https://rasterio.readthedocs.io/
- https://pyproj4.github.io/pyproj/stable/
- https://numpy.org/
- https://scipy.org/
- https://matplotlib.org/
- https://qgis.org/
- https://docs.astral.sh/uv/
