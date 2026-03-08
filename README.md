# Clinical Trial Data Analysis

Analysis of immune cell populations in cancer patients receiving immunotherapy treatment.

## Quick Start

Run the following commands to set up, execute the analysis pipeline, and view the dashboard:

```bash
make setup      # Install dependencies
make pipeline   # Run complete analysis
make dashboard  # Launch interactive dashboard
```

## Project Structure

```
.
├── cell-count.csv              # Source data file
├── load_data.py                # Database initialization and data loading
├── analysis.py                 # Analysis scripts (Parts 2-4)
├── dashboard.py                # Interactive Streamlit dashboard
├── Makefile                    # Automation targets
├── requirements.txt            # Python dependencies
└── README.md                   # This file
```

## Database Schema

The database uses a normalized relational schema designed to efficiently handle hundreds of projects, thousands of samples, and various types of analytics.

### Schema Design

**projects**
- `project_id` (PRIMARY KEY): Auto-incrementing unique identifier
- `project_name`: Unique project name

**subjects**
- `subject_id` (PRIMARY KEY): Auto-incrementing unique identifier
- `subject_name`: Subject identifier
- `project_id` (FOREIGN KEY → projects): Links to project
- `condition`: Patient condition (melanoma, carcinoma, healthy)
- `age`: Patient age
- `sex`: Patient sex (M/F)
- `treatment`: Treatment type (miraclib, phauximab, none)
- `response`: Treatment response (yes, no, or NULL for healthy subjects)

**samples**
- `sample_id` (PRIMARY KEY): Auto-incrementing unique identifier
- `sample_name`: Unique sample identifier
- `subject_id` (FOREIGN KEY → subjects): Links to subject
- `sample_type`: Type of sample (PBMC)
- `time_from_treatment_start`: Days since treatment start (0, 7, 14)

**cell_counts**
- `id` (PRIMARY KEY): Auto-incrementing unique identifier
- `sample_id` (FOREIGN KEY → samples): Links to sample
- `population_type`: Cell population name (b_cell, cd4_t_cell, cd8_t_cell, nk_cell, monocyte)
- `count`: Cell count value

### Schema Rationale

**Why this design scales:**

1. **Normalization**: Separating projects, subjects, samples, and measurements eliminates data redundancy. Patient demographics are stored once per subject, not repeated for every sample or measurement.

2. **Flexible queries**: The schema supports efficient queries across multiple dimensions:
   - Filter by project, condition, treatment, response
   - Aggregate by time points
   - Compare across cell populations
   - Join any combination of attributes

3. **Easy expansion**: Adding new data requires minimal changes:
   - New projects: Insert into `projects` table
   - New subjects: Insert into `subjects` table
   - New cell populations: Insert into `cell_counts` with new `population_type`
   - No schema changes required

4. **Performance optimization**: Indexes on frequently queried columns (condition, treatment, response, sample_type, time_from_treatment_start, population_type) ensure fast query execution even with millions of records.

5. **Data integrity**: Foreign key constraints maintain referential integrity. A sample cannot exist without a subject, and measurements cannot exist without a sample.

6. **Analytical flexibility**: The normalized format supports:
   - Pivoting data for different views
   - Time-series analysis across treatment periods
   - Cross-sectional comparisons between groups
   - Statistical analyses on any subset of data

## Analysis Components

### Part 1: Data Management (load_data.py)

Creates the SQLite database and loads all data from `cell-count.csv`.

**Usage:**
```bash
python load_data.py
```

**Output:**
- `clinical_trial.db` - SQLite database file

### Part 2: Data Overview (analysis.py)

Calculates the relative frequency (percentage) of each cell population in each sample.

**Output:**
- `part2_data_overview.csv` - Table with columns: sample, total_count, population, count, percentage

### Part 3: Statistical Analysis (analysis.py)

Compares cell population relative frequencies between responders and non-responders in melanoma patients receiving miraclib.

**Analysis performed:**
- Filters for melanoma patients on miraclib treatment (PBMC samples)
- Calculates relative frequencies for each cell population
- Performs independent t-tests to identify significant differences
- Generates boxplot visualization

**Output:**
- `part3_boxplot.png` - Boxplot comparing responders vs non-responders
- `part3_statistical_results.csv` - Statistical test results with p-values

**Key finding:** CD4 T cells show a statistically significant difference (p < 0.05) between responders and non-responders.

### Part 4: Subset Analysis (analysis.py)

Queries melanoma PBMC samples at baseline (time=0) from patients treated with miraclib.

**Metrics calculated:**
1. Number of samples per project
2. Number of responders vs non-responders
3. Number of males vs females
4. Average B cell count for melanoma males who are responders at time=0

**Output:**
- `part4_results.txt` - Summary of all metrics

**Answer to assessment question:** Average B cell count for melanoma males (responders at time=0): **10401.28**

## Interactive Dashboard

The Streamlit dashboard provides an interactive interface to explore all analysis results.

**Features:**
- Overview of database statistics
- Sample-level data explorer with pie charts
- Interactive boxplots for statistical analysis
- Subset analysis visualizations
- Data download capabilities

**Launch:**
```bash
make dashboard
```

The dashboard will open in your browser at `http://localhost:8501`

## Makefile Targets

- `make setup`: Creates virtual environment and installs all dependencies
- `make pipeline`: Runs complete data pipeline (database creation + all analyses)
- `make dashboard`: Starts the Streamlit dashboard server
- `make clean`: Removes all generated files and virtual environment

## Dependencies

- pandas 2.1.4 - Data manipulation
- numpy 1.26.3 - Numerical operations
- matplotlib 3.8.2 - Static plotting
- seaborn 0.13.1 - Statistical visualization
- scipy 1.11.4 - Statistical tests
- streamlit 1.30.0 - Interactive dashboard
- plotly 5.18.0 - Interactive plotting

## Code Structure

**load_data.py:**
- `create_database_schema()`: Defines and creates database tables and indexes
- `load_data()`: Loads CSV data into normalized database structure
- `main()`: Orchestrates database creation and data loading

**analysis.py:**
- `part2_data_overview()`: Calculates cell population frequencies
- `part3_statistical_analysis()`: Performs statistical comparisons
- `part4_subset_analysis()`: Queries specific data subsets
- `main()`: Executes all analysis parts sequentially

**dashboard.py:**
- Streamlit app with four tabs (Overview, Part 2, Part 3, Part 4)
- Cached data loading functions for performance
- Interactive visualizations using Plotly
- Real-time database queries for exploration

## Design Decisions

1. **SQLite database**: Chosen for simplicity and portability. No separate database server required.

2. **Normalized schema**: Prioritizes data integrity and query flexibility over read performance. For analytical workloads, this is acceptable as queries are complex but infrequent.

3. **Separate analysis script**: Keeps analysis logic independent of database loading, making it easy to re-run analyses without reloading data.

4. **Streamlit for dashboard**: Rapid development of interactive dashboards with minimal code. Well-suited for data science applications.

5. **Makefile for automation**: Ensures reproducible execution of the entire pipeline with simple commands.

## Reproducing Results

1. Clone this repository
2. Ensure `cell-count.csv` is in the root directory
3. Run:
   ```bash
   make setup
   make pipeline
   make dashboard
   ```

The entire analysis pipeline will execute and the dashboard will launch automatically.
