"""
Jane Meng, Sophia Hughes, and Selen Tasatmaz
DS 3500
Final Project: dash_data_layer.py
Data computation layer for the dashboard.

Loads final_merged.csv, calculates year-over-year HPI and income growth rates,
derives the affordability gap, and provides filtering functions for use by the
visualization and dashboard layers.
"""

import pandas as pd

# Constants for column names and file path
FILE_PATH = 'final_merged.csv'
FIPS_COL = 'FIPS'
HPI_COL = 'HPI'
INCOME_COL = 'median_household_income'
YEAR_COL = 'year'
ACTIVE_LISTING_COL = 'active_listing_count'
PRICE_RED_COL = 'price_reduced_count'
URBAN_COL = 'urban_rural'

# columns that will be added:
HPI_GROWTH_COL = 'HPI_growth_rate'
INCOME_GROWTH_COL = 'income_growth_rate'
AFFORDABILITY_COL = 'affordability_gap'
STATE_COL = 'state'

# Initialize columns that cannot be null for analysis
CRITICAL_COLS = [FIPS_COL, YEAR_COL, HPI_COL, INCOME_COL]

# State codes to name mapping
FIPS_TO_STATE = {
    '10': 'Delaware', '23': 'Maine', '24': 'Maryland', '25': 'Massachusetts',
    '33': 'New Hampshire', '34': 'New Jersey', '36': 'New York', '42': 'Pennsylvania',
    '44': 'Rhode Island', '50': 'Vermont', '09': 'Connecticut'
}

# mapping of metric names to column names for scatter plot metric selector
INVENTORY_METRICS_SCATTER = {
    'Active Listing Count': ACTIVE_LISTING_COL,
    'Median Household Income': INCOME_COL,
    'Price Reduced Count': PRICE_RED_COL
}

# mapping of metric names to column names for choropleth map color selector
MAP_METRICS = {
    'Affordability Gap': 'affordability_gap',
    'HPI Growth Rate': 'HPI_growth_rate',
    'Income Growth Rate': 'income_growth_rate',
    'Active Listing Count': ACTIVE_LISTING_COL,
    'Median Household Income': INCOME_COL,
    'Price Reduced Count': PRICE_RED_COL
}

class NortheastUrbanHousing:
    """
    This class encapsulates the data processing for the Northeast urban versus rural
    county housing market.
    """

    def __init__(self, filename = FILE_PATH):
        """
        Initializes the data layer by loading and preprocessing the dataset.
        :param filename: The path to the CSV file containing the merged dataset.
            default is 'final_merged.csv' in the current directory.
        """

        # read data into a dataframe
        self.df = pd.read_csv(filename)
        self.process_data()

    def process_data(self, critical_cols = CRITICAL_COLS):
        """
        Processes the data by dropping rows with null critical columns and
        calculating year-over-year HPI growth rate, income growth rate, and
        the affordability gap (HPI growth minus income growth) per county.

        :param critical_cols: list of column names that cannot be null
        :return: None (modifies self.df in place)
        """
        # ensure FIPS is zero-padded 5-digit string regardless of how pandas reads the CSV
        self.df[FIPS_COL] = self.df[FIPS_COL].astype(str).str.zfill(5)

        # drop rows with null values in critical columns
        self.df = self.df.dropna(subset=critical_cols).reset_index(drop=True)

        # sort by FIPS and year to ensure correct year-over-year calculations
        self.df = self.df.sort_values(by=[FIPS_COL, YEAR_COL])

        # calculate year-over-year HPI growth rate and income growth rate
        self.df[HPI_GROWTH_COL] = self.df.groupby(FIPS_COL)[HPI_COL].pct_change() * 100
        self.df[INCOME_GROWTH_COL] = self.df.groupby(FIPS_COL)[INCOME_COL].pct_change() * 100

        # calculating the affordability gap as the difference between HPI growth and income growth
        # defining affordability gap as HPI growth rate minus income growth rate
        self.df[AFFORDABILITY_COL] = self.df[HPI_GROWTH_COL] - self.df[INCOME_GROWTH_COL]

        # drop rows with null values in the new columns created for growth rates and affordability gap
        self.df = self.df.dropna(subset=[HPI_GROWTH_COL, INCOME_GROWTH_COL, AFFORDABILITY_COL])

        # create the state column by mapping the FIPS codes to state names
        self.df[STATE_COL] = self.df[FIPS_COL].astype(str).str[:2].map(FIPS_TO_STATE)



    def get_state_dropdown_options(self):
        """
        Generates a list of unique states for the dropdown menu in the dashboard.
        :return: List of unique states sorted alphabetically.
        """
        # get unique states for dropdown options
        return sorted(self.df['state'].dropna().unique().tolist())

    def get_urban_rural(self):
        """
        Finds the unique values in the 'urban_rural' column for filtering options.
        :return: List of unique classifications (urban or rural)
        """
        # get unique urban/rural classifications for dropdown options
        return sorted(self.df[URBAN_COL].str.lower().dropna().unique().tolist())

    def get_year_range_slider(self):
        """
        Finds the minimum and maximum years in the dataset for year range slider.
        :return: Tuple of (min_year, max_year) for the slider range.
        """
        # find min year
        min_year = int(self.df[YEAR_COL].min())

        # find max year
        max_year = int(self.df[YEAR_COL].max())

        return (min_year, max_year)

    def get_year_dropdown(self):
        """
        Finds the unique years in the dataset for year dropdown options.
        :return: list of unique years sorted in ascending order.
        """
        # get unique years for dropdown options
        return sorted(self.df[YEAR_COL].dropna().unique().tolist())

    def get_metric_options(self):
        """
        Provides the mapping of metric names to column names for the scatter plot metric selector.
        :return: list of metric name selections.
        """
        # get metric names (keys)
        return list(INVENTORY_METRICS_SCATTER.keys())

    def get_map_metric_options(self):
        """
        Returns the available metrics for the choropleth map color selector.
        :return: list of human-readable metric names
        """
        # get metric names (keys) for map color selector
        return list(MAP_METRICS.keys())

    def filter_data(self, state=None, urban_rural=None, year=None,
                    scatter_metric='Active Listing Count', map_metric='Affordability Gap'):
        """
        Filters the dataset based on the provided parameters for state, urban/rural classification, year, and metric
         for the scatter plot. This function will be used by the visualization layer to dynamically update the
         scatter plot based on user selections in the dashboard.
        :param state: Name of the state to focus on. Default is None, which means no filtering by state.
        :param urban_rural: Urban or rural classification. Default is None, which means no filtering by urban/rural
        :param year: Year to filter the data by. Default is None, which means no filtering by year.
        :param scatter_metric: Metric to filter by for the scatter plot ('Active Listing Count', 'Median Household Income',
            'Price Reduced Count'). Default is 'Active Listing Count'.
        :param map_metric: Metric to filter by for the choropleth map color selector. Default is 'Affordability Gap'.
        :return: filtered dataframe based on the provided parameters
        """
        df = self.df.copy()

        # filter by state if specified
        if state is not None:
            if isinstance(state, list):
                df = df[df['state'].isin(state)]
            else:
                df = df[df['state'] == state]

        # filter by urban versus rural specification
        if urban_rural is not None:
            df = df[df[URBAN_COL].str.lower() == urban_rural.lower()]

        # filter by given year
        if year is not None:
            if isinstance(year, tuple):
                df = df[df[YEAR_COL].between(year[0], year[1])]
            else:
                df = df[df[YEAR_COL] == year]

        # filter by metric for scatter plot, dropping rows with null values in the selected metric column
        if scatter_metric is not None:
            metric_col = INVENTORY_METRICS_SCATTER.get(scatter_metric)
            if metric_col is not None:
                df = df.dropna(subset=[metric_col])
            else:
                raise ValueError(
                    f"Invalid metric: {scatter_metric}. Valid options are: {list(INVENTORY_METRICS_SCATTER.keys())}")

            # filter by map metric, dropping rows with null values in the selected map metric column
        if map_metric is not None:
            map_metric_col = MAP_METRICS.get(map_metric)
            if map_metric_col is not None:
                df = df.dropna(subset=[map_metric_col])
            else:
                raise ValueError(
                    f"Invalid map metric: {map_metric}. Valid options are: {list(MAP_METRICS.keys())}")

        return df