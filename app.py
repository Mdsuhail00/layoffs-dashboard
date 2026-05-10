import pandas as pd
import plotly.express as px
import streamlit as st

# ── Load and clean data ──────────────────────────────────────────
df = pd.read_csv("layoffs.csv")
df['date'] = pd.to_datetime(df['date'])
df.replace("NULL", pd.NA, inplace=True)
df.dropna(subset=['total_laid_off'], inplace=True)
df.dropna(subset=['date'], inplace=True)
df['total_laid_off'] = df['total_laid_off'].astype(int)
df['year'] = df['date'].dt.year.astype(int)
df['month'] = df['date'].dt.month.astype(int)

# ── Page config ──────────────────────────────────────────────────
st.set_page_config(
    page_title="Global Layoffs Dashboard",
    page_icon="📉",
    layout="wide"
)

# ── Title ────────────────────────────────────────────────────────
st.title("📉 Global Layoffs Dashboard")
st.markdown("Analysis of tech and startup layoffs around the world")
st.divider()

# ── Sidebar Filters ──────────────────────────────────────────────
st.sidebar.header("🔍 Filters")

# Country filter
all_countries = sorted(df['country'].dropna().unique())
selected_country = st.sidebar.multiselect(
    "Select Country",
    options=all_countries,
    default=[]
)

# Industry filter
all_industries = sorted(df['industry'].dropna().unique())
selected_industry = st.sidebar.multiselect(
    "Select Industry",
    options=all_industries,
    default=[]
)

# Year filter
all_years = sorted(df['year'].unique())
selected_year = st.sidebar.multiselect(
    "Select Year",
    options=all_years,
    default=[]
)

# ── Apply Filters ────────────────────────────────────────────────
filtered_df = df.copy()

if selected_country:
    filtered_df = filtered_df[filtered_df['country'].isin(selected_country)]

if selected_industry:
    filtered_df = filtered_df[filtered_df['industry'].isin(selected_industry)]

if selected_year:
    filtered_df = filtered_df[filtered_df['year'].isin(selected_year)]

# ── KPI Cards ────────────────────────────────────────────────────
st.subheader("📊 Key Metrics")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Total Layoffs", f"{filtered_df['total_laid_off'].sum():,}")

with col2:
    st.metric("Companies Affected", filtered_df['company'].nunique())

with col3:
    top_country = filtered_df.groupby('country')['total_laid_off'].sum().idxmax()
    st.metric("Hardest Hit Country", top_country)

with col4:
    top_industry = filtered_df.groupby('industry')['total_laid_off'].sum().idxmax()
    st.metric("Hardest Hit Industry", top_industry)

st.divider()
import plotly.express as px

st.divider()

# ── Chart 1 - Top 10 Companies by Layoffs ───────────────────────
st.subheader("🏢 Top 10 Companies by Layoffs")

top_companies = (
    filtered_df.groupby('company')['total_laid_off']
    .sum()
    .sort_values(ascending=False)
    .head(10)
    .reset_index()
)

fig1 = px.bar(
    top_companies,
    x='company',
    y='total_laid_off',
    color='total_laid_off',
    color_continuous_scale='Reds',
    labels={'total_laid_off': 'Total Laid Off', 'company': 'Company'},
    title='Top 10 Companies with Most Layoffs'
)
st.plotly_chart(fig1, use_container_width=True)

st.divider()

# ── Chart 2 - Layoff Trend Over Time ────────────────────────────
st.subheader("📈 Layoff Trend Over Time")

trend = (
    filtered_df.groupby('date')['total_laid_off']
    .sum()
    .reset_index()
)

fig2 = px.line(
    trend,
    x='date',
    y='total_laid_off',
    labels={'total_laid_off': 'Total Laid Off', 'date': 'Date'},
    title='Layoff Trend Over Time'
)
fig2.update_traces(line_color='#ff4b4b')
st.plotly_chart(fig2, use_container_width=True)

st.divider()

# ── Chart 3 - Layoffs by Industry ───────────────────────────────
st.subheader("🏭 Layoffs by Industry")

industry_data = (
    filtered_df.groupby('industry')['total_laid_off']
    .sum()
    .sort_values(ascending=False)
    .reset_index()
)

fig3 = px.pie(
    industry_data,
    names='industry',
    values='total_laid_off',
    title='Layoffs Distribution by Industry',
    color_discrete_sequence=px.colors.sequential.RdBu
)
st.plotly_chart(fig3, use_container_width=True)

st.divider()

# ── Chart 4 - Layoffs by Country ────────────────────────────────
st.subheader("🌍 Layoffs by Country (Top 10)")

top_countries = (
    filtered_df.groupby('country')['total_laid_off']
    .sum()
    .sort_values(ascending=False)
    .head(10)
    .reset_index()
)

fig4 = px.bar(
    top_countries,
    x='total_laid_off',
    y='country',
    orientation='h',
    color='total_laid_off',
    color_continuous_scale='Blues',
    labels={'total_laid_off': 'Total Laid Off', 'country': 'Country'},
    title='Top 10 Countries by Layoffs'
)
st.plotly_chart(fig4, use_container_width=True)
# ── Data Table ───────────────────────────────────────────────────
st.subheader("📋 Raw Data")
st.dataframe(filtered_df, use_container_width=True)