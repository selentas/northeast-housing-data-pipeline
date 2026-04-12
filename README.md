# DS3500_FinalProject

## PIPELINE RUNNING

To run the full data pipeline, first run the data acquisition script by executing python acquire.py. This step 
fetches data from all sources and saves three raw datasets: census.csv, fhfa.csv, and fred_housing_metrics_northeast.csv.

Next, run the data processing and merge script by executing python merge.py. This step cleans and standardizes the 
datasets, merges them into a single dataset, and saves the final outputs as final_merged.csv.

The static datasets hpi_at_county.csv and Ruralurbancontinuumcodes2023.csv must both be present in the same folder to 
run the pipeline. hpi_at_county.csv is required by acquire.py and Ruralurbancontinuumcodes2023.csv is required by 
merge.py.

## DATA CLEANING AND JUSTIFICATIONS

Several cleaning steps were applied to ensure consistency across datasets. First, FIPS codes were standardized as 
5-digit zero-padded strings to ensure accurate merging and to prevent issues with leading zeros being dropped. When 
loaded from the FHFA source file, codes are explicitly padded using .str.zfill(5) before any filtering or merging 
occurs. This prevents Connecticut counties and other states with leading zeros from being misidentified or dropped 
during string-prefix filtering.

The datasets were then filtered to include only Northeast states using FIPS code prefixes, which focuses the analysis 
and removes irrelevant data.

Year values were standardized across datasets by renaming the FHFA "Year" column to "year" and converting FRED date 
values into integer year format. This ensures all datasets can be merged using consistent keys.

Only relevant columns were selected from each dataset to simplify the data and improve efficiency. The FRED dataset was 
also reshaped from long format to wide format so that each metric becomes its own column, making it easier to merge and
analyze.

A structured join strategy was used: an inner join between census and FHFA ensures only valid overlapping county-year 
observations are kept, while a left join with FRED preserves these rows even if some external metrics are missing.

Rows where all FRED metrics are missing were removed, since they do not provide useful information for analysis.

Urban/rural classification was added using the 2023 USDA Rural-Urban Continuum Codes, a static CSV file read directly 
in merge.py. Counties with codes 1–3 are classified as urban and codes 4–9 as rural. This classification is treated as 
a fixed county attribute across the full 2015–2023 study period, which is standard practice given how rarely county-level
designations change.

The final merged dataset is saved as a CSV file. Given the scope of this project, the output is well within a size range where CSV is readable, portable, and sufficient. 

## KNOWN DATA QUALITY ISSUES AND HOW THEY ARE HANDLED

Some counties do not have complete FRED data for all metrics. This is handled by using a left join during merging and 
then dropping rows where all FRED metrics are missing.

The datasets originally used inconsistent formats for time variables, such as "Year" versus full date values. These were 
standardized into a single integer "year" column.

Not all FRED series exist for every county, which can lead to missing data during acquisition. This is handled using 
error handling so that missing series are skipped without breaking the pipeline.

FIPS codes can lose leading zeros when read as numeric values. This is addressed in the acquisition step by 
zero-padding all FIPS codes to exactly 5 characters before filtering, and by storing them as strings throughout 
the pipeline.

Connecticut counties are absent from the final merged dataset. Connecticut abolished its county governments in 1960,
and as a result the FHFA does not publish county-level House Price Index data for Connecticut. Instead, FHFA reports
data at the planning region level using non-county FIPS codes (e.g. 09120 for Greater Bridgeport). Since the census
and FRED data are both organized at the county level, there are no matching FIPS keys and Connecticut is excluded
from the analysis. A best-effort crosswalk between FHFA planning region codes and former county FIPS codes is used
to approximate Connecticut county-level HPI where possible.

![Connecticut Planning Regions and Former Counties](ct_planning_regions.png)

Finally, API responses (especially from Census and FRED) may vary slightly or fail. This is handled through consistent 
request formatting and basic error handling to ensure the pipeline continues running smoothly.
