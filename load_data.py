#!/usr/bin/env python3
import sqlite3
import pandas as pd
import os


def create_database_schema(conn):
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS projects (
            project_id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_name TEXT UNIQUE NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS subjects (
            subject_id INTEGER PRIMARY KEY AUTOINCREMENT,
            subject_name TEXT NOT NULL,
            project_id INTEGER NOT NULL,
            condition TEXT NOT NULL,
            age INTEGER NOT NULL,
            sex TEXT NOT NULL,
            treatment TEXT NOT NULL,
            response TEXT,
            FOREIGN KEY (project_id) REFERENCES projects(project_id),
            UNIQUE(subject_name, project_id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS samples (
            sample_id INTEGER PRIMARY KEY AUTOINCREMENT,
            sample_name TEXT UNIQUE NOT NULL,
            subject_id INTEGER NOT NULL,
            sample_type TEXT NOT NULL,
            time_from_treatment_start INTEGER NOT NULL,
            FOREIGN KEY (subject_id) REFERENCES subjects(subject_id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS cell_counts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sample_id INTEGER NOT NULL,
            population_type TEXT NOT NULL,
            count INTEGER NOT NULL,
            FOREIGN KEY (sample_id) REFERENCES samples(sample_id),
            UNIQUE(sample_id, population_type)
        )
    """)

    cursor.execute("CREATE INDEX IF NOT EXISTS idx_subject_condition ON subjects(condition)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_subject_treatment ON subjects(treatment)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_subject_response ON subjects(response)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_sample_type ON samples(sample_type)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_sample_time ON samples(time_from_treatment_start)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_cell_population ON cell_counts(population_type)")

    conn.commit()


def load_data(conn, csv_file):
    df = pd.read_csv(csv_file)
    print(f"Loading {len(df)} rows...")
    cursor = conn.cursor()

    projects = df['project'].unique()
    for project in projects:
        cursor.execute("INSERT OR IGNORE INTO projects (project_name) VALUES (?)", (project,))

    subjects_df = df[['project', 'subject', 'condition', 'age', 'sex', 'treatment', 'response']].drop_duplicates()
    for _, row in subjects_df.iterrows():
        cursor.execute("""
            INSERT OR IGNORE INTO subjects
            (subject_name, project_id, condition, age, sex, treatment, response)
            SELECT ?, project_id, ?, ?, ?, ?, ?
            FROM projects WHERE project_name = ?
        """, (row['subject'], row['condition'], row['age'], row['sex'],
              row['treatment'], row['response'], row['project']))

    samples_df = df[['sample', 'subject', 'project', 'sample_type', 'time_from_treatment_start']].drop_duplicates()
    for _, row in samples_df.iterrows():
        cursor.execute("""
            INSERT OR IGNORE INTO samples
            (sample_name, subject_id, sample_type, time_from_treatment_start)
            SELECT ?, subject_id, ?, ?
            FROM subjects
            JOIN projects ON subjects.project_id = projects.project_id
            WHERE subjects.subject_name = ? AND projects.project_name = ?
        """, (row['sample'], row['sample_type'], row['time_from_treatment_start'],
              row['subject'], row['project']))

    cell_populations = ['b_cell', 'cd8_t_cell', 'cd4_t_cell', 'nk_cell', 'monocyte']
    cell_count = 0
    for _, row in df.iterrows():
        for population in cell_populations:
            cursor.execute("""
                INSERT OR IGNORE INTO cell_counts
                (sample_id, population_type, count)
                SELECT sample_id, ?, ?
                FROM samples
                WHERE sample_name = ?
            """, (population, row[population], row['sample']))

    conn.commit()


def main():
    db_file = 'clinical_trial.db'
    csv_file = 'cell-count.csv'

    if not os.path.exists(csv_file):
        print(f"Error: {csv_file} not found!")
        return

    if os.path.exists(db_file):
        os.remove(db_file)

    print("Creating database...")
    conn = sqlite3.connect(db_file)

    try:
        create_database_schema(conn)
        load_data(conn, csv_file)
        print("Done")
    except Exception as e:
        print(f"Error: {e}")
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    main()
