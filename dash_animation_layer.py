"""
Jane Meng, Sophia Hughes, and Selen Tasatmaz
DS 3500
Final Project: animation.py

Animation layer for the Northeast Housing Affordability dashboard. Contains one animation:
        - animated choropleth map of the Northeast colored by selected metric,
        animated year by year. Satisfies the HIGH-LEVEL OVERVIEW requirement (shows the full
        Northeast at a glance) and the ANIMATED VISUALIZATION requirement (steps through years
        via a play button). Built with Plotly, satisfying the PLOTLY requirement.
"""
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
from matplotlib.animation import FuncAnimation, FFMpegWriter
import geopandas as gpd
from dash_data_layer import NortheastUrbanHousing, FIPS_COL, YEAR_COL

# output file name
OUTPUT_FILE = "affordability_gap.mp4"

# URL for US county shapefile (Census TIGER boundaries)
COUNTY_SHAPEFILE_URL = "https://www2.census.gov/geo/tiger/GENZ2021/shp/cb_2021_us_county_500k.zip"

# Northeast state FIPS prefixes to clip the map (includes Connecticut)
NORTHEAST_PREFIXES = ("09", "10", "23", "24", "25", "33", "34", "36", "42", "44", "50")

# colormap (red means less affordable, blue means more affordable)
COLORMAP = "RdBu_r"


def load_county_shapes():
    """
    Loads and filters US county shapefile to Northeast states only.

    :return: GeoDataFrame of Northeast county boundaries with FIPS column
    """
    # load US county shapefile from Census TIGER
    gdf = gpd.read_file(COUNTY_SHAPEFILE_URL)

    # create 5-digit FIPS column
    gdf["FIPS"] = gdf["STATEFP"] + gdf["COUNTYFP"]

    # filter to Northeast states only
    gdf = gdf[gdf["FIPS"].str[:2].isin(NORTHEAST_PREFIXES)]

    return gdf[["FIPS", "geometry"]]


def build_animation(data, gdf):
    """
    Builds and saves the animated choropleth map as affordability_gap.mp4.

    :param data: processed DataFrame from NortheastUrbanHousing with affordability_gap column
    :param gdf: GeoDataFrame of Northeast county boundaries
    :return: None (saves affordability_gap.mp4 to current directory)
    """

    # ensure FIPS is zero-padded string for joining
    data = data.copy()
    data[FIPS_COL] = data[FIPS_COL].astype(str).str.zfill(5)

    # get sorted list of years
    years = sorted(data[YEAR_COL].unique())

    # compute symmetric color range across all years for consistent scale
    abs_max = data["affordability_gap"].abs().quantile(0.95)
    vmin, vmax = -abs_max, abs_max
    norm = mcolors.TwoSlopeNorm(vmin=vmin, vcenter=0, vmax=vmax)

    # set up figure and axis
    fig, ax = plt.subplots(1, 1, figsize=(12, 8))
    fig.patch.set_facecolor("#F8F9FA")

    # add colorbar
    sm = plt.cm.ScalarMappable(cmap=COLORMAP, norm=norm)
    sm.set_array([])
    cbar = fig.colorbar(sm, ax=ax, fraction=0.03, pad=0.04)
    cbar.set_label("Affordability Gap (%)\nHPI Growth − Income Growth", fontsize=11)

    def update(year):
        """
        Updates the map for a given year.

        :param year: integer year to render
        :return: None
        """
        # clear previous map
        ax.clear()

        # background color and styling (hide x and y axis lines, tick marks, and labels)
        ax.set_facecolor("#F8F9FA")
        ax.axis("off")

        # filter data to current year and merge with shapefile
        year_data = data[data[YEAR_COL] == year][[FIPS_COL, "affordability_gap"]]
        merged = gdf.merge(year_data, on=FIPS_COL, how="left")

        # plot counties with no data in light gray
        merged[merged["affordability_gap"].isna()].plot(
            ax=ax, color="#D1D5DB", edgecolor="white", linewidth=0.3
        )

        # plot counties with data colored by affordability gap
        merged[merged["affordability_gap"].notna()].plot(
            ax=ax,
            column="affordability_gap",
            cmap=COLORMAP,
            norm=norm,
            edgecolor="white",
            linewidth=0.3,
            legend=False
        )

        # add title and year label
        ax.set_title(
            f"Northeast Housing Affordability Gap — {year}\n"
            f"Red = Home Prices Outpacing Income   |   Blue = Income Keeping Pace\n"
            f"Gray = Insufficient Data for County",
            fontsize=13,
            fontweight="bold",
            pad=12
        )

    # create animation stepping through each year
    ani = FuncAnimation(
        fig,
        update,
        frames=years,
        interval=800,
        repeat=False
    )

    # save as mp4 using ffmpeg
    writer = FFMpegWriter(fps=1.25, bitrate=1800)
    ani.save(OUTPUT_FILE, writer=writer, dpi=150)
    plt.close()
    print(f"Saved animation to {OUTPUT_FILE}")


def main():
    """
    Loads data, loads county shapes, and builds the animation.

    :return: None
    """
    print("Loading and processing data...")
    housing = NortheastUrbanHousing()

    print("Loading county shapefiles...")
    gdf = load_county_shapes()

    print("Building animation...")
    build_animation(housing.df, gdf)


if __name__ == "__main__":
    main()