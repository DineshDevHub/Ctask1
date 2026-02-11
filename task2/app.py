import dash
from dash import dcc, html
from dash.dependencies import Input, Output
import pandas as pd
import plotly.express as px

# Load data
data = pd.read_csv('https://cf-courses-data.s3.us.cloud-object-storage.appdomain.cloud/d51iMGfp_t0QpO30Lym-dw/automobile-sales.csv')

# Initialize app
app = dash.Dash(__name__)

# List of years
year_list = [i for i in range(1980, 2024)]

# Layout
app.layout = html.Div([
    # Dashboard title
    html.H1(
        "Automobile Sales Statistics Dashboard",
        style={'textAlign': 'center', 'color': '#503D36', 'font-size': '24px'}
    ),
    
    # Dropdowns
    html.Div([
        html.Label("Select Report Type:"),
        dcc.Dropdown(
            id='dropdown-statistics',
            options=[
                {'label': 'Yearly Statistics', 'value': 'Yearly Statistics'},
                {'label': 'Recession Period Statistics', 'value': 'Recession Period Statistics'}
            ],
            placeholder='Select a report type',
            value='Select Statistics',
            style={'width':'80%', 'padding':'3px', 'font-size':'20px', 'text-align-last':'center'}
        )
    ], style={'padding':'10px'}),
    
    html.Div([
        html.Label("Select Year:"),
        dcc.Dropdown(
            id='select-year',
            options=[{'label': i, 'value': i} for i in year_list],
            placeholder='Select Year',
            value='Select-year',
            style={'width':'50%', 'padding':'3px', 'font-size':'18px'}
        )
    ], style={'padding':'10px'}),
    
    # Output container for graphs
    html.Div([
        html.Div(id='output-container', className='chart-grid', style={'display':'flex', 'flex-wrap':'wrap'})
    ])
])

# Enable/disable year dropdown based on report type
@app.callback(
    Output('select-year', 'disabled'),
    Input('dropdown-statistics', 'value')
)
def toggle_year_dropdown(selected_statistics):
    if selected_statistics == 'Yearly Statistics':
        return False
    else:
        return True

# Callback to update dashboard graphs
@app.callback(
    Output('output-container', 'children'),
    [Input('dropdown-statistics', 'value'), Input('select-year', 'value')]
)
def update_output_container(selected_statistics, input_year):
    
    # ---------------- Recession Period Statistics ----------------
    if selected_statistics == 'Recession Period Statistics':
        recession_data = data[data['Recession'] == 1]
        
        # Plot 1: Average Automobile Sales over Recession
        yearly_rec = recession_data.groupby('Year')['Automobile_Sales'].mean().reset_index()
        R_chart1 = dcc.Graph(
            figure=px.line(yearly_rec, x='Year', y='Automobile_Sales',
                           title="Average Automobile Sales Fluctuation Over Recession Period", markers=True)
        )
        
        # Plot 2: Average vehicles sold by vehicle type
        average_sales = recession_data.groupby('Vehicle_Type')['Automobile_Sales'].mean().reset_index()
        R_chart2 = dcc.Graph(
            figure=px.bar(average_sales, x='Vehicle_Type', y='Automobile_Sales',
                          title="Average Number of Vehicles Sold by Vehicle Type During Recession")
        )
        
        # Plot 3: Pie chart for total advertisement expenditure share
        exp_rec = recession_data.groupby('Vehicle_Type')['Advertising_Expenditure'].sum().reset_index()
        R_chart3 = dcc.Graph(
            figure=px.pie(exp_rec, names='Vehicle_Type', values='Advertising_Expenditure',
                          title="Share of Total Advertisement Expenditure by Vehicle Type During Recession")
        )
        
        # Plot 4: Effect of unemployment rate on vehicle type and sales
        unemp_data = recession_data.groupby(['Vehicle_Type', 'unemployment_rate'])['Automobile_Sales'].mean().reset_index()
        R_chart4 = dcc.Graph(
            figure=px.bar(unemp_data, x='Vehicle_Type', y='Automobile_Sales', color='unemployment_rate',
                          labels={'unemployment_rate': 'Unemployment Rate', 'Automobile_Sales': 'Average Automobile Sales'},
                          title='Effect of Unemployment Rate on Vehicle Type and Sales')
        )
        
        return [
            html.Div([html.Div(R_chart1, style={'width':'50%','display':'inline-block'}),
                      html.Div(R_chart2, style={'width':'50%','display':'inline-block'})]),
            html.Div([html.Div(R_chart3, style={'width':'50%','display':'inline-block'}),
                      html.Div(R_chart4, style={'width':'50%','display':'inline-block'})])
        ]
    
    # ---------------- Yearly Statistics ----------------
    elif selected_statistics == 'Yearly Statistics' and input_year is not None:
        yearly_data = data[data['Year'] == input_year]
        
        # Plot 1: Yearly Average Automobile Sales
        yas = data.groupby('Year')['Automobile_Sales'].mean().reset_index()
        Y_chart1 = dcc.Graph(
            figure=px.line(yas, x='Year', y='Automobile_Sales', markers=True,
                           title='Yearly Average Automobile Sales (1980-2023)')
        )
        
        # Plot 2: Total Monthly Automobile Sales
        mas = yearly_data.groupby('Month')['Automobile_Sales'].sum().reset_index()
        Y_chart2 = dcc.Graph(
            figure=px.line(mas, x='Month', y='Automobile_Sales', markers=True,
                           title=f'Total Monthly Automobile Sales in {input_year}')
        )
        
        # Plot 3: Average Vehicles Sold by Vehicle Type
        avr_vdata = yearly_data.groupby('Vehicle_Type')['Automobile_Sales'].mean().reset_index()
        Y_chart3 = dcc.Graph(
            figure=px.bar(avr_vdata, x='Vehicle_Type', y='Automobile_Sales',
                          title=f'Average Vehicles Sold by Vehicle Type in {input_year}')
        )
        
        # Plot 4: Total Advertisement Expenditure by Vehicle Type
        exp_data = yearly_data.groupby('Vehicle_Type')['Advertising_Expenditure'].sum().reset_index()
        Y_chart4 = dcc.Graph(
            figure=px.pie(exp_data, names='Vehicle_Type', values='Advertising_Expenditure',
                          title=f'Total Advertisement Expenditure by Vehicle Type in {input_year}')
        )
        
        return [
            html.Div([html.Div(Y_chart1, style={'width':'50%','display':'inline-block'}),
                      html.Div(Y_chart2, style={'width':'50%','display':'inline-block'})]),
            html.Div([html.Div(Y_chart3, style={'width':'50%','display':'inline-block'}),
                      html.Div(Y_chart4, style={'width':'50%','display':'inline-block'})])
        ]
    
    else:
        return None

# Run the app
if __name__ == '__main__':
    app.run(debug=True)
