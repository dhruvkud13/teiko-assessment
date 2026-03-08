#!/usr/bin/env python3
import sqlite3
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
import os


def get_database_connection():
    return sqlite3.connect('clinical_trial.db')


def part2_data_overview():
    conn = get_database_connection()

    query = """
        SELECT
            s.sample_name as sample,
            cc.population_type as population,
            cc.count as count
        FROM samples s
        JOIN cell_counts cc ON s.sample_id = cc.sample_id
        ORDER BY s.sample_name, cc.population_type
    """

    df = pd.read_sql_query(query, conn)
    conn.close()

    total_counts = df.groupby('sample')['count'].sum().reset_index()
    total_counts.columns = ['sample', 'total_count']

    df = df.merge(total_counts, on='sample')

    df['percentage'] = (df['count'] / df['total_count']) * 100

    output_df = df[['sample', 'total_count', 'population', 'count', 'percentage']]
    output_df.to_csv('part2_data_overview.csv', index=False)
    print("Generated part2_data_overview.csv")
    return output_df


def part3_statistical_analysis():
    conn = get_database_connection()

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

    plt.figure(figsize=(12, 6))
    sns.boxplot(data=df, x='population_type', y='relative_frequency', hue='response')
    plt.xlabel('Cell Population')
    plt.ylabel('Relative Frequency (%)')
    plt.title('Cell Population Relative Frequencies: Responders vs Non-Responders\n(Melanoma Patients on Miraclib)')
    plt.xticks(rotation=45)
    plt.legend(title='Response')
    plt.tight_layout()
    plt.savefig('part3_boxplot.png', dpi=300)
    plt.close()

    results = []
    populations = df['population_type'].unique()

    for pop in populations:
        responders = df[(df['response'] == 'yes') & (df['population_type'] == pop)]['relative_frequency']
        non_responders = df[(df['response'] == 'no') & (df['population_type'] == pop)]['relative_frequency']

        t_stat, p_value = stats.ttest_ind(responders, non_responders)

        results.append({
            'population': pop,
            'responders_mean': responders.mean(),
            'responders_std': responders.std(),
            'non_responders_mean': non_responders.mean(),
            'non_responders_std': non_responders.std(),
            't_statistic': t_stat,
            'p_value': p_value,
            'significant': 'Yes' if p_value < 0.05 else 'No'
        })

    results_df = pd.DataFrame(results)
    results_df.to_csv('part3_statistical_results.csv', index=False)
    print("Generated part3_boxplot.png and part3_statistical_results.csv")
    return results_df


def part4_subset_analysis():
    conn = get_database_connection()

    query = """
        SELECT
            p.project_name,
            sub.subject_name,
            sub.sex,
            sub.response,
            s.sample_name,
            cc.population_type,
            cc.count
        FROM subjects sub
        JOIN projects p ON sub.project_id = p.project_id
        JOIN samples s ON sub.subject_id = s.subject_id
        JOIN cell_counts cc ON s.sample_id = cc.sample_id
        WHERE sub.condition = 'melanoma'
          AND sub.treatment = 'miraclib'
          AND s.sample_type = 'PBMC'
          AND s.time_from_treatment_start = 0
    """

    df = pd.read_sql_query(query, conn)
    conn.close()

    num_samples_per_project = df.groupby('project_name')['sample_name'].nunique()
    num_responders = df.groupby('response')['subject_name'].nunique()
    num_by_sex = df.groupby('sex')['subject_name'].nunique()

    melanoma_males_responders_b_cells = df[
        (df['sex'] == 'M') &
        (df['response'] == 'yes') &
        (df['population_type'] == 'b_cell')
    ]

    avg_b_cell_count = melanoma_males_responders_b_cells['count'].mean()

    results = {
        'samples_per_project': num_samples_per_project.to_dict(),
        'subjects_by_response': num_responders.to_dict(),
        'subjects_by_sex': num_by_sex.to_dict(),
        'avg_b_cell_melanoma_males_responders': round(avg_b_cell_count, 2)
    }

    with open('part4_results.txt', 'w') as f:
        f.write("Melanoma PBMC samples at baseline (time=0) treated with miraclib\n\n")
        f.write("Samples per project:\n")
        for project, count in results['samples_per_project'].items():
            f.write(f"  {project}: {count}\n")
        f.write("\nSubjects by response:\n")
        for response, count in results['subjects_by_response'].items():
            f.write(f"  {response}: {count}\n")
        f.write("\nSubjects by sex:\n")
        for sex, count in results['subjects_by_sex'].items():
            f.write(f"  {sex}: {count}\n")
        f.write(f"\nAverage B cell count for melanoma males (responders at time=0): {avg_b_cell_count:.2f}\n")

    print(f"Generated part4_results.txt (answer: {avg_b_cell_count:.2f})")
    return results


def main():
    print("Running analysis pipeline...")
    part2_data_overview()
    part3_statistical_analysis()
    part4_subset_analysis()
    print("Analysis complete")


if __name__ == "__main__":
    main()
