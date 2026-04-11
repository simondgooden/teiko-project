import sqlite3

import pandas as pd

DB_FILE = "output.db"

# sql query to calculate total cell count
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


def get_cell_frequency():
    conn = sqlite3.connect(DB_FILE)

    df = pd.read_sql_query(CELL_FREQUENCY_QUERY, conn)
    
    conn.close()
    return df
