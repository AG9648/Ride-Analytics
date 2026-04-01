from flask import Flask, render_template, request
import pandas as pd
import json
import plotly
import plotly.express as px
import plotly.graph_objects as go

#OLA dataset-------------
df_Ola = pd.read_csv("Ola_dataset.csv")
# total_values = df_Ola.size   # total number of cells in the DataFrame
# print("Total values:", total_values)

# missing_values = df_Ola.isnull().sum().sum()
# print("Missing values:", missing_values)

# missing_percentage = (missing_values / total_values) * 100
# print("Missing %:", missing_percentage)

# missing_percentages = (df_Ola.isnull().sum() / len(df_Ola)) * 100
# print(missing_percentages)

# df_Ola.drop([
#     'Reason for Cancelling by Customer',
#     'Reason for Cancelling by Driver',
#     'Incomplete Rides Reason'
# ], axis=1, inplace=True)

# # remaining columns
# print("Remaining columns:", df_Ola.columns)
# print("Shape after dropping:", df_Ola.shape)

# # numerical columns with ~33% missing
# numerical_cols = ['Avg VTAT', 'Avg CTAT', 'Booking Value', 
#                   'Ride Distance', 'Driver Ratings', 'Customer Rating']

# # Fill numerical columns 
# for col in numerical_cols:
#     df_Ola[col].fillna(df_Ola[col].median(), inplace=True)

# # List of categorical columns with ~33% missing
# categorical_cols = ['Payment Method']

# # Fill categorical columns 
# for col in categorical_cols:
#     df_Ola[col].fillna(df_Ola[col].mode()[0], inplace=True)

# #  if nulls are handled
# print("Remaining missing values:", df_Ola.isnull().sum().sum())

# missing_values = df_Ola.isnull().sum().sum()
# print("Missing values:", missing_values)


#Uber_datset-----------------
df_Uber = pd.read_csv("Uber_dataset.csv")
# total_values = df_Uber.size   # total number of cells in the DataFrame
# print("Total values:", total_values)

# missing_values = df_Uber.isnull().sum().sum()
# print("Missing values:", missing_values)

# missing_percentage = (missing_values / total_values) * 100
# print("Missing %:", missing_percentage)

# missing_percentages = (df_Uber.isnull().sum() / len(df_Uber)) * 100
# print(missing_percentages)

# df_Uber.drop([
#     'Cancelled Rides by Customer',
#     'Reason for cancelling by Customer',   # exact match
#     'Cancelled Rides by Driver',
#     'Driver Cancellation Reason',
#     'Incomplete Rides',
#     'Incomplete Rides Reason'
# ], axis=1, inplace=True)


# # Numerical columns with moderate missing
# numerical_cols = ['Avg VTAT', 'Avg CTAT', 'Booking Value',
#                   'Ride Distance', 'Driver Ratings', 'Customer Rating']

# for col in numerical_cols:
#     if col in df_Uber.columns:
#         df_Uber[col].fillna(df_Uber[col].median(), inplace=True)

# # Categorical columns with moderate missing
# categorical_cols = ['Payment Method']

# for col in categorical_cols:
#     if col in df_Uber.columns:
#         df_Uber[col].fillna(df_Uber[col].mode()[0], inplace=True)

# # Final check
# print("Remaining missing values:", df_Uber.isnull().sum().sum())
# print("Shape after preprocessing:", df_Uber.shape)

# print("Ola Dataset Columns:")
# print(df_Ola.columns.tolist())

# # Uber dataset
# print("Uber Dataset Columns:")
# print(df_Uber.columns.tolist())


app = Flask(__name__)

@app.route('/')
@app.route('/home')  
def home():
    print("This is home page")
    return render_template('home.html')




@app.route('/about')
def about():
    return render_template('about.html')





@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')





#UBER
# Convert Time column to datetime
df_Ola['Time'] = pd.to_datetime(df_Ola['Time'], errors='coerce')
df_Ola['Hour'] = df_Ola['Time'].dt.hour

# Convert Date column to datetime and create DayType (Weekday/Weekend)
df_Ola['Date'] = pd.to_datetime(df_Ola['Date'], errors='coerce')
df_Ola['DayType'] = df_Ola['Date'].dt.day_name().apply(lambda x: 'Weekend' if x in ['Saturday', 'Sunday'] else 'Weekday')

# Create HourType (Peak/Off-Peak) for Ola
df_Ola['HourType'] = df_Ola['Hour'].apply(
    lambda h: 'Peak' if (7 <= h <= 10 or 17 <= h <= 21) else 'Off-Peak'
)

# Convert Time column to datetime for Uber
df_Uber['Time'] = pd.to_datetime(df_Uber['Time'], errors='coerce')
df_Uber['Hour'] = df_Uber['Time'].dt.hour

# Convert Date column to datetime and create DayType (Weekday/Weekend) for Uber
df_Uber['Date'] = pd.to_datetime(df_Uber['Date'], errors='coerce')
df_Uber['DayType'] = df_Uber['Date'].dt.day_name().apply(lambda x: 'Weekend' if x in ['Saturday', 'Sunday'] else 'Weekday')

# Create HourType (Peak/Off-Peak) for Uber
df_Uber['HourType'] = df_Uber['Hour'].apply(
    lambda h: 'Peak' if (7 <= h <= 10 or 17 <= h <= 21) else 'Off-Peak'
)

@app.route('/uber')
def uber():
# 1.Hourly Demand Trend (Bookings per hour)
    fig1 = go.Figure()

# 1. All Dates (overall trend)
    fig1.add_trace(go.Scatter(
        x=df_Uber.groupby('Hour').size().index,
        y=df_Uber.groupby('Hour').size().values,
        name="All Dates"
    ))

#  Weekday vs Weekend Filter
    for day_type in ['Weekday', 'Weekend']:
        subset = df_Uber[df_Uber['DayType'] == day_type]
        fig1.add_trace(go.Scatter(
            x=subset.groupby('Hour').size().index,
            y=subset.groupby('Hour').size().values,
            name=f"{day_type} Demand"
        ))

#  Pickup Location Filter (example: one location)
    for zone in df_Uber['Pickup Location'].unique()[:1]:
        subset = df_Uber[df_Uber['Pickup Location'] == zone]
        fig1.add_trace(go.Scatter(
            x=subset.groupby('Hour').size().index,
            y=subset.groupby('Hour').size().values,
            name=f"Zone: {zone}"
        ))

#  Peak vs Off-Peak Filter
    for ht in ['Peak', 'Off-Peak']:
        subset = df_Uber[df_Uber['HourType'] == ht]
        fig1.add_trace(go.Scatter(
            x=subset.groupby('Hour').size().index,
            y=subset.groupby('Hour').size().values,
            name=f"{ht} Hours"
        ))

# Dropdown Menu for Filters
    fig1.update_layout(
        title="Uber Hourly Demand Trend",
        updatemenus=[{
            "buttons": [
                {"label": "All Dates", "method": "update", "args": [{"visible": [True, False, False, False, False, False]}]},
                {"label": "Weekday Demand", "method": "update", "args": [{"visible": [False, True, False, False, False, False]}]},
                {"label": "Weekend Demand", "method": "update", "args": [{"visible": [False, False, True, False, False, False]}]},
                {"label": "Pickup Zone", "method": "update", "args": [{"visible": [False, False, False, True, False, False]}]},
                {"label": "Peak Hours", "method": "update", "args": [{"visible": [False, False, False, False, True, False]}]},
                {"label": "Off-Peak Hours", "method": "update", "args": [{"visible": [False, False, False, False, False, True]}]}
            ],
            "direction": "down"
        }]
    )

# 2. Pickup vs Drop (Bar Chart)
    
    fig2 = go.Figure()

# All Vehicle Types (aggregate)
    fig2.add_trace(go.Bar(
    x=df_Uber['Pickup Location'],
    y=df_Uber.groupby('Pickup Location').size(),
    name="All Vehicle Types"
))

# Get unique vehicle types from actual data
    vehicle_types = sorted(df_Uber['Vehicle Type'].dropna().unique().tolist())

# Add traces for each category
    for v in vehicle_types:
        fig2.add_trace(go.Bar(
        x=df_Uber[df_Uber['Vehicle Type'] == v]['Pickup Location'],
        y=df_Uber[df_Uber['Vehicle Type'] == v].groupby('Pickup Location').size(),
        name=v
    ))

# Counts for totals
    total_all = len(df_Uber)
    vehicle_counts = df_Uber['Vehicle Type'].value_counts().fillna(0)

# Dropdown buttons
    fig2.update_layout(
    title="Uber Pickup vs Drop (Bar Chart",
    updatemenus=[{
        "buttons": [
            {"label": "All Vehicle Types", "method": "update",
             "args": [{"visible": [True] + [False]*len(vehicle_types)},
                      {"annotations": [{"text": f"Total: {total_all}", "x":0.5, "y":1.1,
                                        "xref":"paper", "yref":"paper", "showarrow":False}]}]}
        ] + [
            {"label": v, "method": "update",
             "args": [{"visible": [False]*(len(vehicle_types)+1)},
                      {"annotations": [{"text": f"Total {v}: {vehicle_counts[v]}", "x":0.5, "y":1.1,
                                        "xref":"paper", "yref":"paper", "showarrow":False}]}]}
            for v in vehicle_types
        ],
        "direction": "down"
    }]
)

# Fix visibility for each button (same as your original logic)
    for i, v in enumerate(vehicle_types):
        fig2.layout.updatemenus[0].buttons[i+1].args[0]["visible"][i+1] = True

# 3. Cancellation Analysis (With Dropdown Filters)
    fig3 = go.Figure()

    # TRACE 0-4: Overview (Original Histograms)
    fig3.add_trace(go.Histogram(
        x=df_Uber[df_Uber["Booking Status"] == "Completed"]["Booking Status"],
        name="Completed Rides", marker_color="blue"
    ))
    fig3.add_trace(go.Histogram(
        x=df_Uber[df_Uber["Booking Status"] == "Cancelled by Customer"]["Booking Status"],
        name="Cancelled by Customer", marker_color="red"
    ))
    fig3.add_trace(go.Histogram(
        x=df_Uber[df_Uber["Booking Status"] == "Cancelled by Driver"]["Booking Status"],
        name="Cancelled by Driver", marker_color="green"
    ))
    fig3.add_trace(go.Histogram(
        x=df_Uber[df_Uber["Booking Status"] == "Incomplete"]["Booking Status"],
        name="Incomplete Rides", marker_color="purple"
    ))
    fig3.add_trace(go.Histogram(
        x=df_Uber[df_Uber["Booking Status"] == "No Driver Found"]["Booking Status"],
        name="No Driver Found", marker_color="orange"
    ))

    # TRACE 5: Top Areas for Cancellations
    cancelled_df = df_Uber[df_Uber['Booking Status'].isin(['Cancelled by Customer', 'Cancelled by Driver'])]
    top_cancel_areas = cancelled_df['Pickup Location'].value_counts().head(10).reset_index()
    top_cancel_areas.columns = ['Pickup Location', 'Count']
    fig3.add_trace(go.Bar(
        x=top_cancel_areas['Pickup Location'], y=top_cancel_areas['Count'],
        name="Max Cancellations Area", marker_color="#E40000",
        text=top_cancel_areas['Count'], textposition='auto', visible=False
    ))

    # TRACE 6: Top Areas for Success
    success_df = df_Uber[df_Uber['Booking Status'] == 'Completed']
    top_success_areas = success_df['Pickup Location'].value_counts().head(10).reset_index()
    top_success_areas.columns = ['Pickup Location', 'Count']
    fig3.add_trace(go.Bar(
        x=top_success_areas['Pickup Location'], y=top_success_areas['Count'],
        name="Max Success Area", marker_color="#00A859",
        text=top_success_areas['Count'], textposition='auto', visible=False
    ))

    # TRACE 7: Top Cancellation Reasons
    dr_reasons = df_Uber['Driver Cancellation Reason'].dropna().value_counts()
    cr_reasons = df_Uber['Reason for cancelling by Customer'].dropna().value_counts()
    combined_reasons = dr_reasons.add(cr_reasons, fill_value=0).sort_values(ascending=False).head(10).reset_index()
    combined_reasons.columns = ['Reason', 'Count']
    fig3.add_trace(go.Bar(
        x=combined_reasons['Reason'], y=combined_reasons['Count'],
        name="Cancellation Reasons", marker_color="#FFD600",
        text=combined_reasons['Count'], textposition='auto', visible=False
    ))

    fig3.update_layout(
        title="Uber Cancellation Analysis",
        updatemenus=[{
            "buttons": [
                {"label": "Detailed Overview", "method": "update",
                 "args": [{"visible": [True, True, True, True, True, False, False, False]},
                          {"title": "Overall Cancellation & Success Overview"}]},
                
                {"label": "Regions with Max Cancellations", "method": "update",
                 "args": [{"visible": [False, False, False, False, False, True, False, False]},
                          {"title": "Top Areas with Max Cancellations"}]},
                
                {"label": "Regions with Max Success", "method": "update",
                 "args": [{"visible": [False, False, False, False, False, False, True, False]},
                          {"title": "Top Areas with Max Success"}]},
                
                {"label": "Top Cancellation Reasons", "method": "update",
                 "args": [{"visible": [False, False, False, False, False, False, False, True]},
                          {"title": "Main Reasons for Ride Cancellations"}]}
            ],
            "direction": "down",
            "showactive": True,
            "x": 1.0, "xanchor": "right", "y": 1.15, "yanchor": "top"
        }]
    )
# 4. Ride Distance Distribution
    fig4 = go.Figure()

# All Distances
    fig4.add_trace(go.Histogram(x=df_Uber["Ride Distance"], name="All Distances"))

# Short Rides (<5 km)
    fig4.add_trace(go.Histogram(
    x=df_Uber[df_Uber["Ride Distance"] < 5]["Ride Distance"],
    name="Short Rides (<5 km)"
))

# Medium Rides (5-10 km)
    fig4.add_trace(go.Histogram(
    x=df_Uber[(df_Uber["Ride Distance"] >= 5) & (df_Uber["Ride Distance"] <= 10)]["Ride Distance"],
    name="Medium Rides (5-10 km)"
))

# Long Rides (>10 km)
    fig4.add_trace(go.Histogram(
    x=df_Uber[df_Uber["Ride Distance"] > 10]["Ride Distance"],
    name="Long Rides (>10 km)"
))

# Counts for each category
    total_all = len(df_Uber)
    total_short = (df_Uber["Ride Distance"] < 5).sum()
    total_medium = ((df_Uber["Ride Distance"] >= 5) & (df_Uber["Ride Distance"] <= 10)).sum()
    total_long = (df_Uber["Ride Distance"] > 10).sum()

# Dropdown buttons with totals
    fig4.update_layout(
    title="Uber Ride Distance Distribution",
    updatemenus=[{
        "buttons": [
            {"label": "All Distances", "method": "update",
             "args": [{"visible": [True, False, False, False]},
                      {"annotations": [{"text": f"Total: {total_all}", "x":0.5, "y":1.1,
                                        "xref":"paper", "yref":"paper", "showarrow":False}]}]},
            {"label": "Short Rides (<5 km)", "method": "update",
             "args": [{"visible": [False, True, False, False]},
                      {"annotations": [{"text": f"Total Short: {total_short}", "x":0.5, "y":1.1,
                                        "xref":"paper", "yref":"paper", "showarrow":False}]}]},
            {"label": "Medium Rides (5-10 km)", "method": "update",
             "args": [{"visible": [False, False, True, False]},
                      {"annotations": [{"text": f"Total Medium: {total_medium}", "x":0.5, "y":1.1,
                                        "xref":"paper", "yref":"paper", "showarrow":False}]}]},
            {"label": "Long Rides (>10 km)", "method": "update",
             "args": [{"visible": [False, False, False, True]},
                      {"annotations": [{"text": f"Total Long: {total_long}", "x":0.5, "y":1.1,
                                        "xref":"paper", "yref":"paper", "showarrow":False}]}]}
        ],
        "direction": "down"
    }]
)
    
# 5. Booking Value vs Time
    fig5 = go.Figure()

# All Payment Methods
    fig5.add_trace(go.Box(x=df_Ola["Hour"], y=df_Ola["Booking Value"], name="All Payment Methods"))

# Individual Payment Methods
    for pm in ["Cash","UPI","Wallet","Card"]:
        fig5.add_trace(go.Box(
        x=df_Ola[df_Ola["Payment Method"]==pm]["Hour"],
        y=df_Ola[df_Ola["Payment Method"]==pm]["Booking Value"],
        name=pm
    ))

# Counts for each payment method
    counts = df_Ola['Payment Method'].value_counts()

# Dropdown buttons
    fig5.update_layout(
    title="Ola Booking Value Distribution by Hour",
    updatemenus=[{
        "buttons": [
            {"label": "All Payment Methods", "method": "update",
             "args": [{"visible": [True, False, False, False, False]},
                      {"annotations": [{"text": f"Total: {len(df_Ola)}", "x":0.5, "y":1.1, "xref":"paper", "yref":"paper", "showarrow":False}]}]},
            {"label": "Cash", "method": "update",
             "args": [{"visible": [False, True, False, False, False]},
                      {"annotations": [{"text": f"Total Cash: {counts['Cash']}", "x":0.5, "y":1.1, "xref":"paper", "yref":"paper", "showarrow":False}]}]},
            {"label": "UPI", "method": "update",
             "args": [{"visible": [False, False, True, False, False]},
                      {"annotations": [{"text": f"Total UPI: {counts['UPI']}", "x":0.5, "y":1.1, "xref":"paper", "yref":"paper", "showarrow":False}]}]},
            {"label": "Wallet", "method": "update",
             "args": [{"visible": [False, False, False, True, False]},
                      {"annotations": [{"text": f"Total Wallet: {counts['Wallet']}", "x":0.5, "y":1.1, "xref":"paper", "yref":"paper", "showarrow":False}]}]},
            {"label": "Card", "method": "update",
             "args": [{"visible": [False, False, False, False, True]},
                      {"annotations": [{"text": f"Total Card: {counts['Card']}", "x":0.5, "y":1.1, "xref":"paper", "yref":"paper", "showarrow":False}]}]}
        ],
        "direction": "down"
    }]
)

# Convert graphs to HTML
    graph1 = fig1.to_html(full_html=False)
    graph2 = fig2.to_html(full_html=False)
    graph3 = fig3.to_html(full_html=False)
    graph4 = fig4.to_html(full_html=False)
    graph5 = fig5.to_html(full_html=False)

    return render_template("uber.html",
                           graph1=graph1,
                           graph2=graph2,
                           graph3=graph3,
                           graph4=graph4,
                           graph5=graph5)


    

#OLA
# Convert Time column to datetime
df_Ola['Time'] = pd.to_datetime(df_Ola['Time'], errors='coerce')
df_Ola['Hour'] = df_Ola['Time'].dt.hour

# Convert Date column to datetime and create DayType (Weekday/Weekend)
df_Ola['Date'] = pd.to_datetime(df_Ola['Date'], errors='coerce')
df_Ola['DayType'] = df_Ola['Date'].dt.day_name().apply(lambda x: 'Weekend' if x in ['Saturday', 'Sunday'] else 'Weekday')

@app.route('/ola')
def ola():
# Hourly Demand Trend (Bookings per hour)
    fig1 = go.Figure()

# All Dates (overall trend)
    fig1.add_trace(go.Scatter(
        x=df_Ola.groupby('Hour').size().index,
        y=df_Ola.groupby('Hour').size().values,
        name="All Dates"
    ))

#  Weekday vs Weekend Filter
    for day_type in ['Weekday', 'Weekend']:
        subset = df_Ola[df_Ola['DayType'] == day_type]
        fig1.add_trace(go.Scatter(
            x=subset.groupby('Hour').size().index,
            y=subset.groupby('Hour').size().values,
            name=f"{day_type} Demand"
        ))

#  Pickup Location Filter (example: one location)
    for zone in df_Ola['Pickup Location'].unique()[:1]:
        subset = df_Ola[df_Ola['Pickup Location'] == zone]
        fig1.add_trace(go.Scatter(
            x=subset.groupby('Hour').size().index,
            y=subset.groupby('Hour').size().values,
            name=f"Zone: {zone}"
        ))

#  Peak vs Off-Peak Filter
    for ht in ['Peak', 'Off-Peak']:
        subset = df_Ola[df_Ola['HourType'] == ht]
        fig1.add_trace(go.Scatter(
            x=subset.groupby('Hour').size().index,
            y=subset.groupby('Hour').size().values,
            name=f"{ht} Hours"
        ))

# Dropdown Menu for Filters
    fig1.update_layout(
        title="Ola Hourly Demand Trend",
        updatemenus=[{
            "buttons": [
                {"label": "All Dates", "method": "update", "args": [{"visible": [True, False, False, False, False, False]}]},
                {"label": "Weekday Demand", "method": "update", "args": [{"visible": [False, True, False, False, False, False]}]},
                {"label": "Weekend Demand", "method": "update", "args": [{"visible": [False, False, True, False, False, False]}]},
                {"label": "Pickup Zone", "method": "update", "args": [{"visible": [False, False, False, True, False, False]}]},
                {"label": "Peak Hours", "method": "update", "args": [{"visible": [False, False, False, False, True, False]}]},
                {"label": "Off-Peak Hours", "method": "update", "args": [{"visible": [False, False, False, False, False, True]}]}
            ],
            "direction": "down"
        }]
    )


# 2. Pickup vs Drop (Bar Chart)
    
    fig2 = go.Figure()

# All Vehicle Types (aggregate)
    fig2.add_trace(go.Bar(
    x=df_Ola['Pickup Location'],
    y=df_Ola.groupby('Pickup Location').size(),
    name="All Vehicle Types"
))

# Get unique vehicle types from actual data
    vehicle_types = sorted(df_Uber['Vehicle Type'].dropna().unique().tolist())

# Add traces for each category
    for v in vehicle_types:
        fig2.add_trace(go.Bar(
        x=df_Uber[df_Uber['Vehicle Type'] == v]['Pickup Location'],
        y=df_Uber[df_Uber['Vehicle Type'] == v].groupby('Pickup Location').size(),
        name=v
    ))

# Counts for totals
    total_all = len(df_Uber)
    vehicle_counts = df_Uber['Vehicle Type'].value_counts().fillna(0)

# Dropdown buttons
    fig2.update_layout(
    title="Uber Pickup vs Drop (Bar Chart)",
    updatemenus=[{
        "buttons": [
            {"label": "All Vehicle Types", "method": "update",
             "args": [{"visible": [True] + [False]*len(vehicle_types)},
                      {"annotations": [{"text": f"Total: {total_all}", "x":0.5, "y":1.1,
                                        "xref":"paper", "yref":"paper", "showarrow":False}]}]}
        ] + [
            {"label": v, "method": "update",
             "args": [{"visible": [False]*(len(vehicle_types)+1)},
                      {"annotations": [{"text": f"Total {v}: {vehicle_counts[v]}", "x":0.5, "y":1.1,
                                        "xref":"paper", "yref":"paper", "showarrow":False}]}]}
            for v in vehicle_types
        ],
        "direction": "down"
    }]
)

# Fix visibility for each button (same as your original logic)
    for i, v in enumerate(vehicle_types):
        fig2.layout.updatemenus[0].buttons[i+1].args[0]["visible"][i+1] = True    
    

# 3. Cancellation Analysis (With Dropdown Filters)
    fig3 = go.Figure()

    # TRACE 0-4: Overview (Original Histograms)
    fig3.add_trace(go.Histogram(
        x=df_Ola[df_Ola["Booking Status"] == "Success"]["Booking Status"],
        name="Completed Rides", marker_color="blue"
    ))
    fig3.add_trace(go.Histogram(
        x=df_Ola[df_Ola["Booking Status"] == "Cancelled by Customer"]["Booking Status"],
        name="Cancelled by Customer", marker_color="red"
    ))
    fig3.add_trace(go.Histogram(
        x=df_Ola[df_Ola["Booking Status"] == "Cancelled by Driver"]["Booking Status"],
        name="Cancelled by Driver", marker_color="green"
    ))
    fig3.add_trace(go.Histogram(
        x=df_Ola[df_Ola["Booking Status"] == "Incomplete"]["Booking Status"],
        name="Incomplete Rides", marker_color="purple"
    ))
    fig3.add_trace(go.Histogram(
        x=df_Ola[df_Ola["Booking Status"] == "No Driver Found"]["Booking Status"],
        name="No Driver Found", marker_color="orange"
    ))

    # TRACE 5: Top Areas for Cancellations
    cancelled_df_ola = df_Ola[df_Ola['Booking Status'].isin(['Cancelled by Customer', 'Cancelled by Driver'])]
    top_cancel_areas_ola = cancelled_df_ola['Pickup Location'].value_counts().head(10).reset_index()
    top_cancel_areas_ola.columns = ['Pickup Location', 'Count']
    fig3.add_trace(go.Bar(
        x=top_cancel_areas_ola['Pickup Location'], y=top_cancel_areas_ola['Count'],
        name="Max Cancellations Area", marker_color="#E40000",
        text=top_cancel_areas_ola['Count'], textposition='auto', visible=False
    ))

    # TRACE 6: Top Areas for Success
    success_df_ola = df_Ola[df_Ola['Booking Status'] == 'Success']
    top_success_areas_ola = success_df_ola['Pickup Location'].value_counts().head(10).reset_index()
    top_success_areas_ola.columns = ['Pickup Location', 'Count']
    fig3.add_trace(go.Bar(
        x=top_success_areas_ola['Pickup Location'], y=top_success_areas_ola['Count'],
        name="Max Success Area", marker_color="#00A859",
        text=top_success_areas_ola['Count'], textposition='auto', visible=False
    ))

    # TRACE 7: Top Cancellation Reasons
    dr_reasons_ola = df_Ola['Reason for Cancelling by Driver'].dropna().value_counts()
    cr_reasons_ola = df_Ola['Reason for Cancelling by Customer'].dropna().value_counts()
    combined_reasons_ola = dr_reasons_ola.add(cr_reasons_ola, fill_value=0).sort_values(ascending=False).head(10).reset_index()
    combined_reasons_ola.columns = ['Reason', 'Count']
    fig3.add_trace(go.Bar(
        x=combined_reasons_ola['Reason'], y=combined_reasons_ola['Count'],
        name="Cancellation Reasons", marker_color="#FFD600",
        text=combined_reasons_ola['Count'], textposition='auto', visible=False
    ))

    fig3.update_layout(
        title="Ola Cancellation Analysis",
        updatemenus=[{
            "buttons": [
                {"label": "Detailed Overview", "method": "update",
                 "args": [{"visible": [True, True, True, True, True, False, False, False]},
                          {"title": "Overall Cancellation & Success Overview"}]},
                
                {"label": "Regions with Max Cancellations", "method": "update",
                 "args": [{"visible": [False, False, False, False, False, True, False, False]},
                          {"title": "Top Areas with Max Cancellations"}]},
                
                {"label": "Regions with Max Success", "method": "update",
                 "args": [{"visible": [False, False, False, False, False, False, True, False]},
                          {"title": "Top Areas with Max Success"}]},
                
                {"label": "Top Cancellation Reasons", "method": "update",
                 "args": [{"visible": [False, False, False, False, False, False, False, True]},
                          {"title": "Main Reasons for Ride Cancellations"}]}
            ],
            "direction": "down",
            "showactive": True,
            "x": 1.0, "xanchor": "right", "y": 1.15, "yanchor": "top"
        }]
    )

    
# 4. Ride Distance Distribution
    fig4 = go.Figure()

# All Distances
    fig4.add_trace(go.Histogram(x=df_Uber["Ride Distance"], name="All Distances"))

# Short Rides (<5 km)
    fig4.add_trace(go.Histogram(
    x=df_Uber[df_Uber["Ride Distance"] < 5]["Ride Distance"],
    name="Short Rides (<5 km)"
))

# Medium Rides (5-10 km)
    fig4.add_trace(go.Histogram(
    x=df_Uber[(df_Uber["Ride Distance"] >= 5) & (df_Uber["Ride Distance"] <= 10)]["Ride Distance"],
    name="Medium Rides (5-10 km)"
))

# Long Rides (>10 km)
    fig4.add_trace(go.Histogram(
    x=df_Uber[df_Uber["Ride Distance"] > 10]["Ride Distance"],
    name="Long Rides (>10 km)"
))

# Counts for each category
    total_all = len(df_Uber)
    total_short = (df_Uber["Ride Distance"] < 5).sum()
    total_medium = ((df_Uber["Ride Distance"] >= 5) & (df_Uber["Ride Distance"] <= 10)).sum()
    total_long = (df_Uber["Ride Distance"] > 10).sum()

# Dropdown buttons with totals
    fig4.update_layout(
    title="Uber Ride Distance Distribution",
    updatemenus=[{
        "buttons": [
            {"label": "All Distances", "method": "update",
             "args": [{"visible": [True, False, False, False]},
                      {"annotations": [{"text": f"Total: {total_all}", "x":0.5, "y":1.1,
                                        "xref":"paper", "yref":"paper", "showarrow":False}]}]},
            {"label": "Short Rides (<5 km)", "method": "update",
             "args": [{"visible": [False, True, False, False]},
                      {"annotations": [{"text": f"Total Short: {total_short}", "x":0.5, "y":1.1,
                                        "xref":"paper", "yref":"paper", "showarrow":False}]}]},
            {"label": "Medium Rides (5-10 km)", "method": "update",
             "args": [{"visible": [False, False, True, False]},
                      {"annotations": [{"text": f"Total Medium: {total_medium}", "x":0.5, "y":1.1,
                                        "xref":"paper", "yref":"paper", "showarrow":False}]}]},
            {"label": "Long Rides (>10 km)", "method": "update",
             "args": [{"visible": [False, False, False, True]},
                      {"annotations": [{"text": f"Total Long: {total_long}", "x":0.5, "y":1.1,
                                        "xref":"paper", "yref":"paper", "showarrow":False}]}]}
        ],
        "direction": "down"
    }]
) 

# 5. Booking Value vs Time
    fig5 = go.Figure()

# All Payment Methods
    fig5.add_trace(go.Box(x=df_Uber["Hour"], y=df_Uber["Booking Value"], name="All Payment Methods"))

# Individual Payment Methods
    for pm in ["UPI", "Debit Card", "Cash", "Uber Wallet", "Credit Card"]:
        fig5.add_trace(go.Box(
        x=df_Uber[df_Uber["Payment Method"]==pm]["Hour"],
        y=df_Uber[df_Uber["Payment Method"]==pm]["Booking Value"],
        name=pm
    ))

# Counts for each payment method
    counts = df_Uber['Payment Method'].value_counts()
#'UPI' 'Debit Card' 'Cash' 'Uber Wallet' 'Credit Card'
# Dropdown buttons
    fig5.update_layout(
    title="Uber Booking Value Distribution by Hour",
    updatemenus=[{
        "buttons": [
            {"label": "All Payment Methods", "method": "update",
             "args": [{"visible": [True, False, False, False, False, False]},
                      {"annotations": [{"text": f"Total: {len(df_Uber)}", "x":0.5, "y":1.1, "xref":"paper", "yref":"paper", "showarrow":False}]}]},

            {"label": "Cash", "method": "update",
             "args": [{"visible": [False, True, False, False, False, False]},
                      {"annotations": [{"text": f"Total Cash: {counts['Cash']}", "x":0.5, "y":1.1, "xref":"paper", "yref":"paper", "showarrow":False}]}]},

            {"label": "UPI", "method": "update",
             "args": [{"visible": [False, False, True, False, False, False]},
                      {"annotations": [{"text": f"Total UPI: {counts['UPI']}", "x":0.5, "y":1.1, "xref":"paper", "yref":"paper", "showarrow":False}]}]},

            {"label": "Uber Wallet", "method": "update",
             "args": [{"visible": [False, False, False, True, False, False]},
                      {"annotations": [{"text": f"Total Uber Wallet: {counts['Uber Wallet']}", "x":0.5, "y":1.1, "xref":"paper", "yref":"paper", "showarrow":False}]}]},

            {"label": "Debit Card", "method": "update",
             "args": [{"visible": [False, False, False, False, True, False]},
                      {"annotations": [{"text": f"Total Debit Card: {counts['Debit Card']}", "x":0.5, "y":1.1, "xref":"paper", "yref":"paper", "showarrow":False}]}]},

            {"label": "Credit Card", "method": "update",
             "args": [{"visible": [False, False, False, False, False, True]},
                      {"annotations": [{"text": f"Total Credit Card: {counts['Credit Card']}", "x":0.5, "y":1.1, "xref":"paper", "yref":"paper", "showarrow":False}]}]}
        ],
        "direction": "down"
    }]
)

# Convert graphs to HTML
    graph1 = fig1.to_html(full_html=False)
    graph2 = fig2.to_html(full_html=False)
    graph3 = fig3.to_html(full_html=False)
    graph4 = fig4.to_html(full_html=False)
    graph5 = fig5.to_html(full_html=False)

    return render_template("ola.html",
                           graph1=graph1,
                           graph2=graph2,
                           graph3=graph3,
                           graph4=graph4,
                           graph5=graph5)




@app.route('/3dmap')
def map():
    # Comprehensive coordinate mapping for all locations
    location_coords = {
        # Uber locations (real Delhi/NCR areas)
        'AIIMS': [28.5689, 77.1905],
        'Adarsh Nagar': [28.7350, 77.2032],
        'Akshardham': [28.6051, 77.2873],
        'Ambience Mall': [28.4711, 77.0707],
        'Anand Vihar': [28.6127, 77.3136],
        'Anand Vihar ISBT': [28.6127, 77.3136],
        'Ardee City': [28.4489, 77.0881],
        'Arjangarh': [28.4250, 77.0550],
        'Ashok Park Main': [28.5900, 77.1700],
        'Ashok Vihar': [28.6450, 77.1150],
        'Ashram': [28.5693, 77.2473],
        'Aya Nagar': [28.4000, 77.1300],
        'Azadpur': [28.6733, 77.0833],
        'Badarpur': [28.4200, 77.2900],
        'Badshahpur': [28.3300, 77.0200],
        'Bahadurgarh': [28.7450, 76.8950],
        'Barakhamba Road': [28.6200, 77.2200],
        'Basai Dhankot': [28.4500, 77.0400],
        'Bhikaji Cama Place': [28.5650, 77.2100],
        'Bhiwadi': [28.3950, 77.0250],
        'Botanical Garden': [28.5350, 77.1950],
        'Central Secretariat': [28.6149, 77.2449],
        'Chanakyapuri': [28.5550, 77.1800],
        'Chandni Chowk': [28.6505, 77.2303],
        'Chhatarpur': [28.4650, 77.1200],
        'Chirag Delhi': [28.5200, 77.2050],
        'Civil Lines Gurgaon': [28.4300, 77.0800],
        'Connaught Place': [28.6329, 77.1897],
        'Cyber Hub': [28.4595, 77.0968],
        'DLF City Court': [28.4570, 77.0850],
        'DLF Phase 3': [28.4500, 77.0800],
        'Delhi Gate': [28.6405, 77.2325],
        'Dilshad Garden': [28.6420, 77.3180],
        'Dwarka Mor': [28.5899, 77.0449],
        'Dwarka Sector 21': [28.5700, 77.0400],
        'Faridabad Sector 15': [28.3800, 77.3200],
        'GTB Nagar': [28.7150, 77.2850],
        'Ghaziabad': [28.6692, 77.4538],
        'Ghitorni': [28.4265, 77.0959],
        'Ghitorni Village': [28.4265, 77.0959],
        'Golf Course Road': [28.3800, 77.0500],
        'Govindpuri': [28.5050, 77.2450],
        'Greater Kailash': [28.5287, 77.2168],
        'Greater Noida': [28.4255, 77.5820],
        'Green Park': [28.5620, 77.2000],
        'Gurgaon Railway Station': [28.4593, 77.0733],
        'Gurgaon Sector 29': [28.4574, 77.0714],
        'Gurgaon Sector 56': [28.4089, 77.0856],
        'Gwal Pahari': [28.4200, 77.0650],
        'Hauz Khas': [28.5494, 77.2001],
        'Hauz Rani': [28.5600, 77.1900],
        'Hero Honda Chowk': [28.4900, 77.0500],
        'Huda City Centre': [28.3700, 77.1100],
        'IFFCO Chowk': [28.4732, 77.0756],
        'IGI Airport': [28.5564, 77.1200],
        'IGNOU Road': [28.5340, 77.1950],
        'IIT Delhi': [28.5460, 77.1927],
        'IMT Manesar': [28.3840, 77.0593],
        'INA Market': [28.5650, 77.2000],
        'ITO': [28.6266, 77.2425],
        'Inderlok': [28.7041, 77.2365],
        'India Gate': [28.6129, 77.2295],
        'Indirapuram': [28.6400, 77.3900],
        'Indraprastha': [28.5950, 77.2450],
        'Jahangirpuri': [28.7450, 77.1100],
        'Jama Masjid': [28.6560, 77.2314],
        'Janakpuri': [28.5150, 77.0650],
        'Jasola': [28.4600, 77.1700],
        'Jhilmil': [28.6504, 77.3099],
        'Jor Bagh': [28.5900, 77.2100],
        'Kadarpur': [28.3400, 77.3500],
        'Kalkaji': [28.5450, 77.2550],
        'Kanhaiya Nagar': [28.6300, 77.3400],
        'Karkarduma': [28.6150, 77.3200],
        'Karol Bagh': [28.6430, 77.1852],
        'Kashmere Gate': [28.6500, 77.2400],
        'Kashmere Gate ISBT': [28.6500, 77.2400],
        'Kaushambi': [28.6150, 77.3850],
        'Keshav Puram': [28.7050, 77.1350],
        'Khan Market': [28.5926, 77.2408],
        'Khandsa': [28.3780, 77.0589],
        'Kherki Daula Toll': [28.3900, 77.0700],
        'Kirti Nagar': [28.6150, 77.0850],
        'Lajpat Nagar': [28.5670, 77.2307],
        'Lal Quila': [28.6562, 77.2409],
        'Laxmi Nagar': [28.5850, 77.2550],
        'Lok Kalyan Marg': [28.5900, 77.2050],
        'MG Road': [28.6139, 77.1911],
        'Madipur': [28.7050, 77.0600],
        'Maidan Garhi': [28.4750, 77.1200],
        'Malviya Nagar': [28.5244, 77.1855],
        'Mandi House': [28.6300, 77.2400],
        'Manesar': [28.3950, 77.0670],
        'Mansarovar Park': [28.6550, 77.0600],
        'Mayur Vihar': [28.5920, 77.2773],
        'Meerut': [28.9800, 77.7050],
        'Mehrauli': [28.5244, 77.1621],
        'Model Town': [28.7300, 77.1700],
        'Moolchand': [28.5640, 77.2250],
        'Moti Nagar': [28.6550, 77.0950],
        'Mundka': [28.7100, 76.9900],
        'Munirka': [28.5300, 77.1550],
        'Narsinghpur': [28.4500, 77.3500],
        'Nawada': [28.5250, 77.0450],
        'Nehru Place': [28.5540, 77.2500],
        'Netaji Subhash Place': [28.6550, 77.2300],
        'New Colony': [28.6100, 77.1400],
        'New Delhi Railway Station': [28.6431, 77.2197],
        'Nirman Vihar': [28.5990, 77.3050],
        'Noida Extension': [28.5800, 77.4000],
        'Noida Film City': [28.6050, 77.3700],
        'Noida Sector 18': [28.5890, 77.3615],
        'Noida Sector 62': [28.4250, 77.3650],
        'Okhla': [28.5250, 77.2600],
        'Old Gurgaon': [28.4300, 77.0500],
        'Paharganj': [28.6450, 77.2200],
        'Palam Vihar': [28.3949, 77.0563],
        'Panchsheel Park': [28.5220, 77.1700],
        'Panipat': [29.3900, 77.2800],
        'Paschim Vihar': [28.6500, 77.0550],
        'Pataudi Chowk': [28.4080, 77.0700],
        'Patel Chowk': [28.6250, 77.2350],
        'Peeragarhi': [28.6750, 76.9900],
        'Pitampura': [28.7400, 77.0800],
        'Pragati Maidan': [28.6200, 77.2450],
        'Preet Vihar': [28.6050, 77.3150],
        'Pulbangash': [28.5450, 77.0500],
        'Punjabi Bagh': [28.6550, 77.0550],
        'Qutub Minar': [28.5244, 77.1750],
        'RK Puram': [28.5470, 77.1420],
        'Raj Nagar Extension': [28.6100, 77.3800],
        'Rajiv Chowk': [28.6330, 77.2000],
        'Rajiv Nagar': [28.5950, 77.2200],
        'Rajouri Garden': [28.6600, 76.9950],
        'Ramesh Nagar': [28.6600, 77.0800],
        'Rithala': [28.7050, 77.0450],
        'Rohini': [28.7550, 77.0050],
        'Rohini East': [28.7350, 77.0350],
        'Rohini West': [28.7550, 76.9850],
        'Sadar Bazar Gurgaon': [28.4300, 77.0400],
        'Saidulajab': [28.5250, 77.1900],
        'Saket': [28.5244, 77.1600],
        'Saket A Block': [28.5244, 77.1600],
        'Samaypur Badli': [28.7100, 77.0850],
        'Sarai Kale Khan': [28.5900, 77.2650],
        'Sarojini Nagar': [28.5650, 77.2000],
        'Satguru Ram Singh Marg': [28.5430, 77.1900],
        'Seelampur': [28.6100, 77.3050],
        'Shahdara': [28.6400, 77.2900],
        'Shastri Nagar': [28.6682, 77.2263],
        'Shastri Park': [28.6850, 77.2450],
        'Shivaji Park': [28.5650, 77.2850],
        'Sikanderpur': [28.4500, 77.1000],
        'Sohna Road': [28.3500, 77.0900],
        'Sonipat': [29.0167, 77.6333],
        'South Extension': [28.5670, 77.2100],
        'Subhash Chowk': [28.6550, 77.1450],
        'Subhash Nagar': [28.6400, 77.1000],
        'Sultanpur': [28.4800, 77.0950],
        'Sushant Lok': [28.4650, 77.0950],
        'Tagore Garden': [28.6500, 76.9900],
        'Tilak Nagar': [28.6450, 77.0750],
        'Tis Hazari': [28.6650, 77.2550],
        'Tughlakabad': [28.4800, 77.2500],
        'Udyog Bhawan': [28.5750, 77.2200],
        'Udyog Vihar': [28.4800, 77.0600],
        'Udyog Vihar Phase 4': [28.4750, 77.0550],
        'Uttam Nagar': [28.6550, 77.0200],
        'Vaishali': [28.6350, 77.3700],
        'Vasant Kunj': [28.5150, 77.1550],
        'Vatika Chowk': [28.4750, 77.1050],
        'Vidhan Sabha': [28.6100, 77.2000],
        'Vinobapuri': [28.5550, 77.2550],
        'Vishwavidyalaya': [28.6550, 77.2200],
        'Welcome': [28.6650, 77.3000],
        'Yamuna Bank': [28.6200, 77.2900],
        
        # Ola locations (standardized areas)
        'Area-1': [28.6000, 77.2000],
        'Area-2': [28.5900, 77.2100],
        'Area-3': [28.5800, 77.2200],
        'Area-4': [28.5700, 77.1900],
        'Area-5': [28.5600, 77.2300],
        'Area-6': [28.5500, 77.2400],
        'Area-7': [28.5400, 77.1800],
        'Area-8': [28.5300, 77.2500],
        'Area-9': [28.5200, 77.1700],
        'Area-10': [28.5100, 77.2600],
        'Area-11': [28.5000, 77.1600],
        'Area-12': [28.4900, 77.2700],
        'Area-13': [28.4800, 77.1500],
        'Area-14': [28.4700, 77.2800],
        'Area-15': [28.4600, 77.1400],
        'Area-16': [28.4500, 77.2900],
        'Area-17': [28.4400, 77.1300],
        'Area-18': [28.4300, 77.3000],
        'Area-19': [28.4200, 77.1200],
        'Area-20': [28.4100, 77.3100],
        'Area-21': [28.4000, 77.1100],
        'Area-22': [28.3900, 77.3200],
        'Area-23': [28.3800, 77.1000],
        'Area-24': [28.3700, 77.3300],
        'Area-25': [28.3600, 77.0900],
        'Area-26': [28.3500, 77.3400],
        'Area-27': [28.3400, 77.0800],
        'Area-28': [28.3300, 77.3500],
        'Area-29': [28.3200, 77.0700],
        'Area-30': [28.3100, 77.3600],
        'Area-31': [28.3000, 77.0600],
        'Area-32': [28.2900, 77.3700],
        'Area-33': [28.2800, 77.0500],
        'Area-34': [28.2700, 77.3800],
        'Area-35': [28.2600, 77.0400],
        'Area-36': [28.2500, 77.3900],
        'Area-37': [28.2400, 77.0300],
        'Area-38': [28.2300, 77.4000],
        'Area-39': [28.2200, 77.0200],
        'Area-40': [28.2100, 77.4100],
        'Area-41': [28.2000, 77.0100],
        'Area-42': [28.1900, 77.4200],
        'Area-43': [28.1800, 77.0000],
        'Area-44': [28.1700, 77.4300],
        'Area-45': [28.1600, 77.3900],
        'Area-46': [28.1500, 77.3800],
        'Area-47': [28.1400, 77.3700],
        'Area-48': [28.1300, 77.3600],
        'Area-49': [28.1200, 77.3500],
        'Area-50': [28.1100, 77.3400],
    }

    # Build comprehensive data for 3D visualization
    def process_data(df, service_name):
        data_list = []
        for _, row in df.iterrows():
            try:
                pickup = row.get('Pickup Location', '')
                drop = row.get('Drop Location', '')
                distance = row.get('Ride Distance', None)
                status = row.get('Booking Status', '')
                vehicle = row.get('Vehicle Type', '')
                hour = row.get('Hour', 0)
                
                # Handle different column names between datasets
                if pd.isna(hour) and 'Time' in row:
                    try:
                        time_val = pd.to_datetime(row['Time'])
                        hour = time_val.hour
                    except:
                        hour = 0
                
                data_list.append({
                    'pickup': pickup,
                    'drop': drop,
                    'distance': float(distance) if pd.notna(distance) else None,
                    'status': status,
                    'vehicle_type': vehicle,
                    'hour': int(hour) if pd.notna(hour) else 0,
                    'service': service_name
                })
            except Exception as e:
                continue
        return data_list

    # Process both datasets
    uber_data = process_data(df_Uber, 'uber')
    ola_data = process_data(df_Ola, 'ola')
    all_data = uber_data + ola_data

    return render_template('3Dmap.html', 
                         all_data=json.dumps(all_data),
                         location_coords=json.dumps(location_coords))




@app.route("/Comparison", methods=["GET"])
def comparison():
    # Graph 1: Hourly Demand Trend Comparison
    uber_all = df_Uber.groupby('Hour').size()
    ola_all = df_Ola.groupby('Hour').size()

    uber_weekday = df_Uber[df_Uber['DayType'] == 'Weekday'].groupby('Hour').size()
    ola_weekday = df_Ola[df_Ola['DayType'] == 'Weekday'].groupby('Hour').size()

    uber_weekend = df_Uber[df_Uber['DayType'] == 'Weekend'].groupby('Hour').size()
    ola_weekend = df_Ola[df_Ola['DayType'] == 'Weekend'].groupby('Hour').size()

    uber_peak = df_Uber[df_Uber['HourType'] == 'Peak'].groupby('Hour').size()
    ola_peak = df_Ola[df_Ola['HourType'] == 'Peak'].groupby('Hour').size()

    uber_offpeak = df_Uber[df_Uber['HourType'] == 'Off-Peak'].groupby('Hour').size()
    ola_offpeak = df_Ola[df_Ola['HourType'] == 'Off-Peak'].groupby('Hour').size()

    pickup_zones = sorted(set(df_Uber['Pickup Location'].dropna().unique()).union(set(df_Ola['Pickup Location'].dropna().unique())))
    pickup_zone = pickup_zones[0] if pickup_zones else None
    uber_zone = df_Uber[df_Uber['Pickup Location'] == pickup_zone].groupby('Hour').size() if pickup_zone else pd.Series(dtype='int')
    ola_zone = df_Ola[df_Ola['Pickup Location'] == pickup_zone].groupby('Hour').size() if pickup_zone else pd.Series(dtype='int')

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=uber_all.index, y=uber_all.values, mode='lines+markers', name='Uber All Dates'))
    fig.add_trace(go.Scatter(x=ola_all.index, y=ola_all.values, mode='lines+markers', name='Ola All Dates'))
    fig.add_trace(go.Scatter(x=uber_weekday.index, y=uber_weekday.values, mode='lines+markers', name='Uber Weekday'))
    fig.add_trace(go.Scatter(x=ola_weekday.index, y=ola_weekday.values, mode='lines+markers', name='Ola Weekday'))
    fig.add_trace(go.Scatter(x=uber_weekend.index, y=uber_weekend.values, mode='lines+markers', name='Uber Weekend'))
    fig.add_trace(go.Scatter(x=ola_weekend.index, y=ola_weekend.values, mode='lines+markers', name='Ola Weekend'))
    fig.add_trace(go.Scatter(x=uber_peak.index, y=uber_peak.values, mode='lines+markers', name='Uber Peak'))
    fig.add_trace(go.Scatter(x=ola_peak.index, y=ola_peak.values, mode='lines+markers', name='Ola Peak'))
    fig.add_trace(go.Scatter(x=uber_offpeak.index, y=uber_offpeak.values, mode='lines+markers', name='Uber Off-Peak'))
    fig.add_trace(go.Scatter(x=ola_offpeak.index, y=ola_offpeak.values, mode='lines+markers', name='Ola Off-Peak'))
    if pickup_zone:
        fig.add_trace(go.Scatter(x=uber_zone.index, y=uber_zone.values, mode='lines+markers', name=f'Uber {pickup_zone}'))
        fig.add_trace(go.Scatter(x=ola_zone.index, y=ola_zone.values, mode='lines+markers', name=f'Ola {pickup_zone}'))

    fig.update_layout(
        title="Ola vs Uber Hourly Demand Trend",
        xaxis_title="Hour of Day",
        yaxis_title="Bookings",
        legend_title="Service",
        template='plotly_white',
        updatemenus=[{
            "buttons": [
                {"label": "All Dates", "method": "update", "args": [{"visible": [True, True, False, False, False, False, False, False, False, False, False, False]}]},
                {"label": "Weekday", "method": "update", "args": [{"visible": [False, False, True, True, False, False, False, False, False, False, False, False]}]},
                {"label": "Weekend", "method": "update", "args": [{"visible": [False, False, False, False, True, True, False, False, False, False, False, False]}]},
                {"label": "Peak Hours", "method": "update", "args": [{"visible": [False, False, False, False, False, False, True, True, False, False, False, False]}]},
                {"label": "Off-Peak Hours", "method": "update", "args": [{"visible": [False, False, False, False, False, False, False, False, True, True, False, False]}]},
                {"label": "Pickup Zone", "method": "update", "args": [{"visible": [False, False, False, False, False, False, False, False, False, False, True, True]}]}
            ],
            "direction": "down",
            "showactive": True
        }]
    )

    # Graph 2: Pickup vs Drop Comparison
    fig2 = go.Figure()
    vehicle_types = sorted(set(df_Ola['Vehicle Type'].dropna().unique()).union(set(df_Uber['Vehicle Type'].dropna().unique())))
    for v in vehicle_types:
        ola_subset = df_Ola[df_Ola['Vehicle Type'] == v]
        uber_subset = df_Uber[df_Uber['Vehicle Type'] == v]
        fig2.add_trace(go.Bar(x=ola_subset['Pickup Location'], y=ola_subset.groupby('Pickup Location').size(), name=f'Ola {v}'))
        fig2.add_trace(go.Bar(x=uber_subset['Pickup Location'], y=uber_subset.groupby('Pickup Location').size(), name=f'Uber {v}'))

    fig2.update_layout(
        title="Pickup vs Drop Comparison",
        template='plotly_white',
        updatemenus=[{
            "buttons": [{"label": v, "method": "update", "args": [{"visible": [False] * (len(vehicle_types) * 2)}]} for v in vehicle_types] + [{"label": "All", "method": "update", "args": [{"visible": [True] * (len(vehicle_types) * 2)}]}],
            "direction": "down",
            "showactive": True
        }]
    )
    # Fix visibility for each button
    for i, v in enumerate(vehicle_types):
        start_idx = i * 2
        fig2.layout.updatemenus[0].buttons[i].args[0]["visible"][start_idx:start_idx+2] = [True, True]

    # Graph 3: Cancellation Analysis Comparison
    fig3 = go.Figure()
    statuses = sorted(set(df_Ola['Booking Status'].dropna().unique()).union(set(df_Uber['Booking Status'].dropna().unique())))
    for s in statuses:
        ola_count = len(df_Ola[df_Ola['Booking Status'] == s])
        uber_count = len(df_Uber[df_Uber['Booking Status'] == s])
        fig3.add_trace(go.Bar(x=['Ola', 'Uber'], y=[ola_count, uber_count], name=s))

    fig3.update_layout(
        title="Cancellation Analysis Comparison",
        template='plotly_white',
        updatemenus=[{
            "buttons": [{"label": s, "method": "update", "args": [{"visible": [False] * len(statuses)}]} for s in statuses] + [{"label": "All", "method": "update", "args": [{"visible": [True] * len(statuses)}]}],
            "direction": "down",
            "showactive": True
        }]
    )
    for i, s in enumerate(statuses):
        fig3.layout.updatemenus[0].buttons[i].args[0]["visible"][i] = True

    # Graph 4: Ride Distance Distribution Comparison
    fig4 = go.Figure()
    fig4.add_trace(go.Histogram(x=df_Ola['Ride Distance'], name='Ola All', opacity=0.7))
    fig4.add_trace(go.Histogram(x=df_Uber['Ride Distance'], name='Uber All', opacity=0.7))
    fig4.add_trace(go.Histogram(x=df_Ola[df_Ola['Ride Distance'] < 5]['Ride Distance'], name='Ola Short', opacity=0.7))
    fig4.add_trace(go.Histogram(x=df_Uber[df_Uber['Ride Distance'] < 5]['Ride Distance'], name='Uber Short', opacity=0.7))
    fig4.add_trace(go.Histogram(x=df_Ola[(df_Ola['Ride Distance'] >= 5) & (df_Ola['Ride Distance'] <= 10)]['Ride Distance'], name='Ola Medium', opacity=0.7))
    fig4.add_trace(go.Histogram(x=df_Uber[(df_Uber['Ride Distance'] >= 5) & (df_Uber['Ride Distance'] <= 10)]['Ride Distance'], name='Uber Medium', opacity=0.7))
    fig4.add_trace(go.Histogram(x=df_Ola[df_Ola['Ride Distance'] > 10]['Ride Distance'], name='Ola Long', opacity=0.7))
    fig4.add_trace(go.Histogram(x=df_Uber[df_Uber['Ride Distance'] > 10]['Ride Distance'], name='Uber Long', opacity=0.7))

    fig4.update_layout(
        title="Ride Distance Distribution Comparison",
        template='plotly_white',
        updatemenus=[{
            "buttons": [
                {"label": "All", "method": "update", "args": [{"visible": [True, True, False, False, False, False, False, False]}]},
                {"label": "Short", "method": "update", "args": [{"visible": [False, False, True, True, False, False, False, False]}]},
                {"label": "Medium", "method": "update", "args": [{"visible": [False, False, False, False, True, True, False, False]}]},
                {"label": "Long", "method": "update", "args": [{"visible": [False, False, False, False, False, False, True, True]}]}
            ],
            "direction": "down",
            "showactive": True
        }]
    )

    # Graph 5: Booking Value vs Time Comparison
    fig5 = go.Figure()
    payment_methods = sorted(set(df_Ola['Payment Method'].dropna().unique()).union(set(df_Uber['Payment Method'].dropna().unique())))
    for p in payment_methods:
        ola_subset = df_Ola[df_Ola['Payment Method'] == p]
        uber_subset = df_Uber[df_Uber['Payment Method'] == p]
        fig5.add_trace(go.Box(x=ola_subset['Hour'], y=ola_subset['Booking Value'], name=f'Ola {p}'))
        fig5.add_trace(go.Box(x=uber_subset['Hour'], y=uber_subset['Booking Value'], name=f'Uber {p}'))

    fig5.update_layout(
        title="Booking Value vs Time Comparison",
        template='plotly_white',
        updatemenus=[{
            "buttons": [{"label": p, "method": "update", "args": [{"visible": [False] * (len(payment_methods) * 2)}]} for p in payment_methods] + [{"label": "All", "method": "update", "args": [{"visible": [True] * (len(payment_methods) * 2)}]}],
            "direction": "down",
            "showactive": True
        }]
    )
    for i, p in enumerate(payment_methods):
        start_idx = i * 2
        fig5.layout.updatemenus[0].buttons[i].args[0]["visible"][start_idx:start_idx+2] = [True, True]

    # Convert to HTML
    graph = fig.to_html(full_html=False)
    graph2 = fig2.to_html(full_html=False)
    graph3 = fig3.to_html(full_html=False)
    graph4 = fig4.to_html(full_html=False)
    graph5 = fig5.to_html(full_html=False)

    return render_template(
        "Comparison.html",
        graph=graph,
        graph2=graph2,
        graph3=graph3,
        graph4=graph4,
        graph5=graph5
    )
    




@app.route('/Sign_in')
def sign_in():
    return render_template('Sign_in.html')




@app.route('/Sign_up')
def sign_up():
    return render_template('Sign_up.html')

@app.route('/map')
def map1():
    return render_template('map.html')




if __name__ == "__main__":
    app.run(debug=True)