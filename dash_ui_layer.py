"""
Jane Meng, Sophia Hughes, and Selen Tasatmaz
DS 3500
Final Project: dash_ui_layer.py
Panel dashboard for the Northeast Housing Affordability dashboard.
Assembles all widgets, visualizations, and layout for the interactive dashboard.

To launch the dashboard, run:
    python dash_ui_layer.py

Tabs:
    1. Overview: average affordability gap over time by state with numeric metrics
    2. Urban & Rural Trends: urban vs rural affordability gap over time, filterable by state
    3. Inventory Analysis: scatter plot of inventory metric vs affordability gap
    4. County Rankings: top and bottom counties by affordability gap
    5. Animation: animated choropleth map of affordability gap over time
"""

import panel as pn
from dash_data_layer import NortheastUrbanHousing
from dash_viz_layer import (
    plot_line_chart,
    plot_scatter,
    plot_top_counties_bar,
    plot_gap_over_time_by_state
)

# card width for sidebar
CARD_WIDTH = 320

# instantiate the data layer at module level so all callbacks can access it
housing = NortheastUrbanHousing()


# --- CALLBACK FUNCTIONS FOR DYNAMIC CONTENT ---

def get_line_chart(states):
    """
    Callback for the urban & rural trends line chart.
    Always shows both urban and rural lines regardless of urban/rural widget state.
    :param states: list of selected states
    :return: Plotly figure
    """
    # filter data by state only -- urban_rural is always None so both lines are always visible
    df = housing.filter_data(
        state=states if states else None,
        urban_rural=None
    )
    return plot_line_chart(df)


def get_scatter(states, urban_rural, year, scatter_metric):
    """
    Callback for the scatter plot.
    :param states: list of selected states
    :param urban_rural: selected urban/rural classification or 'All'
    :param year: tuple of (min_year, max_year)
    :param scatter_metric: selected inventory metric
    :return: Plotly figure
    """
    # filter data based on user selections and render scatter plot
    df = housing.filter_data(
        state=states if states else None,
        urban_rural=None if urban_rural == 'All' else urban_rural.lower(),
        year=year,
        scatter_metric=scatter_metric
    )
    return plot_scatter(df, scatter_metric)


def get_bar(states, urban_rural, year):
    """
    Callback for the top/bottom counties bar chart.
    :param states: list of selected states
    :param urban_rural: selected urban/rural classification or 'All'
    :param year: tuple of (min_year, max_year)
    :return: Plotly figure
    """
    # filter data based on user selections and render bar chart
    df = housing.filter_data(
        state=states if states else None,
        urban_rural=None if urban_rural == 'All' else urban_rural.lower(),
        year=year
    )
    return plot_top_counties_bar(df)


def get_state_lines(states, urban_rural):
    """
    Callback for the overview state line chart.
    :param states: list of selected states
    :param urban_rural: selected urban/rural classification or 'All'
    :return: Plotly figure
    """
    # filter data based on user selections and render state line chart
    df = housing.filter_data(
        state=states if states else None,
        urban_rural=None if urban_rural == 'All' else urban_rural.lower()
    )
    return plot_gap_over_time_by_state(df)


def get_metrics(states, urban_rural, year):
    """
    Callback for the numeric metrics row at the top of the dashboard.
    :param states: list of selected states
    :param urban_rural: selected urban/rural classification or 'All'
    :param year: tuple of (min_year, max_year)
    :return: Panel Row of numeric metric indicators
    """
    # filter data based on user selections
    df = housing.filter_data(
        state=states if states else None,
        urban_rural=None if urban_rural == 'All' else urban_rural.lower(),
        year=year
    )

    # compute average metrics across filtered data
    avg_gap = round(df['affordability_gap'].mean(), 2)
    avg_hpi = round(df['HPI_growth_rate'].mean(), 2)
    avg_income = round(df['income_growth_rate'].mean(), 2)

    # return a row of numeric indicators
    return pn.Row(
        pn.indicators.Number(name='Avg Affordability Gap (%)', value=avg_gap,
                             format='{value:.2f}', colors=[(0, 'green'), (1, 'red')]),
        pn.indicators.Number(name='Avg HPI Growth (%)', value=avg_hpi,
                             format='{value:.2f}'),
        pn.indicators.Number(name='Avg Income Growth (%)', value=avg_income,
                             format='{value:.2f}'),
    )


def get_sidebar(active_tab, overview_card, drilldown_card,
                scatter_card, bar_card, animation_card):
    """
    Callback to dynamically update sidebar based on active tab.
    :param active_tab: integer index of active tab
    :param overview_card: sidebar card for overview tab
    :param drilldown_card: sidebar card for urban & rural trends tab
    :param scatter_card: sidebar card for scatter tab
    :param bar_card: sidebar card for bar chart tab
    :param animation_card: sidebar card for animation tab
    :return: the sidebar card for the active tab
    """
    # return the sidebar card corresponding to the active tab
    cards = [overview_card, drilldown_card, scatter_card, bar_card, animation_card]
    return cards[active_tab]


def main():
    """
    Main function to build and launch the Northeast Housing Affordability dashboard,
    including all widgets, plots, layout configuration, and dynamic sidebar.
    """

    # initialize panel with plotly extension
    pn.extension("plotly")

    # --- WIDGETS ---

    # state checkbox select -- allows filtering by one or more states
    state_options = housing.get_state_dropdown_options()
    state_select = pn.widgets.CheckBoxGroup(
        name='State',
        options=state_options,
        value=state_options
    )

    # urban/rural selector -- allows filtering by urban, rural, or all
    urban_rural_select = pn.widgets.Select(
        name='Urban/Rural',
        options=['All', 'Urban', 'Rural'],
        value='All'
    )

    # year range slider -- allows filtering by year range
    min_year, max_year = housing.get_year_range_slider()
    year_slider = pn.widgets.RangeSlider(
        name='Year Range',
        start=min_year,
        end=max_year,
        step=1,
        value=(min_year, max_year)
    )

    # scatter metric selector -- allows selecting the x-axis metric for scatter plot
    scatter_metric_select = pn.widgets.Select(
        name='Scatter Metric',
        options=housing.get_metric_options(),
        value='Active Listing Count'
    )

    # --- BIND PLOTS ---

    # bind each plot to its callback function and relevant widgets
    # Tab 2 only binds to state_select -- urban_rural is hardcoded to None so both lines always show
    state_lines_plot = pn.bind(get_state_lines, state_select, urban_rural_select)
    line_plot = pn.bind(get_line_chart, state_select)
    scatter_plot = pn.bind(get_scatter, state_select, urban_rural_select,
                           year_slider, scatter_metric_select)
    bar_plot = pn.bind(get_bar, state_select, urban_rural_select, year_slider)
    metrics_row = pn.bind(get_metrics, state_select, urban_rural_select, year_slider)

    # --- SIDEBAR CARDS ---

    # overview tab card -- state and urban/rural filters
    overview_card = pn.Card(
        pn.Column(
            state_select,
            urban_rural_select
        ),
        title='Overview Filters', width=CARD_WIDTH, collapsed=False
    )

    # urban & rural trends tab card -- state filter only, no urban/rural toggle
    # since this tab always displays both lines for direct comparison
    drilldown_card = pn.Card(
        pn.Column(
            state_select,
        ),
        title='Urban & Rural Filters', width=CARD_WIDTH, collapsed=False
    )

    # scatter tab card -- all filters
    scatter_card = pn.Card(
        pn.Column(
            state_select,
            urban_rural_select,
            year_slider,
            scatter_metric_select
        ),
        title='Inventory Analysis Filters', width=CARD_WIDTH, collapsed=False
    )

    # bar chart tab card -- state, urban/rural, and year filters
    bar_card = pn.Card(
        pn.Column(
            state_select,
            urban_rural_select,
            year_slider
        ),
        title='County Rankings Filters', width=CARD_WIDTH, collapsed=False
    )

    # animation tab card -- description only, no filters needed
    animation_card = pn.Card(
        pn.Column(
            pn.pane.Markdown(
                "This animation shows the affordability gap across Northeast "
                "counties from 2017 to 2023. Red counties have home prices "
                "outpacing income growth. Blue counties have income keeping pace."
            )
        ),
        title='Animation Info', width=CARD_WIDTH, collapsed=False
    )

    # --- TABS ---

    # create tabs with each visualization, metrics row at top of each tab
    tabs = pn.Tabs(
        ("Overview", pn.Column(metrics_row, state_lines_plot)),
        ("Urban & Rural Trends", pn.Column(metrics_row, line_plot)),
        ("Inventory Analysis", pn.Column(metrics_row, scatter_plot)),
        ("County Rankings", pn.Column(metrics_row, bar_plot)),
        ("Animation", pn.pane.Video("affordability_gap.mp4", width=900, loop=False)),
        active=0
    )

    # --- DYNAMIC SIDEBAR ---

    # sidebar updates dynamically based on the active tab
    sidebar_dynamic = pn.bind(get_sidebar,
                              active_tab=tabs.param.active,
                              overview_card=overview_card,
                              drilldown_card=drilldown_card,
                              scatter_card=scatter_card,
                              bar_card=bar_card,
                              animation_card=animation_card)

    # --- LAYOUT ---

    # assemble the full dashboard layout using FastListTemplate
    layout = pn.template.FastListTemplate(
        title="Housing Affordability: Rural vs Urban in the Northeast US",
        sidebar=[sidebar_dynamic],
        main=[tabs],
        header_background="#1E3A5F",
        theme_toggle=False
    ).servable()

    layout.show()


if __name__ == '__main__':
    main()