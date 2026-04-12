# Teiko Technical Writeup

The following codebase includes a Python pipeline for analyzing immune cell populations from the given clinical trial data. It takes cell count data from five different immune populations and loads it into a normalized SQLite database. From there it provides frequency analysis as well as statistical comparisons all of which are accessible through an interactive Streamlit dashboard.

## How to Run

### Setup

First run the following to install required dependencies:

```bash
make setup
```

### Run the Pipeline

Executes the entire data pipeline from start to finish:

```bash
make pipeline
```

### Launch the Dashboard

Start a local streamlit server for the dashboard:

```bash
make dashboard
```

## Dashboard

Link to dashboard hosted on streamlit.io: [Dashboard](https://teiko-project.streamlit.app)

## Database Schema

Three tables:

- **subjects**: one row per patient (i.e. subject_id PK, project, indication, age, gender, treatment, response)
- **samples**: one row per biological sample (i.e. sample_id PK, subject_id FK, sample_type, time_from_treatment_start)
- **cell_counts**: one row per cell type, for a given sample in narrow/long format (i.e. id PK, sample_id FK, cell_type, count)

Reasoning:

For the input cell-count CSV, it's a bulk export where lots of subject data(projects, treatments, etc...) are repeated row by row for each given patient.  Splitting that into a separate subjects table gets rid of the redundancy and lets foreign keys enforce that every sample actually belongs to a real subject.

For the data, I decided to use a narrow format(only using one row per cell type) rather than keeping the five cell type columns that were all side by side. The main advantage this provided was a lot more flexibility with how you can filter/group by any given cell type with the same query instead of actually having to go through and hardcode column names. On top of this, if new cell populations are added later, the schema doesn't need to change at all.

Lastly for the question of scaling performance, the current setup is able to handle increasing growth well. If we add hundreds of projects or thousands more samples, this just equates to making rows and not any actual structural changes. By indexing on subject_id, sample_id, and cell_type, the code keeps joins working as intended(even as the data grows in size). Additionally since using this narrow format is already quite query accessible, any new types of analysis won't require further schema migrations.

## Code Structure

Overview of codebase:

- **load_data.py**: This script goes through and reads the cell-count.csv and creates a normalized SQLite database(saved as "output.db")
- **analysis.py**: Here is where all analysis functions/SQL queries are written for parts 2-4. All Functions are then used and accessed by pipeline.py and dashboard.py
- **pipeline.py**: Pipeline is responsible for running the entire code end-to-end, putting all output CSVs into output/ and the plot to figures/
- **dashboard.py**: Dashboard built using Streamlit, displays Parts 2-4 interactively allowing for sorting and further analysis
- **Makefile**: Contains three targets (setup, pipeline, dashboard) for automatic grading

Reasoning:

For the codebase structure, I wanted to keep all the scripts and logic in mostly one place by writing them in analysis.py. By incorporating all the sql queries/functions here, they become very easily accessible to both pipeline.py and dashboard.py(Also removing the chance for duplicate logic). For load_data.py, I decided to keep the building of the database as its own separate file to allow it to be rebuilt without having the overkill of running analysis everytime as well. Within the scripts, the majority of logic and computing is all done through sql window functions while the python scripts mostly wrap and run these queries.

