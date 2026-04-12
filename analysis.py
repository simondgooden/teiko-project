import os
import sqlite3

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from scipy import stats

DB_FILE = "output.db"

# part2: query to calculate frequency of given cell types per sample
CELL_FREQUENCY_QUERY = """
SELECT
    cc.sample_id AS sample,
    SUM(cc.count) OVER (PARTITION BY cc.sample_id) AS total_count,
    cc.cell_type AS population,
    cc.count,
    ROUND(cc.count * 100.0 / SUM(cc.count) OVER (PARTITION BY cc.sample_id), 2) AS percentage
FROM cell_counts cc
ORDER BY cc.sample_id, cc.cell_type
"""

# part3: similar query but now filtering for melanoma + miraclib + PBMC samples
RESPONDER_COMPARISON_QUERY = """
SELECT
    cc.sample_id AS sample,
    sub.response,
    cc.cell_type AS population,
    cc.count,
    SUM(cc.count) OVER (PARTITION BY cc.sample_id) AS total_count,
    ROUND(cc.count * 100.0 / SUM(cc.count) OVER (PARTITION BY cc.sample_id), 2) AS percentage
FROM cell_counts cc
JOIN samples sa ON sa.sample_id = cc.sample_id
JOIN subjects sub ON sub.subject_id = sa.subject_id
WHERE sub.indication = 'melanoma'
  AND sub.treatment = 'miraclib'
  AND sa.sample_type = 'PBMC'
  AND sub.response IS NOT NULL
ORDER BY cc.sample_id, cc.cell_type
"""

# part4: query for baseline of melanoma + miraclib + PBMC at time=0
BASELINE_QUERY = """
SELECT
    sa.sample_id,
    sub.subject_id,
    sub.project,
    sub.response,
    sub.gender
FROM samples sa
JOIN subjects sub ON sub.subject_id = sa.subject_id
WHERE sub.indication = 'melanoma'
  AND sub.treatment = 'miraclib'
  AND sa.sample_type = 'PBMC'
  AND sa.time_from_treatment_start = 0
"""


def get_cell_frequency():
    conn = sqlite3.connect(DB_FILE)
    df = pd.read_sql_query(CELL_FREQUENCY_QUERY, conn)
    conn.close()
    return df


def get_responder_comparison():
    conn = sqlite3.connect(DB_FILE)
    df = pd.read_sql_query(RESPONDER_COMPARISON_QUERY, conn)
    conn.close()
    return df


def get_statistical_report():
    # using a Mann-whitney u test to compare and contrast the 2 groups (since they are independent groups)
    df = get_responder_comparison()
    results = []

    for population in df["population"].unique():
        pop_data = df[df["population"] == population]
        responders = pop_data[pop_data["response"] == "yes"]["percentage"]
        non_responders = pop_data[pop_data["response"] == "no"]["percentage"]

        # make the test 2 sided since difference can = either direction
        u_stat, p_value = stats.mannwhitneyu(
            responders, non_responders, alternative="two-sided"
        )

        results.append({
            "population": population,
            "u_statistic": u_stat,
            "p_value": round(p_value, 6),
            "significant": p_value < 0.05,
        })

    return pd.DataFrame(results)

#create and plot the graph for part 3
def plot_responder_boxplot(output_dir="figures"):
    os.makedirs(output_dir, exist_ok=True)
    df = get_responder_comparison()

    fig, ax = plt.subplots(figsize=(14, 7))
    sns.boxplot(
        data=df,
        x="population",
        y="percentage",
        hue="response",
        ax=ax,
    )

    ax.set_title("Frequencies of Cell Population: Responders vs Non-Responders")
    ax.set_xlabel("Cell Population")
    ax.set_ylabel("Relative Frequency (%)")
    ax.legend(title="Response")
    plt.tight_layout()

    path = os.path.join(output_dir, "part3_boxplot.png")
    fig.savefig(path, dpi=150)
    plt.close(fig)

    return path


def get_baseline_summary():
    conn = sqlite3.connect(DB_FILE)
    df = pd.read_sql_query(BASELINE_QUERY, conn)
    conn.close()

    # return one row per subject for response and gender breakdowns
    subjects = df.drop_duplicates(subset="subject_id")

    return {
        "samples": df,
        "samples_per_project": (
            df.groupby("project")["sample_id"]
            .count()
            .reset_index(name="count")
        ),
        "response_counts": (
            subjects.groupby("response")["subject_id"]
            .count()
            .reset_index(name="count")
        ),
        "gender_counts": (
            subjects.groupby("gender")["subject_id"]
            .count()
            .reset_index(name="count")
        ),
    }