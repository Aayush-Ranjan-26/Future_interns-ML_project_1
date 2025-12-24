import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import warnings
from typing import Optional, Any
from io import BytesIO
import zipfile

# Suppress warnings
warnings.filterwarnings("ignore")

# Page configuration
st.set_page_config(
    page_title="RetailX Analytics Hub",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS styling - Dark Theme with Minimal Design
st.markdown("""
    <style>
        /* Remove white navbar */
        header[data-testid="stHeader"] {
            display: none;
        }
        
        /* Hide Streamlit menu */
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        header {visibility: hidden;}
        
        /* Dark theme base - Using Design Tokens */
        .stApp {
            background-color: var(--page-bg, #0B1220);
            background-image: linear-gradient(135deg, #0B1220 0%, #0F1724 100%);
        }
        
        .main {
            padding-top: 1rem;
            background-color: transparent;
        }
        
        /* Hero section styling - Minimal */
        .hero-container {
            background: linear-gradient(135deg, rgba(124, 58, 237, 0.1) 0%, rgba(236, 72, 153, 0.1) 100%);
            backdrop-filter: blur(10px);
            padding: 2.5rem 2rem;
            border-radius: 24px;
            margin-bottom: 2rem;
            border: 1px solid rgba(124, 58, 237, 0.2);
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.4);
        }
        
        .hero-title {
            color: #e2e8f0;
            font-size: 3rem;
            font-weight: 700;
            margin-bottom: 0.5rem;
            text-align: center;
            letter-spacing: -0.5px;
        }
        
        .hero-subtitle {
            color: rgba(226, 232, 240, 0.7);
            font-size: 1.1rem;
            text-align: center;
            font-weight: 300;
        }
        
        /* Section headers - Minimal */
        h2 {
            color: #e2e8f0;
            border-bottom: 2px solid rgba(124, 58, 237, 0.3);
            padding-bottom: 0.5rem;
            margin-top: 2rem;
            font-weight: 600;
            font-size: 1.5rem;
        }
        
        h3 {
            color: #cbd5e1;
            margin-top: 1.5rem;
            font-weight: 500;
        }
        
        /* ============================================
           SIDEBAR REDESIGN - Design System Tokens
           ============================================ */
        
        /* CSS Variables - Design Tokens */
        :root {
            --page-bg: #0B1220;
            --panel-bg: #0F1724;
            --card-surface: #0E2130;
            --chip-bg: #FF6B61;
            --chip-bg-hover: #FF8A75;
            --chip-text: #FFFFFF;
            --control-border: rgba(255, 255, 255, 0.06);
            --control-bg: #0B1522;
            --subtle-text: #B9C0CC;
            --focus-ring: #7C5CFF;
            --scrollbar-thumb: #262B35;
        }
        
        /* Hide Sidebar Completely */
        [data-testid="stSidebar"] {
            display: none !important;
        }
        
        /* Adjust main content to full width */
        .main .block-container {
            max-width: 100% !important;
            padding-left: 2rem !important;
            padding-right: 2rem !important;
            padding-bottom: 4rem !important;
        }
        
        /* Ensure proper scrolling */
        .main {
            overflow-y: auto;
            min-height: 100vh;
        }
        
        /* Make download section text more vibrant */
        .download-box h3,
        .download-box strong {
            color: #E6EEF7 !important;
        }
        
        .download-box .stCaption {
            color: #B9C0CC !important;
            opacity: 0.9;
        }
        
        /* Compact Filter Panel - Single Line */
        .filter-panel-compact {
            background: var(--card-surface);
            border-radius: 12px;
            padding: 16px 20px;
            margin: 1.5rem 0;
            box-shadow: 0 6px 20px rgba(4, 6, 10, 0.45);
            border: 1px solid var(--control-border);
        }
        
        /* Add spacing between filter columns */
        .filter-panel-compact [data-testid="column"] {
            padding-left: 8px;
            padding-right: 8px;
        }
        
        /* Compact Filter Label */
        .filter-label-compact {
            font-family: 'Inter', sans-serif;
            font-size: 11px;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            color: var(--subtle-text);
            margin-bottom: 8px;
            margin-top: 0;
            display: block;
            line-height: 1.4;
        }
        
        /* Compact Multi-Select Control */
        .stMultiSelect > div > div {
            background: var(--control-bg) !important;
            border: 1px solid var(--control-border) !important;
            border-radius: 8px !important;
            min-height: 40px !important;
            padding: 6px 8px !important;
            transition: all 140ms cubic-bezier(0.4, 0, 0.2, 1) !important;
            font-family: 'Inter', sans-serif;
            font-size: 12px !important;
            overflow-y: auto !important;
            max-height: 80px !important;
        }
        
        /* Allow chips to wrap properly */
        .stMultiSelect [data-baseweb="select"] > div {
            flex-wrap: wrap !important;
            gap: 4px !important;
        }
        
        .stMultiSelect > div > div:hover {
            border-color: rgba(124, 92, 255, 0.3) !important;
        }
        
        .stMultiSelect > div > div:focus-within {
            outline: 3px solid rgba(124, 92, 255, 0.3) !important;
            outline-offset: 2px;
            border-color: var(--focus-ring) !important;
        }
        
        /* Compact Selected Chips */
        .stMultiSelect [data-baseweb="tag"] {
            background: var(--chip-bg) !important;
            color: var(--chip-text) !important;
            border: none !important;
            border-radius: 6px !important;
            padding: 4px 8px !important;
            margin: 2px 3px !important;
            font-size: 11px !important;
            font-weight: 600 !important;
            font-family: 'Inter', sans-serif;
            max-width: 120px;
            overflow: hidden;
            text-overflow: ellipsis;
            white-space: nowrap;
            transition: all 140ms cubic-bezier(0.4, 0, 0.2, 1);
            display: inline-flex;
            align-items: center;
            animation: chipIn 140ms cubic-bezier(0.4, 0, 0.2, 1);
            line-height: 1.3;
            flex-shrink: 0;
        }
        
        @keyframes chipIn {
            from {
                opacity: 0;
                transform: scale(0.92);
            }
            to {
                opacity: 1;
                transform: scale(1);
            }
        }
        
        /* Compact Chip Close Button */
        .stMultiSelect [data-baseweb="tag"] [role="button"] {
            background: rgba(0, 0, 0, 0.16) !important;
            border-radius: 50% !important;
            width: 14px !important;
            height: 14px !important;
            margin-left: 4px !important;
            transition: all 140ms ease !important;
        }
        
        .stMultiSelect [data-baseweb="tag"] [role="button"]:hover {
            background: rgba(0, 0, 0, 0.24) !important;
        }
        
        /* Chip Hover State */
        .stMultiSelect [data-baseweb="tag"]:hover {
            background: var(--chip-bg-hover) !important;
        }
        
        /* Compact Multi-Select Input Text */
        .stMultiSelect input {
            color: #E6EEF7 !important;
            font-size: 12px !important;
            font-family: 'Inter', sans-serif;
            background: transparent !important;
            border: none !important;
            padding: 2px 4px !important;
        }
        
        .stMultiSelect input::placeholder {
            color: var(--subtle-text) !important;
            opacity: 0.6;
        }
        
        /* Dropdown Arrow Icon */
        .stMultiSelect [data-baseweb="select"] svg {
            width: 16px !important;
            height: 16px !important;
            color: var(--subtle-text) !important;
        }
        
        /* Dropdown Menu */
        [data-baseweb="popover"] {
            background: var(--card-surface) !important;
            border-radius: 10px !important;
            padding: 12px !important;
            max-height: 260px !important;
            overflow-y: auto !important;
            box-shadow: 0 8px 24px rgba(0, 0, 0, 0.4) !important;
            border: 1px solid var(--control-border) !important;
        }
        
        /* Custom Scrollbar */
        [data-baseweb="popover"]::-webkit-scrollbar {
            width: 6px;
        }
        
        [data-baseweb="popover"]::-webkit-scrollbar-track {
            background: transparent;
        }
        
        [data-baseweb="popover"]::-webkit-scrollbar-thumb {
            background: var(--scrollbar-thumb);
            border-radius: 8px;
        }
        
        [data-baseweb="popover"]::-webkit-scrollbar-thumb:hover {
            background: #2E3440;
        }
        
        /* Dropdown List Items */
        [data-baseweb="menu"] li {
            padding: 10px 12px !important;
            border-radius: 8px !important;
            margin: 2px 0 !important;
            transition: all 140ms ease !important;
            font-size: 14px !important;
            color: #E6EEF7 !important;
            font-family: 'Inter', sans-serif;
        }
        
        [data-baseweb="menu"] li:hover {
            background: #162033 !important;
        }
        
        [data-baseweb="menu"] li[aria-selected="true"] {
            background: rgba(124, 92, 255, 0.15) !important;
        }
        
        /* Compact Date Input */
        .stDateInput {
            margin-bottom: 0 !important;
        }
        
        .stDateInput > div > div {
            background: var(--control-bg) !important;
            border: 1px solid var(--control-border) !important;
            border-radius: 8px !important;
            padding: 6px 8px !important;
            transition: all 140ms cubic-bezier(0.4, 0, 0.2, 1) !important;
            min-height: 40px !important;
        }
        
        .stDateInput input {
            font-size: 12px !important;
            padding: 2px !important;
        }
        
        /* Add spacing between date inputs */
        .stDateInput + .stDateInput {
            margin-top: 4px;
        }
        
        .stDateInput > div > div:hover {
            border-color: rgba(124, 92, 255, 0.3) !important;
        }
        
        .stDateInput > div > div:focus-within {
            outline: 3px solid rgba(124, 92, 255, 0.3) !important;
            outline-offset: 2px;
            border-color: var(--focus-ring) !important;
        }
        
        .stDateInput input {
            color: #E6EEF7 !important;
            font-size: 14px !important;
            font-family: 'Inter', sans-serif;
        }
        
        /* Filter Labels */
        .filter-panel label {
            color: var(--subtle-text) !important;
            font-size: 12px !important;
            font-weight: 600 !important;
            text-transform: uppercase !important;
            letter-spacing: 0.5px !important;
            margin-bottom: 10px !important;
            font-family: 'Inter', sans-serif;
        }
        
        /* Filter Panel Text */
        .filter-panel p {
            color: var(--subtle-text) !important;
            font-size: 14px !important;
            font-family: 'Inter', sans-serif;
        }
        
        /* Filter Panel Headers */
        .filter-panel h2,
        .filter-panel h3 {
            color: #E6EEF7 !important;
            font-weight: 600 !important;
            font-size: 16px !important;
            margin-bottom: 20px !important;
            font-family: 'Inter', sans-serif;
        }
        
        /* Filter spacing */
        .filter-panel .stMultiSelect,
        .filter-panel .stDateInput {
            margin-bottom: 16px;
        }
        
        /* Minimal Buttons */
        .stButton > button {
            background: rgba(124, 58, 237, 0.1);
            color: #e2e8f0;
            border: 1px solid rgba(124, 58, 237, 0.3);
            border-radius: 10px;
            padding: 0.6rem 1.2rem;
            font-weight: 500;
            font-size: 0.9rem;
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            width: 100%;
            cursor: pointer;
        }
        
        .stButton > button:hover {
            background: rgba(124, 58, 237, 0.2);
            border-color: rgba(124, 58, 237, 0.5);
            transform: translateY(-2px);
            box-shadow: 0 4px 12px rgba(124, 58, 237, 0.3);
        }
        
        .stButton > button:active {
            transform: translateY(0);
        }
        
        /* Download buttons - Minimal */
        .stDownloadButton > button {
            background: rgba(124, 58, 237, 0.15);
            color: #e2e8f0;
            border: 1px solid rgba(124, 58, 237, 0.3);
            border-radius: 10px;
            padding: 0.6rem 1.2rem;
            font-weight: 500;
            font-size: 0.9rem;
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            width: 100%;
            cursor: pointer;
        }
        
        .stDownloadButton > button:hover {
            background: rgba(124, 58, 237, 0.25);
            border-color: rgba(124, 58, 237, 0.5);
            transform: translateY(-2px);
            box-shadow: 0 4px 12px rgba(124, 58, 237, 0.3);
        }
        
        /* File uploader - Minimal */
        .stFileUploader > div {
            background-color: rgba(30, 41, 59, 0.4);
            border: 2px dashed rgba(124, 58, 237, 0.3);
            border-radius: 16px;
            padding: 2rem;
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        }
        
        .stFileUploader > div:hover {
            border-color: rgba(124, 58, 237, 0.5);
            background-color: rgba(30, 41, 59, 0.6);
        }
        
        /* Expander - Minimal */
        .streamlit-expanderHeader {
            background-color: rgba(30, 41, 59, 0.4);
            color: #e2e8f0;
            border-radius: 12px;
            border: 1px solid rgba(124, 58, 237, 0.1);
            transition: all 0.3s ease;
        }
        
        .streamlit-expanderHeader:hover {
            background-color: rgba(30, 41, 59, 0.6);
            border-color: rgba(124, 58, 237, 0.3);
        }
        
        .streamlit-expanderContent {
            background-color: rgba(15, 23, 42, 0.5);
        }
        
        /* Metric styling */
        [data-testid="stMetricValue"] {
            color: #e2e8f0;
            font-weight: 600;
        }
        
        [data-testid="stMetricLabel"] {
            color: #94a3b8;
            font-size: 0.9rem;
        }
        
        /* Caption styling */
        .stCaption {
            color: #64748b;
            font-size: 0.85rem;
        }
        
        /* Text color adjustments */
        p, div, span {
            color: #e2e8f0;
        }
        
        /* DataFrame styling */
        .dataframe {
            background-color: rgba(30, 41, 59, 0.4);
        }
        
        /* Download boxes styling - Vibrant & Modern */
        .download-box {
            background: linear-gradient(135deg, rgba(124, 58, 237, 0.15) 0%, rgba(236, 72, 153, 0.15) 100%);
            backdrop-filter: blur(10px);
            padding: 24px;
            border-radius: 16px;
            border: 1px solid rgba(124, 58, 237, 0.3);
            margin: 1.5rem 0;
            transition: all 0.3s ease;
            box-shadow: 0 4px 16px rgba(124, 58, 237, 0.15);
        }
        
        .download-box:hover {
            border-color: rgba(124, 58, 237, 0.5);
            box-shadow: 0 8px 32px rgba(124, 58, 237, 0.3);
            transform: translateY(-2px);
        }
        
        .download-box-title {
            color: #E6EEF7;
            font-size: 1.4rem;
            font-weight: 700;
            margin-bottom: 1.5rem;
            text-align: left;
            font-family: 'Inter', sans-serif;
        }
        
        /* Ensure download buttons are always visible */
        .download-section {
            padding-bottom: 3rem;
            margin-bottom: 2rem;
        }
        
        /* Make download buttons more prominent */
        .stDownloadButton > button {
            background: linear-gradient(135deg, #7c3aed 0%, #ec4899 100%) !important;
            color: white !important;
            border: none !important;
            border-radius: 10px !important;
            padding: 0.75rem 1.5rem !important;
            font-weight: 600 !important;
            font-size: 0.95rem !important;
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
            box-shadow: 0 4px 12px rgba(124, 58, 237, 0.4) !important;
            width: 100% !important;
            cursor: pointer !important;
        }
        
        .stDownloadButton > button:hover {
            background: linear-gradient(135deg, #8b5cf6 0%, #f472b6 100%) !important;
            transform: translateY(-2px) !important;
            box-shadow: 0 6px 20px rgba(124, 58, 237, 0.6) !important;
        }
        
        .stDownloadButton > button:active {
            transform: translateY(0) !important;
        }
        
        /* Smooth animations */
        * {
            transition-timing-function: cubic-bezier(0.4, 0, 0.2, 1);
        }
        
        /* Chart containers - Minimal */
        .chart-container {
            background: rgba(30, 41, 59, 0.3);
            padding: 1rem;
            border-radius: 16px;
            border: 1px solid rgba(124, 58, 237, 0.1);
            margin-bottom: 1rem;
        }
    </style>
""", unsafe_allow_html=True)


@st.cache_data
def load_data(uploaded_file: Optional[Any] = None) -> pd.DataFrame:
    """
    Load data from uploaded file or default CSV file.
    
    Args:
        uploaded_file: Optional uploaded file object
        
    Returns:
        DataFrame with loaded data
    """
    if uploaded_file is not None:
        # Determine file type and read accordingly
        file_extension = uploaded_file.name.split('.')[-1].lower()
        
        if file_extension == 'csv':
            df = pd.read_csv(uploaded_file, encoding="ISO-8859-1")
        elif file_extension in ['xlsx', 'xls']:
            df = pd.read_excel(uploaded_file)
        elif file_extension == 'txt':
            df = pd.read_csv(uploaded_file, encoding="ISO-8859-1", sep='\t')
        else:
            df = pd.read_csv(uploaded_file, encoding="ISO-8859-1")
    else:
        # Load default file
        try:
            df = pd.read_csv("superstore_sample.csv", encoding="ISO-8859-1")
        except FileNotFoundError:
            st.error("Default file 'superstore_sample.csv' not found. Please upload a data file.")
            st.stop()
    
    return df


def filter_by_date(df: pd.DataFrame, start_date: datetime, end_date: datetime) -> pd.DataFrame:
    """
    Filter dataframe by date range.
    
    Args:
        df: Input dataframe
        start_date: Start date for filtering
        end_date: End date for filtering
        
    Returns:
        Filtered dataframe
    """
    if 'Order Date' not in df.columns:
        return df
    
    df['Order Date'] = pd.to_datetime(df['Order Date'], errors='coerce')
    mask = (df['Order Date'] >= start_date) & (df['Order Date'] <= end_date)
    return df[mask].copy()


def apply_sidebar_filters(df: pd.DataFrame, selected_regions: list, 
                          selected_states: list, selected_cities: list) -> pd.DataFrame:
    """
    Apply sidebar filters to dataframe.
    
    Args:
        df: Input dataframe
        selected_regions: List of selected regions
        selected_states: List of selected states
        selected_cities: List of selected cities
        
    Returns:
        Filtered dataframe
    """
    filtered_df = df.copy()
    
    if selected_regions:
        filtered_df = filtered_df[filtered_df['Region'].isin(selected_regions)]
    
    if selected_states:
        filtered_df = filtered_df[filtered_df['State'].isin(selected_states)]
    
    if selected_cities:
        filtered_df = filtered_df[filtered_df['City'].isin(selected_cities)]
    
    return filtered_df


def render_category_sales_bar(df: pd.DataFrame):
    """Render category-wise sales bar chart."""
    category_sales = df.groupby('Category')['Sales'].sum().reset_index()
    category_sales = category_sales.sort_values('Sales', ascending=True)
    
    fig = px.bar(
        category_sales,
        x='Sales',
        y='Category',
        orientation='h',
        title='Sales by Category',
        color='Sales',
        color_continuous_scale='Viridis',
        labels={'Sales': 'Total Sales ($)', 'Category': 'Category'}
    )
    
    fig.update_traces(
        texttemplate='$%{x:,.0f}',
        textposition='outside',
        hovertemplate='<b>%{y}</b><br>Sales: $%{x:,.2f}<extra></extra>'
    )
    
    fig.update_layout(
        plot_bgcolor='#1e293b',
        paper_bgcolor='#1e293b',
        font=dict(family="Arial", size=12, color='#e2e8f0'),
        height=400,
        showlegend=False,
        title_font=dict(color='#e2e8f0'),
        xaxis=dict(title='Total Sales ($)', gridcolor='#334155', color='#e2e8f0'),
        yaxis=dict(title='', gridcolor='#334155', color='#e2e8f0')
    )
    
    st.plotly_chart(fig, width='stretch')


def render_region_sales_donut(df: pd.DataFrame):
    """Render region-wise sales donut chart."""
    region_sales = df.groupby('Region')['Sales'].sum().reset_index()
    
    fig = px.pie(
        region_sales,
        values='Sales',
        names='Region',
        hole=0.5,
        title='Sales Distribution by Region',
        color_discrete_sequence=px.colors.qualitative.Set3
    )
    
    fig.update_traces(
        textposition='inside',
        textinfo='percent+label',
        hovertemplate='<b>%{label}</b><br>Sales: $%{value:,.2f}<br>Percentage: %{percent}<extra></extra>'
    )
    
    fig.update_layout(
        plot_bgcolor='#1e293b',
        paper_bgcolor='#1e293b',
        font=dict(family="Arial", size=12, color='#e2e8f0'),
        height=400,
        showlegend=True,
        title_font=dict(color='#e2e8f0'),
        legend=dict(orientation="v", yanchor="middle", y=0.5, xanchor="left", x=1.05, font=dict(color='#e2e8f0'))
    )
    
    st.plotly_chart(fig, width='stretch')


def render_time_series(df: pd.DataFrame):
    """Render time-series line chart of monthly sales."""
    df['Order Date'] = pd.to_datetime(df['Order Date'], errors='coerce')
    df['Month-Year'] = df['Order Date'].dt.to_period('M').astype(str)
    
    monthly_sales = df.groupby('Month-Year')['Sales'].sum().reset_index()
    monthly_sales = monthly_sales.sort_values('Month-Year')
    
    fig = px.line(
        monthly_sales,
        x='Month-Year',
        y='Sales',
        title='Monthly Sales Trend',
        markers=True,
        line_shape='spline'
    )
    
    fig.update_traces(
        line=dict(width=3, color='#7c3aed'),
        marker=dict(size=8, color='#ec4899'),
        hovertemplate='<b>%{x}</b><br>Sales: $%{y:,.2f}<extra></extra>'
    )
    
    fig.update_layout(
        plot_bgcolor='#1e293b',
        paper_bgcolor='#1e293b',
        font=dict(family="Arial", size=12, color='#e2e8f0'),
        height=450,
        title_font=dict(color='#e2e8f0'),
        xaxis=dict(
            title='Month-Year',
            gridcolor='#334155',
            tickangle=-45,
            color='#e2e8f0'
        ),
        yaxis=dict(title='Total Sales ($)', gridcolor='#334155', color='#e2e8f0')
    )
    
    st.plotly_chart(fig, width='stretch')


def render_treemap(df: pd.DataFrame):
    """Render treemap with Region → Category → Sub-Category hierarchy."""
    treemap_data = df.groupby(['Region', 'Category', 'Sub-Category'])['Sales'].sum().reset_index()
    
    fig = px.treemap(
        treemap_data,
        path=[px.Constant("All Regions"), 'Region', 'Category', 'Sub-Category'],
        values='Sales',
        title='Sales Hierarchy: Region → Category → Sub-Category',
        color='Sales',
        color_continuous_scale='Blues',
        hover_data=['Sales']
    )
    
    fig.update_traces(
        hovertemplate='<b>%{label}</b><br>Sales: $%{value:,.2f}<extra></extra>'
    )
    
    fig.update_layout(
        plot_bgcolor='#1e293b',
        paper_bgcolor='#1e293b',
        font=dict(family="Arial", size=12, color='#e2e8f0'),
        height=500,
        title_font=dict(color='#e2e8f0')
    )
    
    st.plotly_chart(fig, width='stretch')


def render_segment_pie(df: pd.DataFrame):
    """Render segment-wise sales pie chart."""
    segment_sales = df.groupby('Segment')['Sales'].sum().reset_index()
    
    fig = px.pie(
        segment_sales,
        values='Sales',
        names='Segment',
        title='Sales by Customer Segment',
        color_discrete_sequence=['#7c3aed', '#ec4899', '#10b981', '#f59e0b']
    )
    
    fig.update_traces(
        textposition='inside',
        textinfo='percent+label',
        hovertemplate='<b>%{label}</b><br>Sales: $%{value:,.2f}<br>Percentage: %{percent}<extra></extra>'
    )
    
    fig.update_layout(
        plot_bgcolor='#1e293b',
        paper_bgcolor='#1e293b',
        font=dict(family="Arial", size=12, color='#e2e8f0'),
        height=400,
        showlegend=True,
        title_font=dict(color='#e2e8f0'),
        legend=dict(font=dict(color='#e2e8f0'))
    )
    
    st.plotly_chart(fig, width='stretch')


def render_category_pie(df: pd.DataFrame):
    """Render category-wise sales pie chart."""
    category_sales = df.groupby('Category')['Sales'].sum().reset_index()
    
    fig = px.pie(
        category_sales,
        values='Sales',
        names='Category',
        title='Sales Distribution by Category',
        color_discrete_sequence=['#8b5cf6', '#ec4899', '#06b6d4', '#f59e0b']
    )
    
    fig.update_traces(
        textposition='inside',
        textinfo='percent+label',
        hovertemplate='<b>%{label}</b><br>Sales: $%{value:,.2f}<br>Percentage: %{percent}<extra></extra>'
    )
    
    fig.update_layout(
        plot_bgcolor='#1e293b',
        paper_bgcolor='#1e293b',
        font=dict(family="Arial", size=12, color='#e2e8f0'),
        height=400,
        showlegend=True,
        title_font=dict(color='#e2e8f0'),
        legend=dict(font=dict(color='#e2e8f0'))
    )
    
    st.plotly_chart(fig, width='stretch')


def render_scatter_sales_profit(df: pd.DataFrame):
    """Render scatter plot: Sales vs Profit with Quantity as size."""
    fig = px.scatter(
        df,
        x='Sales',
        y='Profit',
        size='Quantity',
        color='Category',
        title='Sales vs Profit Analysis',
        labels={'Sales': 'Sales ($)', 'Profit': 'Profit ($)', 'Quantity': 'Quantity'},
        hover_data=['State', 'City'],
        color_discrete_sequence=['#7c3aed', '#ec4899', '#10b981', '#f59e0b', '#06b6d4']
    )
    
    fig.update_layout(
        plot_bgcolor='#1e293b',
        paper_bgcolor='#1e293b',
        font=dict(family="Arial", size=12, color='#e2e8f0'),
        height=500,
        title_font=dict(color='#e2e8f0'),
        xaxis=dict(title='Sales ($)', gridcolor='#334155', color='#e2e8f0'),
        yaxis=dict(title='Profit ($)', gridcolor='#334155', color='#e2e8f0'),
        legend=dict(font=dict(color='#e2e8f0'))
    )
    
    st.plotly_chart(fig, width='stretch')


def main():
    """Main function to run the dashboard."""
    
    # Hero section
    st.markdown("""
        <div class="hero-container">
            <div class="hero-title">🛒 RetailX Analytics Hub</div>
            <div class="hero-subtitle">Interactive sales intelligence for modern retail teams</div>
        </div>
    """, unsafe_allow_html=True)
    
    st.caption("Upload your sales data or use the default dataset to explore insights, trends, and performance metrics.")
    
    # Data loading section
    st.markdown("### 📊 Data Source")
    
    uploaded_file = st.file_uploader(
        "Upload your sales data file",
        type=['csv', 'txt', 'xlsx', 'xls'],
        help="Supported formats: CSV, TXT, XLSX, XLS"
    )
    
    # Load data
    df = load_data(uploaded_file)
    
    if df.empty:
        st.warning("The uploaded file appears to be empty.")
        st.stop()
    
    # Minimal refresh button
    col_refresh1, col_refresh2, col_refresh3 = st.columns([2, 1, 2])
    with col_refresh2:
        if st.button("🔄 Refresh", width='stretch'):
            st.rerun()
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Compact Filter Panel - Single Line Layout
    st.markdown("""
        <div class="filter-panel-compact">
    """, unsafe_allow_html=True)
    
    # All filters in one row with proper spacing
    filter_col1, filter_col2, filter_col3, filter_col4 = st.columns([1.2, 1, 1, 1], gap="medium")
    
    # Date range filter - Compact
    if 'Order Date' in df.columns:
        df['Order Date'] = pd.to_datetime(df['Order Date'], errors='coerce')
        min_date = df['Order Date'].min().date()
        max_date = df['Order Date'].max().date()
        
        with filter_col1:
            st.markdown("""
                <label class="filter-label-compact">Date Range</label>
            """, unsafe_allow_html=True)
            
            col_date1, col_date2 = st.columns(2, gap="small")
            with col_date1:
                start_date = st.date_input(
                    "From",
                    value=min_date,
                    min_value=min_date,
                    max_value=max_date,
                    key="start_date",
                    label_visibility="collapsed"
                )
            with col_date2:
                end_date = st.date_input(
                    "To",
                    value=max_date,
                    min_value=min_date,
                    max_value=max_date,
                    key="end_date",
                    label_visibility="collapsed"
                )
            
            if start_date > end_date:
                st.error("⚠️ Invalid")
                st.stop()
            
            df = filter_by_date(df, pd.Timestamp(start_date), pd.Timestamp(end_date))
    else:
        start_date = None
        end_date = None
    
    # Region filter - Compact
    if 'Region' in df.columns:
        all_regions = sorted(df['Region'].unique().tolist())
        with filter_col2:
            st.markdown("""
                <label class="filter-label-compact">Region</label>
            """, unsafe_allow_html=True)
            st.markdown("<div style='margin-bottom: 4px;'></div>", unsafe_allow_html=True)
            selected_regions = st.multiselect(
                "Select regions",
                options=all_regions,
                default=all_regions,
                label_visibility="collapsed",
                key="regions"
            )
    else:
        selected_regions = []
    
    # State filter - Compact
    if 'State' in df.columns:
        if selected_regions:
            available_states = sorted(df[df['Region'].isin(selected_regions)]['State'].unique().tolist())
        else:
            available_states = sorted(df['State'].unique().tolist())
        
        with filter_col3:
            st.markdown("""
                <label class="filter-label-compact">State</label>
            """, unsafe_allow_html=True)
            st.markdown("<div style='margin-bottom: 4px;'></div>", unsafe_allow_html=True)
            selected_states = st.multiselect(
                "Select states",
                options=available_states,
                default=available_states,
                label_visibility="collapsed",
                key="states"
            )
    else:
        selected_states = []
    
    # City filter - Compact
    if 'City' in df.columns:
        filtered_for_city = df.copy()
        if selected_regions:
            filtered_for_city = filtered_for_city[filtered_for_city['Region'].isin(selected_regions)]
        if selected_states:
            filtered_for_city = filtered_for_city[filtered_for_city['State'].isin(selected_states)]
        
        available_cities = sorted(filtered_for_city['City'].unique().tolist())
        with filter_col4:
            st.markdown("""
                <label class="filter-label-compact">City</label>
            """, unsafe_allow_html=True)
            st.markdown("<div style='margin-bottom: 4px;'></div>", unsafe_allow_html=True)
            selected_cities = st.multiselect(
                "Select cities",
                options=available_cities,
                default=available_cities,
                label_visibility="collapsed",
                key="cities"
            )
    else:
        selected_cities = []
    
    # Apply all filters
    filtered_df = apply_sidebar_filters(df, selected_regions, selected_states, selected_cities)
    
    if filtered_df.empty:
        st.warning("No data matches the selected filters. Please adjust your filter criteria.")
        st.stop()
    
    st.markdown("</div>", unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)
    
    # KPIs section
    st.markdown("### 📈 Key Performance Indicators")
    
    kpi_col1, kpi_col2, kpi_col3, kpi_col4 = st.columns(4)
    
    with kpi_col1:
        total_sales = filtered_df['Sales'].sum() if 'Sales' in filtered_df.columns else 0
        st.metric(
            "Total Sales",
            f"${total_sales:,.2f}",
            delta=None
        )
    
    with kpi_col2:
        total_profit = filtered_df['Profit'].sum() if 'Profit' in filtered_df.columns else 0
        profit_margin = (total_profit / total_sales * 100) if total_sales > 0 else 0
        st.metric(
            "Total Profit",
            f"${total_profit:,.2f}",
            delta=f"{profit_margin:.1f}% margin"
        )
    
    with kpi_col3:
        total_quantity = filtered_df['Quantity'].sum() if 'Quantity' in filtered_df.columns else 0
        st.metric(
            "Total Quantity",
            f"{total_quantity:,}",
            delta=None
        )
    
    with kpi_col4:
        num_orders = len(filtered_df) if 'Order ID' in filtered_df.columns else len(filtered_df)
        st.metric(
            "Number of Orders",
            f"{num_orders:,}",
            delta=None
        )
    
    # Main charts section
    st.markdown("### 📊 Sales Analysis")
    
    chart_col1, chart_col2 = st.columns(2)
    
    with chart_col1:
        if 'Category' in filtered_df.columns and 'Sales' in filtered_df.columns:
            render_category_sales_bar(filtered_df)
    
    with chart_col2:
        if 'Region' in filtered_df.columns and 'Sales' in filtered_df.columns:
            render_region_sales_donut(filtered_df)
    
    # Time series chart
    st.markdown("### 📈 Sales Trends")
    if 'Order Date' in filtered_df.columns and 'Sales' in filtered_df.columns:
        render_time_series(filtered_df)
    
    # Treemap
    st.markdown("### 🗺️ Sales Hierarchy")
    if all(col in filtered_df.columns for col in ['Region', 'Category', 'Sub-Category', 'Sales']):
        render_treemap(filtered_df)
    
    # Segment and Category pie charts
    st.markdown("### 🥧 Distribution Analysis")
    
    pie_col1, pie_col2 = st.columns(2)
    
    with pie_col1:
        if 'Segment' in filtered_df.columns and 'Sales' in filtered_df.columns:
            render_segment_pie(filtered_df)
    
    with pie_col2:
        if 'Category' in filtered_df.columns and 'Sales' in filtered_df.columns:
            render_category_pie(filtered_df)
    
    # Scatter plot
    st.markdown("### 💹 Sales vs Profit Analysis")
    if all(col in filtered_df.columns for col in ['Sales', 'Profit', 'Quantity', 'Category']):
        render_scatter_sales_profit(filtered_df)
    
    # Tables section
    st.markdown("### 📋 Detailed Tables")
    
    # Category summary table
    if 'Category' in filtered_df.columns and 'Sales' in filtered_df.columns:
        with st.expander("📊 Category Summary Table", expanded=False):
            category_summary = filtered_df.groupby('Category')['Sales'].sum().reset_index()
            category_summary = category_summary.sort_values('Sales', ascending=False)
            category_summary.columns = ['Category', 'Total Sales']
            
            # Apply gradient on numeric values, then format for display
            styled_table = category_summary.style.background_gradient(
                subset=['Total Sales'], 
                cmap='YlGnBu'
            ).format({'Total Sales': '${:,.2f}'})
            st.dataframe(styled_table, width='stretch', hide_index=True)
            
    
    # Region summary table
    if 'Region' in filtered_df.columns and 'Sales' in filtered_df.columns:
        with st.expander("🌍 Region Summary Table", expanded=False):
            region_summary = filtered_df.groupby('Region')['Sales'].sum().reset_index()
            region_summary = region_summary.sort_values('Sales', ascending=False)
            region_summary.columns = ['Region', 'Total Sales']
            
            # Apply gradient on numeric values, then format for display
            styled_table = region_summary.style.background_gradient(
                subset=['Total Sales'], 
                cmap='YlOrRd'
            ).format({'Total Sales': '${:,.2f}'})
            st.dataframe(styled_table, width='stretch', hide_index=True)
            
    
    # Time-series table
    if 'Order Date' in filtered_df.columns and 'Sales' in filtered_df.columns:
        with st.expander("📅 Monthly Sales Table", expanded=False):
            filtered_df_copy = filtered_df.copy()
            filtered_df_copy['Order Date'] = pd.to_datetime(filtered_df_copy['Order Date'], errors='coerce')
            filtered_df_copy['Month-Year'] = filtered_df_copy['Order Date'].dt.to_period('M').astype(str)
            monthly_summary = filtered_df_copy.groupby('Month-Year')['Sales'].sum().reset_index()
            monthly_summary = monthly_summary.sort_values('Month-Year')
            monthly_summary.columns = ['Month-Year', 'Total Sales']
            
            # Apply gradient on numeric values, then format for display
            styled_table = monthly_summary.style.background_gradient(
                subset=['Total Sales'], 
                cmap='PuBuGn'
            ).format({'Total Sales': '${:,.2f}'})
            st.dataframe(styled_table, width='stretch', hide_index=True)
            
    
    # Pivot table
    if all(col in filtered_df.columns for col in ['Order Date', 'Sub-Category', 'Sales']):
        with st.expander("📊 Month-wise Sub-Category Sales Pivot Table", expanded=False):
            filtered_df['Order Date'] = pd.to_datetime(filtered_df['Order Date'], errors='coerce')
            filtered_df['Month-Year'] = filtered_df['Order Date'].dt.to_period('M').astype(str)
            
            pivot_table = pd.pivot_table(
                filtered_df,
                values='Sales',
                index='Sub-Category',
                columns='Month-Year',
                aggfunc='sum',
                fill_value=0
            )
            
            # Format pivot table
            pivot_table_formatted = pivot_table.applymap(lambda x: f"${x:,.2f}")
            st.dataframe(pivot_table_formatted, width='stretch')
            
            st.caption("This pivot table shows sales by Sub-Category across different months.")
    
    # Download Section - Enhanced & Vibrant
    st.markdown("### 📥 Download Data")
    
    # Box 1: Download Filtered Data
    st.markdown("""
        <div class="download-box download-section">
            <div class="download-box-title">📊 Download Filtered Dataset</div>
    """, unsafe_allow_html=True)
    
    col_download1, col_download2, col_download3 = st.columns([2, 1, 1], gap="medium")
    
    with col_download1:
        st.markdown("**📋 Export your filtered data**")
        st.caption("Download the complete filtered dataset based on your current filter selections. Includes all columns and rows matching your filters.")
    
    with col_download2:
        csv_filtered = filtered_df.to_csv(index=False)
        st.download_button(
            label="⬇️ Download CSV",
            data=csv_filtered,
            file_name="filtered_sales_data.csv",
            mime="text/csv",
            width='stretch',
            key="download_filtered_csv"
        )
    
    with col_download3:
        # Excel download option
        output = BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            filtered_df.to_excel(writer, index=False, sheet_name='Filtered Data')
        excel_data = output.getvalue()
        st.download_button(
            label="⬇️ Download Excel",
            data=excel_data,
            file_name="filtered_sales_data.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            width='stretch',
            key="download_filtered_excel"
        )
    
    st.markdown("</div>", unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Box 2: Download All Summary Parts
    st.markdown("""
        <div class="download-box download-section">
            <div class="download-box-title">📈 Download All Summary Reports</div>
    """, unsafe_allow_html=True)
    
    st.markdown("**📊 Export all summary tables and reports**")
    st.caption("Download individual summary tables including Category, Region, Monthly Sales, and Pivot Table reports. Each button downloads a separate CSV file.")
    
    # Prepare all summary data
    download_col1, download_col2, download_col3, download_col4 = st.columns(4, gap="medium")
    
    with download_col1:
        if 'Category' in filtered_df.columns and 'Sales' in filtered_df.columns:
            category_summary = filtered_df.groupby('Category')['Sales'].sum().reset_index()
            category_summary = category_summary.sort_values('Sales', ascending=False)
            csv_category = category_summary.to_csv(index=False)
            st.download_button(
                label="📊 Category Summary",
                data=csv_category,
                file_name="category_summary.csv",
                mime="text/csv",
                width='stretch',
                key="download_category"
            )
    
    with download_col2:
        if 'Region' in filtered_df.columns and 'Sales' in filtered_df.columns:
            region_summary = filtered_df.groupby('Region')['Sales'].sum().reset_index()
            region_summary = region_summary.sort_values('Sales', ascending=False)
            csv_region = region_summary.to_csv(index=False)
            st.download_button(
                label="🌍 Region Summary",
                data=csv_region,
                file_name="region_summary.csv",
                mime="text/csv",
                width='stretch',
                key="download_region"
            )
    
    with download_col3:
        if 'Order Date' in filtered_df.columns and 'Sales' in filtered_df.columns:
            filtered_df_copy = filtered_df.copy()
            filtered_df_copy['Order Date'] = pd.to_datetime(filtered_df_copy['Order Date'], errors='coerce')
            filtered_df_copy['Month-Year'] = filtered_df_copy['Order Date'].dt.to_period('M').astype(str)
            monthly_summary = filtered_df_copy.groupby('Month-Year')['Sales'].sum().reset_index()
            monthly_summary = monthly_summary.sort_values('Month-Year')
            csv_monthly = monthly_summary.to_csv(index=False)
            st.download_button(
                label="📅 Monthly Sales",
                data=csv_monthly,
                file_name="monthly_sales.csv",
                mime="text/csv",
                width='stretch',
                key="download_monthly"
            )
    
    with download_col4:
        if all(col in filtered_df.columns for col in ['Order Date', 'Sub-Category', 'Sales']):
            filtered_df_copy2 = filtered_df.copy()
            filtered_df_copy2['Order Date'] = pd.to_datetime(filtered_df_copy2['Order Date'], errors='coerce')
            filtered_df_copy2['Month-Year'] = filtered_df_copy2['Order Date'].dt.to_period('M').astype(str)
            pivot_table = pd.pivot_table(
                filtered_df_copy2,
                values='Sales',
                index='Sub-Category',
                columns='Month-Year',
                aggfunc='sum',
                fill_value=0
            )
            csv_pivot = pivot_table.to_csv()
            st.download_button(
                label="📊 Pivot Table",
                data=csv_pivot,
                file_name="pivot_table.csv",
                mime="text/csv",
                width='stretch',
                key="download_pivot"
            )
    
    st.markdown("</div>", unsafe_allow_html=True)
    
    # Download All button - Prepare ZIP file
    st.markdown("<br>", unsafe_allow_html=True)
    col_all1, col_all2, col_all3 = st.columns([1, 2, 1], gap="medium")
    with col_all2:
        # Prepare ZIP file
        zip_buffer = BytesIO()
        with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
            # Add filtered data
            zip_file.writestr("filtered_sales_data.csv", filtered_df.to_csv(index=False))
            
            # Add category summary
            if 'Category' in filtered_df.columns and 'Sales' in filtered_df.columns:
                category_summary = filtered_df.groupby('Category')['Sales'].sum().reset_index()
                category_summary = category_summary.sort_values('Sales', ascending=False)
                zip_file.writestr("category_summary.csv", category_summary.to_csv(index=False))
            
            # Add region summary
            if 'Region' in filtered_df.columns and 'Sales' in filtered_df.columns:
                region_summary = filtered_df.groupby('Region')['Sales'].sum().reset_index()
                region_summary = region_summary.sort_values('Sales', ascending=False)
                zip_file.writestr("region_summary.csv", region_summary.to_csv(index=False))
            
            # Add monthly summary
            if 'Order Date' in filtered_df.columns and 'Sales' in filtered_df.columns:
                filtered_df_copy = filtered_df.copy()
                filtered_df_copy['Order Date'] = pd.to_datetime(filtered_df_copy['Order Date'], errors='coerce')
                filtered_df_copy['Month-Year'] = filtered_df_copy['Order Date'].dt.to_period('M').astype(str)
                monthly_summary = filtered_df_copy.groupby('Month-Year')['Sales'].sum().reset_index()
                monthly_summary = monthly_summary.sort_values('Month-Year')
                zip_file.writestr("monthly_sales.csv", monthly_summary.to_csv(index=False))
        
            # Add pivot table
            if all(col in filtered_df.columns for col in ['Order Date', 'Sub-Category', 'Sales']):
                filtered_df_copy2 = filtered_df.copy()
                filtered_df_copy2['Order Date'] = pd.to_datetime(filtered_df_copy2['Order Date'], errors='coerce')
                filtered_df_copy2['Month-Year'] = filtered_df_copy2['Order Date'].dt.to_period('M').astype(str)
                pivot_table = pd.pivot_table(
                    filtered_df_copy2,
                    values='Sales',
                    index='Sub-Category',
                    columns='Month-Year',
                    aggfunc='sum',
                    fill_value=0
                )
                zip_file.writestr("pivot_table.csv", pivot_table.to_csv())
        
        zip_buffer.seek(0)
        st.download_button(
            label="📦 Download All Reports as ZIP",
            data=zip_buffer.getvalue(),
            file_name="all_reports.zip",
            mime="application/zip",
            width='stretch',
            key="download_all_zip"
        )
    
    # View Filtered Data Section
    with st.expander("👁️ View Filtered Data", expanded=False):
        st.markdown(f"**Showing first 500 rows of {len(filtered_df):,} filtered records**")
        
        display_df = filtered_df.head(500)
        
        # Format numeric columns for better display
        if 'Sales' in display_df.columns:
            display_df['Sales'] = display_df['Sales'].apply(lambda x: f"${x:,.2f}" if pd.notna(x) else x)
        if 'Profit' in display_df.columns:
            display_df['Profit'] = display_df['Profit'].apply(lambda x: f"${x:,.2f}" if pd.notna(x) else x)
        
        st.dataframe(display_df, width='stretch', height=400)
    
    # Add bottom padding to ensure buttons are always visible
    st.markdown("""
        <div style='height: 4rem;'></div>
    """, unsafe_allow_html=True)
    


if __name__ == "__main__":
    main()

