# Reference sample, classified maps and second-interpretation summary for the Arshaly district, Kazakhstan, 1998-2025

Supporting data for the article "Cropland Turnover with Limited Net Change: Peri-Urban Land Change around Astana, Kazakhstan, 1998-2025" (journal Land, MDPI).

Version 1.1, December 2026.

## Contents

| File | Description |
|---|---|
| data/ReferenceSampleLong.csv | Reference sample, one row per location and date (1500 locations x 4 dates = 6000 rows) |
| data/ReferenceSampleWide.csv | The same sample, one row per location with the four reference labels side by side |
| data/SecondInterpretationAgreement.csv | Agreement between the first and the independent second interpretation by date (200 locations x 4 dates) |
| data/SecondInterpretationConfusion.csv | Cross-tabulation of the two interpretations, all dates pooled (800 decisions) |
| data/SecondInterpretationTransitions.csv | Cropland-grassland transitions estimated from both interpretations on the same 200 locations |
| maps/ArshalyLandCover1998.tif, 2008, 2018, 2025 | Classified land cover maps of the district for the four dates (GeoTIFF) |
| scripts/EstimateAreasAndTransitions.py | Script that computes class areas, net changes, transition matrices, bootstrap intervals and map accuracy from data/ReferenceSampleWide.csv |
| scripts/FactorLayersEarthEngine.js | Google Earth Engine script that prepares the covariate layers of the factor analysis (terrain, soils, climate, distance to roads) |
| results/EstimatesOutput.txt | Output of the estimation script as obtained by the authors |

All files are comma-separated text in UTF-8. Coordinates are geographic (WGS 84, decimal degrees).

## Reference sample

The sample is a stratified random sample of 1500 locations (30 m Landsat cells). The strata are the five classes of the 2025 land cover map; locations were selected by simple random sampling without replacement within strata (369 cropland, 412 grassland, 242 woody vegetation, 242 water, 235 built-up). The same 1500 locations were labelled by visual interpretation of Landsat imagery for 1998, 2008, 2018 and 2025.

Columns of ReferenceSampleLong.csv:

| Column | Meaning |
|---|---|
| pointId | Identifier of the location (the same in all files) |
| year | Date of the label: 1998, 2008, 2018 or 2025 |
| longitude, latitude | Centre of the cell, WGS 84, decimal degrees |
| referenceClass | Reference label: Cropland, Grassland, Woody vegetation, Water, Built-up |
| referenceCode | Numeric code of the label: 1 Cropland, 2 Grassland, 3 Woody vegetation, 4 Water, 5 Built-up |
| stratum2025 | Stratum of the location (class of the 2025 map) |
| stratumCellsNh | Number of map cells in the stratum |
| stratumSampleNh | Number of sampled locations in the stratum |
| cellAreaHa | Area of one cell at this latitude, hectares |
| areaWeightHa | Area represented by the location, hectares (stratumCellsNh / stratumSampleNh x cellAreaHa) |

Class definitions: cultivated fallow is assigned to Cropland; abandoned land without signs of cultivation is assigned to Grassland.

## Classified maps

The four GeoTIFF files in the maps folder are the land cover maps of the article. Each file has one band of 8-bit integers on the same grid: geographic coordinates (WGS 84, EPSG:4326), cell size 0.00026949 degrees (about 30 m), 5731 columns by 3828 rows. Cell values: 0 outside the district, 1 Cropland, 2 Grassland, 3 Woody vegetation, 4 Water, 5 Built-up. The 2025 map defines the strata of the reference sample (column stratum2025). Mapped transitions between two dates are obtained by cross-tabulating the two rasters and multiplying the cell counts by the cell area (column cellAreaHa gives the area of a cell at the latitude of each sampled location).

## Interpretation protocol

Each location was assigned to one of the five classes by visual interpretation of the same Landsat imagery that was used for classification, separately for each date and using only the imagery of that date. The interpreter did not see the map classes. Cropland, including cultivated fallow, was distinguished from grassland by three criteria assessed jointly: the structure of the parcel (a distinct field outline with uniform treatment), the state of the surface (signs of tillage and bare soil associated with field operations) and the change during the season (changes consistent with tillage, crop growth and harvest). Abandoned land without signs of cultivation was assigned to Grassland.

## Estimators used in the article

The estimates can be reproduced with the script in the scripts folder (Python 3.9 or later with numpy and pandas), run from the repository root:

    python scripts/EstimateAreasAndTransitions.py

The output is printed and saved to results/EstimatesOutput.txt. Because the bootstrap is random, interval limits can differ from those in the article in the last digit.


- Area of a class at a date: sum of areaWeightHa over the locations with that reference label at that date. For cropland this gives 2413, 2240, 2354 and 2517 km2 in 1998, 2008, 2018 and 2025 (100 ha = 1 km2).
- Area of a transition between two dates: sum of areaWeightHa over the locations with the corresponding pair of labels. For 1998-2025 this gives 553 km2 of cropland-to-grassland change and 651 km2 of grassland-to-cropland change.
- Confidence intervals: bootstrap with 5000 replicates; locations are resampled with replacement within strata, and the four labels of a location are kept together; the 2.5th and 97.5th percentiles are reported.
- Accuracy: overall, user's and producer's accuracy from the area-weighted confusion matrix of each date (the stratum of a location is its class on the 2025 map).

## Second interpretation

A second specialist, who did not take part in the first interpretation, independently labelled 200 of the 1500 locations at all four dates (800 decisions) without access to the first labels or to the map classes. The 200 locations were selected in six groups: grassland to cropland in 2018-2025 (50 of 75), cropland to grassland in 2018-2025 (30 of 54), stable cropland (30 of 182), stable grassland (30 of 264), locations with repeated change (30 of 72) and all other locations (30 of 853). The files give the summary results: agreement and Cohen's kappa by date, the cross-tabulation of the two interpretations, and the cropland-grassland transitions estimated from both interpretations with two-stage weights.

## Other materials

Landsat Collection 2 Level-2 imagery is available from the United States Geological Survey; the identifiers of all scenes are listed in the appendix of the article. District agricultural statistics are published by the Bureau of National Statistics of the Republic of Kazakhstan.

## Code and training data

The classification code and the training sample are available from the corresponding author upon reasonable request.

## Licence and citation

The data are distributed under the Creative Commons Attribution 4.0 International licence (CC BY 4.0). When using the data, please cite the article named above.
