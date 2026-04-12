# DS3500_FinalProject

## PIPELINE RUNNING

To run the full data pipeline, first run the data acquisition script by executing python acquire.py. This step 
fetches data from all sources and saves three raw datasets: census.csv, fhfa.csv, and fred_housing_metrics_northeast.csv.
Note: The static dataset hpi_at_county.csv must be present in the same folder to run acquire.py.

Next, run the data processing and merge script by executing python merge.py. This step cleans and standardizes the 
datasets, merges them into a single dataset, and saves the final outputs as final_merged.csv.

## DATA CLEANING AND JUSTIFICATIONS

Several cleaning steps were applied to ensure consistency across datasets. First, FIPS codes were standardized as 
5-digit strings to ensure accurate merging and to prevent issues with leading zeros being dropped. The datasets were 
then filtered to include only Northeast states using FIPS code prefixes, which focuses the analysis and removes 
irrelevant data.

Year values were standardized across datasets by renaming the FHFA “Year” column to “year” and converting FRED date 
values into integer year format. This ensures all datasets can be merged using consistent keys.

Only relevant columns were selected from each dataset to simplify the data and improve efficiency. The FRED dataset was 
also reshaped from long format to wide format so that each metric becomes its own column, making it easier to merge and
analyze.

A structured join strategy was used: an inner join between census and FHFA ensures only valid overlapping county-year 
observations are kept, while a left join with FRED preserves these rows even if some external metrics are missing.

Finally, rows where all FRED metrics are missing were removed, since they do not provide useful information for analysis.

## KNOWN DATA QUALITY ISSUES AND HOW THEY ARE HANDLED

Some counties do not have complete FRED data for all metrics. This is handled by using a left join during merging and 
then dropping rows where all FRED metrics are missing.

The datasets originally used inconsistent formats for time variables, such as “Year” versus full date values. These were 
standardized into a single integer “year” column.

Not all FRED series exist for every county, which can lead to missing data during acquisition. This is handled using 
error handling so that missing series are skipped without breaking the pipeline.

FIPS codes can sometimes lose leading zeros when treated as numeric values. This issue is addressed by converting all 
FIPS codes to fixed-length strings.

Finally, API responses (especially from Census and FRED) may vary slightly or fail. This is handled through consistent 
request formatting and basic error handling to ensure the pipeline continues running smoothly.
