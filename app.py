import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
from datetime import datetime, timedelta
import calendar

# Set page config
st.set_page_config(
    page_title="Clarus Restaurant Analytics",
    page_icon="🍽️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for Clarus restaurant styling with warm colors
st.markdown("""
<style>
    .main-header {
        font-size: 3.5rem;
        color: #dc2626;
        text-align: center;
        margin-bottom: 2rem;
        font-weight: bold;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.1);
    }
    .clarus-brand {
        font-size: 1.4rem;
        color: #b91c1c;
        font-weight: bold;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f8f9fa;
        padding: 1.5rem;
        border-radius: 12px;
        border-left: 6px solid #dc2626;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        margin-bottom: 1rem;
    }
    .restaurant-specific {
        background: linear-gradient(135deg, #dc2626 0%, #ef4444 100%);
        padding: 1.5rem;
        border-radius: 12px;
        color: white;
        margin: 1.5rem 0;
        box-shadow: 0 6px 12px rgba(0,0,0,0.15);
    }
    .sidebar .sidebar-content {
        background-color: #fef7f0;
    }
    .upload-section {
        border: 3px dashed #dc2626;
        border-radius: 12px;
        padding: 1.5rem;
        text-align: center;
        background-color: #fef7f0;
        margin-bottom: 1rem;
    }
    .clarus-footer {
        text-align: center;
        padding: 2rem;
        background: linear-gradient(135deg, #dc2626 0%, #ef4444 100%);
        color: white;
        border-radius: 12px;
        margin-top: 3rem;
        box-shadow: 0 6px 12px rgba(0,0,0,0.15);
    }
    .stMetric > div > div > div > div {
        font-size: 2rem !important;
        font-weight: bold !important;
    }
    .stMetric > div > div > div > div:first-child {
        font-size: 1.2rem !important;
        color: #dc2626 !important;
        font-weight: 600 !important;
    }
    /* Improve chart readability */
    .js-plotly-plot {
        border-radius: 8px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
</style>
""", unsafe_allow_html=True)

@st.cache_data
def load_data(file_path_or_buffer):
    """Load and preprocess the restaurant POS data"""
    try:
        # Handle both file paths and uploaded files
        if isinstance(file_path_or_buffer, str):
            # It's a file path
            if file_path_or_buffer.endswith('.xlsx'):
                df = pd.read_excel(file_path_or_buffer)
            else:
                df = pd.read_csv(file_path_or_buffer)
        else:
            # It's an uploaded file buffer
            if file_path_or_buffer.name.endswith('.xlsx'):
                df = pd.read_excel(file_path_or_buffer)
            else:
                df = pd.read_csv(file_path_or_buffer)
        
        # Convert timestamp to datetime
        df['Timestamp'] = pd.to_datetime(df['Timestamp'])
        
        # Create additional date columns for easier filtering
        df['Date'] = df['Timestamp'].dt.date
        df['Month'] = df['Timestamp'].dt.to_period('M')
        df['Year'] = df['Timestamp'].dt.year
        df['Day_of_Week'] = df['Timestamp'].dt.day_name()
        df['Hour'] = df['Timestamp'].dt.hour
        df['Month_Name'] = df['Timestamp'].dt.strftime('%B %Y')
        
        # Calculate restaurant-specific metrics
        df['Revenue'] = df['Total_Amount']
        df['Discount_Amount'] = df['Quantity'] * df['Unit_Price'] * (df['Discount'] / 100)
        
        # Create meal periods
        df['Meal_Period'] = df['Hour'].apply(lambda x: 
            'Breakfast' if 6 <= x < 11 else
            'Lunch' if 11 <= x < 16 else
            'Dinner' if 16 <= x < 22 else
            'Late Night'
        )
        
        return df
    except Exception as e:
        st.error(f"Error loading data: {str(e)}")
        st.info("Please ensure your file has the required columns: Transaction_ID, Timestamp, Employee_ID, Customer_ID, Item_Name, Category, Quantity, Unit_Price, Discount, Payment_Method, Total_Amount, Tax, Tip")
        return None

def create_daily_sales_trend(df):
    """Create daily sales trend line chart for restaurant with improved readability"""
    daily_sales = df.groupby('Date')['Revenue'].sum().reset_index()
    daily_sales['Date'] = pd.to_datetime(daily_sales['Date'])
    
    fig = px.line(
        daily_sales, 
        x='Date', 
        y='Revenue',
        title='Daily Restaurant Sales',
        labels={'Revenue': 'Total Revenue ($)', 'Date': 'Date'},
        line_shape='spline'
    )
    
    fig.update_traces(
        line_color='#dc2626',
        line_width=4,
        hovertemplate='<b>Date:</b> %{x}<br><b>Revenue:</b> $%{y:,.2f}<extra></extra>',
        mode='lines+markers',
        marker=dict(size=6, color='#dc2626')
    )
    
    fig.update_layout(
        title_font_size=16,
        title_x=0.5,
        title_y=0.92,
        title_font_color='#dc2626',
        xaxis_title_font_size=14,
        yaxis_title_font_size=14,
        font_size=12,
        hovermode='x unified',
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        height=450,
        margin=dict(t=80, b=50, l=60, r=50),
        yaxis=dict(
            tickformat='$,.0f',
            gridcolor='rgba(128, 128, 128, 0.2)'
        ),
        xaxis=dict(
            gridcolor='rgba(128, 128, 128, 0.2)'
        )
    )
    
    return fig

def create_category_breakdown(df):
    """Create restaurant menu category breakdown chart"""
    category_revenue = df.groupby('Category')['Revenue'].sum().reset_index()
    category_revenue = category_revenue.sort_values('Revenue', ascending=False)
    
    # Restaurant color scheme - warm colors
    restaurant_colors = ['#dc2626', '#ef4444', '#f87171', '#fca5a5', '#fed7d7', '#fef2f2', '#fff5f5']
    
    col1, col2 = st.columns(2)
    
    with col1:
        fig_pie = px.pie(
            category_revenue,
            values='Revenue',
            names='Category',
            title='Revenue by Menu Category',
            color_discrete_sequence=restaurant_colors
        )
        fig_pie.update_traces(
            hovertemplate='<b>%{label}</b><br>Revenue: $%{value:,.2f}<br>Percentage: %{percent}<extra></extra>',
            textposition="auto",
            textinfo="percent+label",
            textfont_size=11,
            marker=dict(line=dict(color='#FFFFFF', width=2))
        )
        fig_pie.update_layout(
            title_font_size=14, 
            title_x=0.5,
            title_y=0.92,
            title_font_color='#dc2626',
            font_size=11,
            height=400,
            margin=dict(t=70, b=40, l=40, r=40)
        )
        st.plotly_chart(fig_pie, use_container_width=True)
    
    with col2:
        fig_bar = px.bar(
            category_revenue,
            x='Category',
            y='Revenue',
            title='Revenue by Category',
            color='Revenue',
            color_continuous_scale=['#fca5a5', '#dc2626'],
            text='Revenue'
        )
        fig_bar.update_traces(
            hovertemplate='<b>%{x}</b><br>Revenue: $%{y:,.2f}<extra></extra>',
            texttemplate='$%{text:,.0f}',
            textposition='outside',
            textfont_size=10
        )
        fig_bar.update_layout(
            title_font_size=14, 
            title_x=0.5,
            title_y=0.92,
            title_font_color='#dc2626',
            xaxis_tickangle=-45,
            font_size=11,
            height=400,
            margin=dict(t=70, b=60, l=50, r=50),
            yaxis=dict(
                tickformat='$,.0f',
                title_font_size=12
            ),
            xaxis=dict(
                title_font_size=12
            )
        )
        st.plotly_chart(fig_bar, use_container_width=True)

def create_restaurant_specific_metrics(df):
    """Create restaurant specific metrics"""
    st.markdown("""
    <div class="restaurant-specific">
        <h3>Restaurant Insights</h3>
        <p>Key performance indicators specific to your restaurant business</p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        # Average check size
        avg_check = df['Total_Amount'].mean()
        st.metric("Average Check Size", f"${avg_check:.2f}")
    
    with col2:
        # Table turnover (transactions per hour during peak)
        peak_hours = df[df['Hour'].isin([12, 13, 18, 19, 20])]  # Lunch and dinner peak
        if len(peak_hours) > 0:
            turnover = len(peak_hours) / (len(peak_hours['Hour'].unique()) * len(peak_hours['Date'].unique()))
            st.metric("Peak Hour Turnover", f"{turnover:.1f} orders/hr")
        else:
            st.metric("Peak Hour Turnover", "N/A")
    
    with col3:
        # Popular meal period percentage
        meal_revenue = df.groupby('Meal_Period')['Revenue'].sum()
        top_meal = meal_revenue.idxmax()
        top_meal_pct = (meal_revenue.max() / meal_revenue.sum()) * 100
        st.metric(f"{top_meal} Revenue %", f"{top_meal_pct:.1f}%")
    
    with col4:
        # Average tip percentage
        avg_tip_pct = (df['Tip'].sum() / df['Total_Amount'].sum()) * 100
        st.metric("Average Tip %", f"{avg_tip_pct:.1f}%")

def create_meal_period_heatmap(df):
    """Create meal period sales heatmap for restaurant"""
    # Create hourly data grouped by day
    hourly_daily = df.groupby(['Day_of_Week', 'Hour'])['Revenue'].sum().reset_index()
    
    # Create pivot table for heatmap
    heatmap_data = hourly_daily.pivot(index='Day_of_Week', columns='Hour', values='Revenue').fillna(0)
    
    # Reorder days properly
    day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    heatmap_data = heatmap_data.reindex(day_order)
    
    # Create custom restaurant colorscale
    fig = px.imshow(
        heatmap_data,
        labels=dict(x="Hour of Day", y="Day of Week", color="Revenue ($)"),
        title="Restaurant Sales Heatmap - Revenue by Hour & Day",
        color_continuous_scale=[
            [0.0, '#FFFFFF'],      # White for lowest
            [0.2, '#fef2f2'],      # Very light red
            [0.4, '#fca5a5'],      # Light red
            [0.6, '#f87171'],      # Medium red
            [0.8, '#ef4444'],      # Red
            [1.0, '#dc2626']       # Dark red for highest
        ],
        aspect="auto"
    )
    
    # Improve layout and readability
    fig.update_layout(
        title_font_size=16,
        title_x=0.5,
        title_y=0.92,
        title_font_color='#dc2626',
        xaxis_title_font_size=14,
        yaxis_title_font_size=14,
        font_size=12,
        height=400,
        margin=dict(t=80, b=50, l=120, r=50),
        coloraxis_colorbar=dict(
            title_font_size=12,
            tickfont_size=10
        )
    )
    
    # Add value annotations with smart text color
    # Use conditional text color: dark text on light backgrounds, light text on dark backgrounds
    fig.update_traces(
        texttemplate="$%{z:,.0f}",
        textfont_size=9,
        hovertemplate='<b>%{y}</b><br>Hour: %{x}:00<br>Revenue: $%{z:,.2f}<extra></extra>'
    )
    
    # Add custom text annotations with smart coloring
    max_value = heatmap_data.values.max()
    min_value = heatmap_data.values.min()
    
    annotations = []
    for i, day in enumerate(day_order):
        for j, hour in enumerate(heatmap_data.columns):
            value = heatmap_data.loc[day, hour]
            # Use dark text for light values (< 40% of max), white text for dark values
            text_color = '#333333' if value < (max_value * 0.4) else 'white'
            
            if value > 0:  # Only show text for non-zero values
                annotations.append(
                    dict(
                        x=hour, y=day,
                        text=f'${value:,.0f}',
                        showarrow=False,
                        font=dict(color=text_color, size=9)
                    )
                )
    
    fig.update_layout(annotations=annotations)
    
    return fig

def create_top_menu_items(df):
    """Create top 10 menu items horizontal bar chart"""
    top_items = df.groupby('Item_Name')['Revenue'].sum().reset_index()
    top_items = top_items.sort_values('Revenue', ascending=True).tail(10)
    
    fig = px.bar(
        top_items,
        x='Revenue',
        y='Item_Name',
        orientation='h',
        title='Top 10 Menu Items by Revenue',
        color='Revenue',
        color_continuous_scale=['#fca5a5', '#dc2626'],
        labels={'Revenue': 'Total Revenue ($)', 'Item_Name': 'Menu Item'},
        text='Revenue'
    )
    
    fig.update_traces(
        hovertemplate='<b>%{y}</b><br>Revenue: $%{x:,.2f}<extra></extra>',
        texttemplate='$%{text:,.0f}',
        textposition='outside',
        textfont_size=10
    )
    
    fig.update_layout(
        title_font_size=16,
        title_x=0.5,
        title_y=0.92,
        title_font_color='#dc2626',
        xaxis_title_font_size=14,
        yaxis_title_font_size=14,
        font_size=11,
        height=500,
        margin=dict(t=80, b=50, l=220, r=50),
        xaxis=dict(
            tickformat='$,.0f',
            title='Total Revenue ($)'
        ),
        yaxis=dict(
            title='Menu Item'
        )
    )
    
    return fig

def create_payment_method_chart(df):
    """Create payment method distribution donut chart"""
    payment_dist = df.groupby('Payment_Method')['Revenue'].sum().reset_index()
    
    # Restaurant color scheme for payment methods
    payment_colors = ['#dc2626', '#ef4444', '#f87171', '#fca5a5', '#fed7d7']
    
    fig = go.Figure(data=[go.Pie(
        labels=payment_dist['Payment_Method'],
        values=payment_dist['Revenue'],
        hole=0.4,
        hovertemplate='<b>%{label}</b><br>Revenue: $%{value:,.2f}<br>Percentage: %{percent}<extra></extra>',
        marker_colors=payment_colors,
        textinfo="label+percent",
        textposition="auto",
        textfont_size=11,
        marker=dict(line=dict(color='#FFFFFF', width=2))
    )])
    
    fig.update_layout(
        title='Payment Methods',
        title_font_size=16,
        title_x=0.5,
        title_y=0.90,
        title_font_color='#dc2626',
        font_size=11,
        height=400,
        margin=dict(t=80, b=50, l=50, r=50),
        annotations=[dict(
            text='Payment<br>Methods', 
            x=0.5, y=0.5, 
            font_size=14, 
            font_color='#dc2626',
            showarrow=False
        )]
    )
    
    return fig

def create_server_performance(df):
    """Create server/employee performance metrics for restaurant"""
    emp_metrics = df.groupby('Employee_ID').agg({
        'Revenue': 'sum',
        'Transaction_ID': 'count',
        'Tip': 'sum',
        'Total_Amount': 'sum'
    }).reset_index()
    
    emp_metrics['Avg_Check_Size'] = emp_metrics['Total_Amount'] / emp_metrics['Transaction_ID']
    emp_metrics['Avg_Tip_Pct'] = (emp_metrics['Tip'] / emp_metrics['Total_Amount']) * 100
    emp_metrics = emp_metrics.sort_values('Revenue', ascending=False).head(10)
    
    fig = make_subplots(
        rows=1, cols=2,
        subplot_titles=('Server Revenue Performance', 'Average Tip Percentage'),
        specs=[[{"secondary_y": False}, {"secondary_y": False}]]
    )
    
    # Revenue bar chart
    fig.add_trace(
        go.Bar(
            x=emp_metrics['Employee_ID'],
            y=emp_metrics['Revenue'],
            name='Total Revenue',
            marker_color='#dc2626',
            hovertemplate='<b>Server %{x}</b><br>Revenue: $%{y:,.2f}<extra></extra>'
        ),
        row=1, col=1
    )
    
    # Average tip percentage
    fig.add_trace(
        go.Bar(
            x=emp_metrics['Employee_ID'],
            y=emp_metrics['Avg_Tip_Pct'],
            name='Avg Tip %',
            marker_color='#ef4444',
            hovertemplate='<b>Server %{x}</b><br>Avg Tip: %{y:.1f}%<extra></extra>'
        ),
        row=1, col=2
    )
    
    fig.update_layout(
        title_text='Server Performance',
        title_font_size=16,
        title_x=0.5,
        title_y=0.92,
        showlegend=False,
        height=400,
        margin=dict(t=80, b=50, l=80, r=50)
    )
    
    return fig

def create_customer_frequency(df):
    """Create customer visit frequency histogram"""
    customer_visits = df.groupby('Customer_ID').size().reset_index(name='Visit_Count')
    
    fig = px.histogram(
        customer_visits,
        x='Visit_Count',
        nbins=20,
        title='Customer Visit Frequency',
        labels={'Visit_Count': 'Number of Visits', 'count': 'Number of Customers'},
        color_discrete_sequence=['#dc2626']
    )
    
    fig.update_traces(
        hovertemplate='<b>Visits:</b> %{x}<br><b>Customers:</b> %{y}<extra></extra>'
    )
    
    fig.update_layout(
        title_font_size=16,
        title_x=0.5,
        title_y=0.90,
        title_font_color='#dc2626',
        xaxis_title_font_size=12,
        yaxis_title_font_size=12,
        margin=dict(t=80, b=50, l=50, r=50)
    )
    
    return fig

def create_meal_period_analysis(df):
    """Create meal period revenue analysis"""
    meal_metrics = df.groupby('Meal_Period').agg({
        'Revenue': 'sum',
        'Transaction_ID': 'count',
        'Total_Amount': 'mean'
    }).reset_index()
    
    # Order meal periods logically
    period_order = ['Breakfast', 'Lunch', 'Dinner', 'Late Night']
    meal_metrics['Meal_Period'] = pd.Categorical(meal_metrics['Meal_Period'], categories=period_order, ordered=True)
    meal_metrics = meal_metrics.sort_values('Meal_Period')
    
    fig = px.bar(
        meal_metrics,
        x='Meal_Period',
        y='Revenue',
        title='Revenue by Meal Period',
        color='Revenue',
        color_continuous_scale=['#fca5a5', '#dc2626'],
        text='Revenue',
        labels={'Revenue': 'Total Revenue ($)', 'Meal_Period': 'Meal Period'}
    )
    
    fig.update_traces(
        hovertemplate='<b>%{x}</b><br>Revenue: $%{y:,.2f}<extra></extra>',
        texttemplate='$%{text:,.0f}',
        textposition='outside',
        textfont_size=12
    )
    
    fig.update_layout(
        title_font_size=16,
        title_x=0.5,
        title_y=0.92,
        title_font_color='#dc2626',
        xaxis_title_font_size=12,
        yaxis_title_font_size=12,
        font_size=11,
        height=400,
        margin=dict(t=80, b=50, l=80, r=80),
        yaxis=dict(tickformat='$,.0f')
    )
    
    return fig

def main():
    """Main Clarus restaurant dashboard function"""
    # Header
    st.markdown('<h1 class="main-header"> Clarus Restaurant Analytics</h1>', unsafe_allow_html=True)
    
    # Welcome message
    st.markdown("""
    <div style="background-color: #fef7f0; padding: 1rem; border-radius: 10px; border-left: 5px solid #dc2626; margin-bottom: 2rem;">
        <h4>Welcome to Clarus Restaurant Analytics</h4>
        <p>Transform your restaurant data into actionable business insights with our comprehensive analytics platform designed specifically for food service operations.</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Sidebar - Clean data options
    st.sidebar.header("Data Source")
    
    # Simple two-option approach
    data_option = st.sidebar.radio(
        "Choose your data:",
        ["View Sample Data", "Upload Your Data"],
        help="Select how you'd like to explore the Clarus Restaurant Analytics platform"
    )
    
    if data_option == "Upload Your Data":
        st.sidebar.markdown("**Upload your POS data:**")
        uploaded_file = st.sidebar.file_uploader(
            "Choose CSV or Excel file", 
            type=['csv', 'xlsx'],
            help="Supports CSV and Excel (.xlsx) files"
        )
        st.sidebar.markdown("*Your data stays secure and private.*")
    else:
        uploaded_file = None
    
    # Load data based on user choice
    if uploaded_file is not None:
        df = load_data(uploaded_file)
        st.sidebar.success("Your data loaded successfully!")
        st.sidebar.info(f"Analyzing {len(df):,} transactions")
    else:
        # Try to load sample data
        try:
            df = load_data('synthetic_POS_data_res.xlsx')
            if data_option == "View Sample Data":
                st.sidebar.success("Sample data loaded")
        except:
            try:
                df = load_data('synthetic_POS_data_res.csv')
                if data_option == "View Sample Data":
                    st.sidebar.success("Sample data loaded")
            except:
                st.error("No data available. Please upload your restaurant POS data to get started.")
                st.info("""
                **Required columns:** Transaction_ID, Timestamp, Employee_ID, Customer_ID, Item_Name, Category, Quantity, Unit_Price, Discount, Payment_Method, Total_Amount, Tax, Tip
                """)
                return
    
    if df is None:
        return
    
    # Display data info
    st.sidebar.markdown("---")
    st.sidebar.subheader("Data Overview")
    st.sidebar.write(f"**Total Orders:** {len(df):,}")
    st.sidebar.write(f"**Date Range:** {df['Date'].min()} to {df['Date'].max()}")
    st.sidebar.write(f"**Total Revenue:** ${df['Revenue'].sum():,.2f}")
    
    # Sidebar filters
    st.sidebar.header("Filter Your Data")
    
    # Month filter
    months_available = sorted(df['Month'].unique())
    month_names = [str(month) for month in months_available]
    
    selected_month_idx = st.sidebar.selectbox(
        "Select Month",
        range(len(months_available)),
        format_func=lambda x: month_names[x],
        index=len(months_available)-1  # Default to latest month
    )
    selected_month = months_available[selected_month_idx]
    
    # Filter data by selected month
    filtered_df = df[df['Month'] == selected_month]
    
    # Date range filter within the month
    min_date = filtered_df['Date'].min()
    max_date = filtered_df['Date'].max()
    
    date_range = st.sidebar.date_input(
        "Select Date Range",
        value=[min_date, max_date],
        min_value=min_date,
        max_value=max_date
    )
    
    if len(date_range) == 2:
        filtered_df = filtered_df[
            (filtered_df['Date'] >= date_range[0]) & 
            (filtered_df['Date'] <= date_range[1])
        ]
    
    # Key Metrics Dashboard
    st.header("Performance Metrics")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_revenue = filtered_df['Revenue'].sum()
        st.metric("Total Revenue", f"${total_revenue:,.2f}")
    
    with col2:
        total_orders = filtered_df['Transaction_ID'].nunique()
        st.metric("Total Orders", f"{total_orders:,}")
    
    with col3:
        avg_check = filtered_df['Revenue'].mean()
        st.metric("Average Check", f"${avg_check:.2f}")
    
    with col4:
        unique_customers = filtered_df['Customer_ID'].nunique()
        st.metric("Unique Guests", f"{unique_customers:,}")
    
    # Restaurant specific metrics
    create_restaurant_specific_metrics(filtered_df)
    
    # Main Charts Section
    st.header("Sales Analytics")
    
    # Daily Sales Trend
    st.plotly_chart(create_daily_sales_trend(filtered_df), use_container_width=True)
    
    # Meal Period Heatmap
    st.plotly_chart(create_meal_period_heatmap(filtered_df), use_container_width=True)
    
    # Category Performance
    st.subheader("Menu Category Performance")
    create_category_breakdown(filtered_df)
    
    # Two column layout for additional charts
    col1, col2 = st.columns(2)
    
    with col1:
        st.plotly_chart(create_top_menu_items(filtered_df), use_container_width=True)
    
    with col2:
        st.plotly_chart(create_payment_method_chart(filtered_df), use_container_width=True)
    
    # Server Performance
    st.plotly_chart(create_server_performance(filtered_df), use_container_width=True)
    
    # Customer and Business Insights
    col1, col2 = st.columns(2)
    
    with col1:
        st.plotly_chart(create_customer_frequency(filtered_df), use_container_width=True)
    
    with col2:
        st.plotly_chart(create_meal_period_analysis(filtered_df), use_container_width=True)
    
    # Raw Data Section
    with st.expander("View Raw Transaction Data"):
        st.subheader("Recent Orders")
        display_df = filtered_df.sort_values('Timestamp', ascending=False).head(100)
        
        # Use st.table instead of st.dataframe (doesn't require PyArrow)
        st.table(
            display_df[['Timestamp', 'Item_Name', 'Category', 'Quantity', 'Unit_Price', 'Total_Amount', 'Payment_Method']].head(20)
        )
        
        if len(display_df) > 20:
            st.info(f"Showing first 20 of {len(display_df)} orders. Download CSV below for complete data.")
        
        # Download button
        csv = filtered_df.to_csv(index=False)
        st.download_button(
            label="Download Restaurant Analytics Report (CSV)",
            data=csv,
            file_name=f"clarus_restaurant_analytics_{selected_month}.csv",
            mime="text/csv"
        )
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div class="clarus-footer">
        <h4>Clarus Restaurant Analytics Platform</h4>
        <p><em>Built with Streamlit & Plotly | © 2024 Clarus Business Intelligence</em></p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()