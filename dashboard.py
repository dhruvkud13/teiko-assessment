#!/usr/bin/env python3
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import sqlite3
import os


st.set_page_config(page_title="Clinical Trial Analysis Dashboard", layout="wide")

st.title("Clinical Trial Data Analysis Dashboard")
st.markdown("Analysis of immune cell populations in cancer patients receiving immunotherapy")

@st.cache_data
def load_part2_data():
    return pd.read_csv('part2_data_overview.csv')

@st.cache_data
def load_part3_data():
    return pd.read_csv('part3_statistical_results.csv')

@st.cache_data
def load_part4_data():
    with open('part4_results.txt', 'r') as f:
        return f.read()

@st.cache_data
def get_statistical_data():
    conn = sqlite3.connect('clinical_trial.db')
    query = """
        SELECT
            sub.response,
            s.sample_name,
            cc.population_type,
            cc.count,
            SUM(cc.count) OVER (PARTITION BY s.sample_id) as total_count
        FROM subjects sub
        JOIN samples s ON sub.subject_id = s.subject_id
        JOIN cell_counts cc ON s.sample_id = cc.sample_id
        WHERE sub.condition = 'melanoma'
          AND sub.treatment = 'miraclib'
          AND s.sample_type = 'PBMC'
    """
    df = pd.read_sql_query(query, conn)
    conn.close()
    df['relative_frequency'] = (df['count'] / df['total_count']) * 100
    return df


if not os.path.exists('part2_data_overview.csv'):
    st.error("Analysis files not found. Please run 'make pipeline' first.")
    st.stop()


tab1, tab2, tab3, tab4 = st.tabs(["Overview", "Part 2: Data Overview", "Part 3: Statistical Analysis", "Part 4: Subset Analysis"])

with tab1:
    st.header("Project Overview")
    st.markdown("""
    Analysis of clinical trial data for drug candidates (miraclib and phauximab)
    and their effects on immune cell populations in cancer patients.

    **Data:**
    - Cell populations: B cells, CD4 T cells, CD8 T cells, NK cells, Monocytes
    - Conditions: Melanoma, Carcinoma, Healthy
    - Treatments: Miraclib, Phauximab, None
    - Time points: Day 0, 7, 14
    """)

    conn = sqlite3.connect('clinical_trial.db')
    cursor = conn.cursor()

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        cursor.execute("SELECT COUNT(*) FROM projects")
        st.metric("Projects", cursor.fetchone()[0])
    with col2:
        cursor.execute("SELECT COUNT(*) FROM subjects")
        st.metric("Subjects", cursor.fetchone()[0])
    with col3:
        cursor.execute("SELECT COUNT(*) FROM samples")
        st.metric("Samples", cursor.fetchone()[0])
    with col4:
        cursor.execute("SELECT COUNT(*) FROM cell_counts")
        st.metric("Cell Count Records", cursor.fetchone()[0])

    conn.close()

with tab2:
    st.header("Part 2: Data Overview")
    st.caption("Each sample's cell populations shown as percentage of total cells")

    df_part2 = load_part2_data()

    st.subheader("Sample Explorer")
    selected_sample = st.selectbox("Select a sample to view:", df_part2['sample'].unique()[:100])

    sample_data = df_part2[df_part2['sample'] == selected_sample]

    col1, col2 = st.columns([1, 2])

    with col1:
        st.dataframe(sample_data, hide_index=True)

    with col2:
        fig = px.pie(sample_data, values='percentage', names='population',
                     title=f'Cell Population Distribution - {selected_sample}')
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Data Sample")
    st.dataframe(df_part2.head(20), hide_index=True)

with tab3:
    st.header("Part 3: Statistical Analysis")
    st.caption("Comparing responders vs non-responders in melanoma patients on miraclib")

    df_stat = get_statistical_data()

    fig = px.box(df_stat, x='population_type', y='relative_frequency',
                 color='response',
                 labels={'population_type': 'Cell Population',
                         'relative_frequency': 'Relative Frequency (%)',
                         'response': 'Response'},
                 title='Cell Population Relative Frequencies: Responders vs Non-Responders',
                 color_discrete_map={'yes': '#2ecc71', 'no': '#e74c3c'})

    fig.update_layout(height=500)
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("T-test Results")
    st.caption("Rows highlighted in green indicate statistically significant differences (p < 0.05)")

    df_part3 = load_part3_data()

    def highlight_significant(row):
        if row['significant'] == 'Yes':
            return ['background-color: #90EE90'] * len(row)
        return [''] * len(row)

    styled_df = df_part3.style.apply(highlight_significant, axis=1).format({
        'responders_mean': '{:.2f}',
        'responders_std': '{:.2f}',
        'non_responders_mean': '{:.2f}',
        'non_responders_std': '{:.2f}',
        't_statistic': '{:.4f}',
        'p_value': '{:.6f}'
    })

    st.dataframe(styled_df, hide_index=True)

with tab4:
    st.header("Part 4: Subset Analysis")
    st.caption("Focused on melanoma patients treated with miraclib at baseline")

    part4_text = load_part4_data()
    st.text(part4_text)

    conn = sqlite3.connect('clinical_trial.db')
    query = """
        SELECT
            sub.subject_name,
            sub.sex,
            sub.response,
            s.sample_name,
            cc.population_type,
            cc.count
        FROM subjects sub
        JOIN samples s ON sub.subject_id = s.subject_id
        JOIN cell_counts cc ON s.sample_id = cc.sample_id
        WHERE sub.condition = 'melanoma'
          AND sub.treatment = 'miraclib'
          AND s.sample_type = 'PBMC'
          AND s.time_from_treatment_start = 0
    """
    df_subset = pd.read_sql_query(query, conn)
    conn.close()

    pivot_df = df_subset.pivot_table(
        index=['subject_name', 'sex', 'response'],
        columns='population_type',
        values='count',
        aggfunc='first'
    ).reset_index()

    st.subheader("Subject Data")
    st.dataframe(pivot_df.head(20), hide_index=True)

    col1, col2 = st.columns(2)

    with col1:
        fig1 = px.histogram(df_subset.drop_duplicates(subset=['subject_name', 'response']),
                           x='response',
                           title='Distribution of Responders vs Non-Responders',
                           color='response',
                           color_discrete_map={'yes': '#2ecc71', 'no': '#e74c3c'})
        st.plotly_chart(fig1, use_container_width=True)

    with col2:
        fig2 = px.histogram(df_subset.drop_duplicates(subset=['subject_name', 'sex']),
                           x='sex',
                           title='Distribution by Sex',
                           color='sex')
        st.plotly_chart(fig2, use_container_width=True)


st.sidebar.title("About")
st.sidebar.info("""
Clinical trial data analysis dashboard

Database: SQLite
Tools: Python, Pandas, SciPy, Streamlit, Plotly
""")
