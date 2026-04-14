"""
Jane Meng, Sophia Hughes, and Selen Tasatmaz
DS 3500
Final Project: dash_viz_layer.py
Visualization layer for the Northeast Housing Affordability dashboard.
Contains one function per visualization, each accepting a filtered DataFrame
and returning a Plotly figure for use by the dashboard layer.

This script contains one function per visualization for the dashboard:
    1. plot_line_chart: multi-line time series showing the average affordability gap over time,
        with one line for urban counties and one line for rural counties. Filterable by state
        via the dashboard state selector. Satisfies the DETAILED DRILL-DOWN requirement.
        Built with Plotly.
    2. plot_scatter: scatter plot of selected inventory metric vs affordability gap,
        colored by urban/rural classification. Interactive via metric selector and year
        filter widgets. Built with Plotly.
    3. plot_top_counties_bar: horizontal bar chart of top N counties ranked by affordability gap
        for the selected year. Supporting detail visualization showing where affordability
        pressure is highest. Built with Plotly.
    4. plot_gap_over_time_by_state: line chart of average affordability gap over time,
        one line per state. Additional high-level trend visualization for state comparisons.
        Built with Plotly.
"""
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from dash_data_layer import (FIPS_COL, YEAR_COL, URBAN_COL,
                             INVENTORY_METRICS_SCATTER, INCOME_COL,
                             HPI_COL, HPI_GROWTH_COL, INCOME_GROWTH_COL,
                             AFFORDABILITY_COL, STATE_COL)

# consistent color palette for urban/rural
URBAN_RURAL_COLORS = {"urban": "#2563EB", "rural": "#16A34A"}


def plot_line_chart(df):
    """
    Plots a multi-line time series showing the average affordability gap over time,
    with one line for urban counties and one line for rural counties. The state
    filter is applied upstream via filter_data before this function is called.

    :param df: filtered DataFrame from dash_data_layer containing affordability_gap,
        urban_rural, and year columns
    :return: Plotly figure with two lines — one for urban, one for rural —
        showing average affordability gap (%) per year, with a zero reference line
        indicating the threshold between affordable and unaffordable growth
    """

    # check if df is empty after filtering
    if df.empty:
        return go.Figure().update_layout(title="No data available for selected filters")

    # aggregate to average affordability gap by year and urban/rural classification
    agg_df = df.groupby([YEAR_COL, URBAN_COL])['affordability_gap'].mean().reset_index()

    # create line plot with Plotly Express
    fig = px.line(
        agg_df,
        x=YEAR_COL,
        y='affordability_gap',
        color=URBAN_COL,
        color_discrete_map=URBAN_RURAL_COLORS,
        markers=True,
        labels={
            'affordability_gap': 'Average Affordability Gap (%)',
            YEAR_COL: 'Year',
            URBAN_COL: 'Classification'
        },
        title='Average Affordability Gap Over Time by Urban/Rural Classification'
    )

    # add zero reference line for affordable vs unaffordable threshold
    fig.add_hline(y=0, line_dash="dash", line_color="gray", opacity=0.5,
                  annotation_text="No Gap", annotation_position="right")

    # layout updates for cleaner look — only 2 legend items so right placement works
    fig.update_layout(
        paper_bgcolor="white",
        plot_bgcolor="white",
        hovermode="x unified",
        margin=dict(l=80, r=150),
        xaxis=dict(showgrid=True, gridcolor="#F0F0F0"),
        yaxis=dict(showgrid=True, gridcolor="#F0F0F0"),
        legend=dict(
            orientation="v",
            yanchor="middle",
            y=0.5,
            xanchor="left",
            x=1.05
        ),
    )

    return fig


def plot_scatter(df, scatter_metric='Active Listing Count'):
    """
    Plots a scatter plot of the selected inventory metric vs affordability gap,
    colored by urban/rural classification. The state, year, and scatter metric
    filters are applied upstream via filter_data before this function is called.

    :param df: filtered DataFrame from dash_data_layer containing affordability_gap,
        urban_rural, and the selected scatter metric columns
    :param scatter_metric: human-readable name of the inventory metric to plot on the x-axis
    :return: Plotly figure with scatter points showing relationship between inventory metric
        and affordability gap, colored by urban/rural classification
    """

    # check if df is empty after filtering
    if df.empty:
        return go.Figure().update_layout(title="No data available for selected filters")

    # get corresponding column name for the selected scatter metric
    metric_col = INVENTORY_METRICS_SCATTER.get(scatter_metric)
    if metric_col is None:
        raise ValueError(f"Invalid scatter metric: {scatter_metric}. Valid options are: {list(INVENTORY_METRICS_SCATTER.keys())}")

    # create scatter plot with Plotly Express
    fig = px.scatter(
        df,
        x=metric_col,
        y='affordability_gap',
        color=URBAN_COL,
        color_discrete_map=URBAN_RURAL_COLORS,
        opacity=0.7,
        labels={
            metric_col: scatter_metric,
            'affordability_gap': 'Affordability Gap (%)',
            URBAN_COL: 'Classification'
        },
        title=f'{scatter_metric} vs Affordability Gap by Urban/Rural Classification'
    )

    # add zero reference line for affordable vs unaffordable threshold
    fig.add_hline(y=0, line_dash="dash", line_color="gray", opacity=0.5,
                  annotation_text="No Gap", annotation_position="right")

    # layout updates for cleaner look — only 2 legend items so right placement works
    fig.update_layout(
        paper_bgcolor="white",
        plot_bgcolor="white",
        hovermode="closest",
        margin=dict(l=80, r=150),
        xaxis=dict(showgrid=True, gridcolor="#F0F0F0"),
        yaxis=dict(showgrid=True, gridcolor="#F0F0F0"),
        legend=dict(
            orientation="v",
            yanchor="middle",
            y=0.8,
            xanchor="left",
            x=1.05
        ),
    )

    return fig


def plot_top_counties_bar(df, n=10, metric=AFFORDABILITY_COL):
    """
    Plots a horizontal bar chart showing the top N and bottom N counties ranked
    by affordability gap. The year and state filters are applied upstream via
    filter_data before this function is called.

    :param df: filtered DataFrame from dash_data_layer containing affordability_gap,
        urban_rural, state, and FIPS columns
    :param n: number of top and bottom counties to display each, default is 10
        (so 20 counties total)
    :param metric: column name to rank counties by, default is AFFORDABILITY_COL
    :return: Plotly figure with a horizontal bar chart showing top N and bottom N
        counties by affordability gap, colored by value (red = positive gap,
        blue = negative gap), with tooltip showing state, FIPS, urban/rural
        classification, and gap value. Bars sorted so highest gap is at top.
    """

    # check if df is empty after filtering
    if df.empty:
        return go.Figure().update_layout(title="No data available for selected filters")

    # aggregate to mean affordability gap per county across all years
    df = df.groupby([FIPS_COL, STATE_COL, URBAN_COL])[metric].mean().reset_index()

    # get top N and bottom N counties by affordability gap
    top_counties = df.nlargest(n, metric)
    bottom_counties = df.nsmallest(n, metric)
    combined = pd.concat([top_counties, bottom_counties])

    # sort so highest gap is at top
    combined = combined.sort_values(metric, ascending=True)

    # create county label for y axis
    combined["county_label"] = combined[STATE_COL] + " — " + combined[FIPS_COL].astype(str).str.zfill(5)

    # create horizontal bar chart colored by gap value (red = unaffordable, blue = affordable)
    fig = px.bar(
        combined,
        x=metric,
        y="county_label",
        color=metric,
        color_continuous_scale="RdBu_r",
        color_continuous_midpoint=0,
        orientation='h',
        hover_data={
            STATE_COL: True,
            URBAN_COL: True,
            FIPS_COL: True,
            metric: ':.2f'
        },
        labels={
            metric: metric.replace('_', ' ').title(),
            "county_label": "County",
            URBAN_COL: "Classification"
        },
        title=f'Top {n} and Bottom {n} Counties by {metric.replace("_", " ").title()}'
    )

    # add zero reference line to mark affordable vs unaffordable threshold
    fig.add_vline(x=0, line_dash="dash", line_color="gray", opacity=0.5)

    # layout updates — uses colorbar not legend so no legend dict needed
    fig.update_layout(
        paper_bgcolor="white",
        plot_bgcolor="white",
        hovermode="y",
        margin=dict(l=80, r=150),
        xaxis=dict(showgrid=True, gridcolor="#F0F0F0"),
        yaxis=dict(showgrid=False, categoryorder="total ascending"),
    )

    return fig


def plot_gap_over_time_by_state(df):
    """
    Plots the average affordability gap over time with one line per state.
    The urban/rural filter is applied upstream via filter_data before this
    function is called.

    :param df: filtered DataFrame from dash_data_layer containing affordability_gap,
        state, and year columns
    :return: Plotly figure with one line per state showing average affordability
        gap (%) per year, with a zero reference line indicating the threshold
        between affordable and unaffordable growth
    """

    # check if df is empty after filtering
    if df.empty:
        return go.Figure().update_layout(title="No data available for selected filters")

    # aggregate to average affordability gap by year and state
    agg_df = df.groupby([YEAR_COL, STATE_COL])['affordability_gap'].mean().reset_index()

    # create line plot with one line per state using distinct color palette
    fig = px.line(
        agg_df,
        x=YEAR_COL,
        y='affordability_gap',
        color=STATE_COL,
        markers=True,
        color_discrete_sequence=px.colors.qualitative.Dark24,
        labels={
            'affordability_gap': 'Average Affordability Gap (%)',
            YEAR_COL: 'Year',
            STATE_COL: 'State'
        },
        title='Average Affordability Gap Over Time by State'
    )

    # increase line width for better readability across 11 states
    fig.update_traces(line=dict(width=2.5))

    # add zero reference line for affordable vs unaffordable threshold
    fig.add_hline(y=0, line_dash="dash", line_color="gray", opacity=0.5,
                  annotation_text="No Gap", annotation_position="right")

    # layout updates — legend placed below chart since 11 states is too many for right side
    fig.update_layout(
        height=600,
        paper_bgcolor="white",
        plot_bgcolor="white",
        hovermode="x unified",
        margin=dict(l=80, r=50, b=200),
        xaxis=dict(showgrid=True, gridcolor="#F0F0F0"),
        yaxis=dict(showgrid=True, gridcolor="#F0F0F0"),
        legend=dict(
            orientation="h",
            yanchor="top",
            y=-0.3,
            xanchor="center",
            x=0.5
        ),
    )

    return fig