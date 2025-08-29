# Import required libraries
import pandas as pd
import dash
from dash import html, dcc
from dash.dependencies import Input, Output
import plotly.express as px

# Read the airline data into pandas dataframe
spacex_df = pd.read_csv("spacex_launch_dash.csv")
max_payload = spacex_df['Payload Mass (kg)'].max()
min_payload = spacex_df['Payload Mass (kg)'].min()

# Create a dash application
app = dash.Dash(__name__)

# Create an app layout
app.layout = html.Div(children=[
    html.H1('SpaceX Launch Records Dashboard',
            style={'textAlign': 'center', 'color': '#503D36', 'font-size': 40}),

    # Dropdown (TASK 1)
    dcc.Dropdown(
        id='site-dropdown',
        options=[
            {'label': 'All Sites', 'value': 'ALL'},
            {'label': 'CCAFS LC-40', 'value': 'CCAFS LC-40'},
            {'label': 'VAFB SLC-4E', 'value': 'VAFB SLC-4E'},
            {'label': 'KSC LC-39A', 'value': 'KSC LC-39A'},
            {'label': 'CCAFS SLC-40', 'value': 'CCAFS SLC-40'}
        ],
        value='ALL',
        placeholder='Select a Launch Site here',
        searchable=True
    ),
    html.Br(),

    # Pie chart (TASK 2)
    html.Div(dcc.Graph(id='success-pie-chart')),
    html.Br(),

    html.P("Payload range (Kg):"),

    # Range slider (TASK 3)
    dcc.RangeSlider(
        id='payload-slider',
        min=0, max=10000, step=1000,
        marks={0: '0', 2500: '2.5k', 5000: '5k', 7500: '7.5k', 10000: '10k'},
        value=[min_payload, max_payload]
    ),

    # Scatter (TASK 4)
    html.Div(dcc.Graph(id='success-payload-scatter-chart')),
])

# TASK 2: pie callback
@app.callback(
    Output('success-pie-chart', 'figure'),
    Input('site-dropdown', 'value')
)
def get_pie_chart(entered_site):
    if entered_site == 'ALL':
        # συνολικά επιτυχημένες εκτοξεύσεις ανά site (άθροισμα της class 0/1)
        fig = px.pie(
            spacex_df,
            names='Launch Site',
            values='class',
            title='Total Successful Launches by Site'
        )
        return fig
    else:
        site_df = spacex_df[spacex_df['Launch Site'] == entered_site]
        counts = (site_df['class']
                  .value_counts()
                  .rename(index={1: 'Success', 0: 'Failure'})
                  .reset_index())
        counts.columns = ['Outcome', 'Count']
        fig = px.pie(
            counts, names='Outcome', values='Count',
            title=f'Success vs Failure for {entered_site}'
        )
        return fig

# TASK 4: scatter callback
@app.callback(
    Output('success-payload-scatter-chart', 'figure'),
    [Input('site-dropdown', 'value'),
     Input('payload-slider', 'value')]
)
def get_scatter_chart(entered_site, payload_range):
    low, high = payload_range
    mask = (spacex_df['Payload Mass (kg)'] >= low) & (spacex_df['Payload Mass (kg)'] <= high)
    if entered_site != 'ALL':
        mask &= (spacex_df['Launch Site'] == entered_site)
    df = spacex_df[mask]
    fig = px.scatter(
        df,
        x='Payload Mass (kg)', y='class',
        color='Booster Version Category',
        title=('Payload vs Success (ALL Sites)'
               if entered_site == 'ALL'
               else f'Payload vs Success ({entered_site})')
    )
    return fig

# Run the app
if __name__ == '__main__':
    app.run()
