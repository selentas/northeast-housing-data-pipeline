# DS3500_FinalProject

## PIPELINE RUNNING

To run the full data pipeline, first run the data acquisition script by executing python acquire.py. This step 
fetches data from all sources and saves three raw datasets: census.csv, fhfa.csv, and fred_housing_metrics_northeast.csv.
Note: The static dataset hpi_at_county.csv must be present in the same folder to run acquire.py.

Next, run the data processing and merge script by executing python merge.py. This step cleans and standardizes the 
datasets, merges them into a single dataset, and saves the final outputs as final_merged.csv.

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

Finally, rows where all FRED metrics are missing were removed, since they do not provide useful information for analysis.

The final merged dataset is saved as a CSV file. Given the scope of this project — roughly 176 Northeast counties 
across nine years — the output is well within a size range where CSV is readable, portable, and sufficient. The 
overhead of a binary format like parquet is not justified at this scale. If the analysis were expanded to all US 
counties or required repeated large-scale reads, parquet would be the better choice for its columnar compression and 
faster I/O.

## KNOWN DATA QUALITY ISSUES AND HOW THEY ARE HANDLED

Some counties do not have complete FRED data for all metrics. This is handled by using a left join during merging and 
then dropping rows where all FRED metrics are missing.

The datasets originally used inconsistent formats for time variables, such as "Year" versus full date values. These were 
standardized into a single integer "year" column.

Not all FRED series exist for every county, which can lead to missing data during acquisition. This is handled using 
error handling so that missing series are skipped without breaking the pipeline.

FIPS codes can lose leading zeros when read as numeric values, which affects Connecticut counties in particular 
(for example: Fairfield County's FIPS 09001 becomes 9001 as an integer). This is addressed in the acquisition step by 
zero-padding all FIPS codes to exactly 5 characters before filtering, and by storing them as strings throughout 
the pipeline.

Connecticut counties are absent from the final merged dataset. The FHFA county-level House Price Index file does not 
contain county-level data for Connecticut — only metro-area level data using non-county FIPS codes. Since the census and
FRED data are both county-level, there are no matching FIPS keys and Connecticut is excluded from the analysis despite 
being a Northeast state. This is a known limitation of the FHFA data source.

Finally, API responses (especially from Census and FRED) may vary slightly or fail. This is handled through consistent 
request formatting and basic error handling to ensure the pipeline continues running smoothly.