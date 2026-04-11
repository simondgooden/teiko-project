import csv
import os
import sqlite3

DB_FILE = "output.db"
CSV_FILE = "cell-count.csv"
CELL_TYPES = ["b_cell", "cd8_t_cell", "cd4_t_cell", "nk_cell", "monocyte"]

# for column names, map CSV to the spec terminology
# EX "condition" -> "indication" / "sex" -> "gender"
SCHEMA = """
PRAGMA foreign_keys = ON;

CREATE TABLE subjects (
    subject_id TEXT PRIMARY KEY,
    project TEXT NOT NULL,
    indication TEXT NOT NULL,
    age INTEGER NOT NULL,
    gender TEXT NOT NULL,
    treatment TEXT NOT NULL,
    response TEXT
);

CREATE TABLE samples (
    sample_id TEXT PRIMARY KEY,
    subject_id TEXT NOT NULL,
    sample_type TEXT NOT NULL,
    time_from_treatment_start INTEGER NOT NULL,
    FOREIGN KEY (subject_id) REFERENCES subjects(subject_id)
);

CREATE TABLE cell_counts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    sample_id TEXT NOT NULL,
    cell_type TEXT NOT NULL,
    count INTEGER NOT NULL,
    FOREIGN KEY (sample_id) REFERENCES samples(sample_id)
);

CREATE INDEX idx_samples_subject_id ON samples(subject_id);
CREATE INDEX idx_cell_counts_sample_id ON cell_counts(sample_id);
CREATE INDEX idx_cell_counts_cell_type ON cell_counts(cell_type);
"""


def load_data():
    #create a brand new run for each script run
    if os.path.exists(DB_FILE):
        os.remove(DB_FILE)

    conn = sqlite3.connect(DB_FILE)
    conn.executescript(SCHEMA)

    seen_subjects = set()
    subject_rows = []
    sample_rows = []
    cell_count_rows = []

    with open(CSV_FILE, newline="") as f:
        reader = csv.DictReader(f)
        
        for row in reader:
            subject_id = row["subject"]
            # only store subject once for all samples
            if subject_id not in seen_subjects:
                seen_subjects.add(subject_id)
                
                # for any healthy/or untreated subjects make an empty response in the CSV
                response = row["response"] if row["response"] else None
                subject_rows.append((
                    subject_id,
                    row["project"],
                    row["condition"],
                    int(row["age"]),
                    row["sex"],
                    row["treatment"],
                    response,
                ))

            sample_id = row["sample"]
            sample_rows.append((
                sample_id,
                subject_id,
                row["sample_type"],
                int(row["time_from_treatment_start"]),
            ))

            # create individual rows from the five columns for cell type
            for cell_type in CELL_TYPES:
                cell_count_rows.append((
                    sample_id,
                    cell_type,
                    int(row[cell_type]),
                ))
    # insert all the data
    cur = conn.cursor()

    cur.executemany("INSERT INTO subjects VALUES (?, ?, ?, ?, ?, ?, ?)", subject_rows)
    cur.executemany("INSERT INTO samples VALUES (?, ?, ?, ?)", sample_rows)
    cur.executemany("INSERT INTO cell_counts (sample_id, cell_type, count) VALUES (?, ?, ?)", cell_count_rows)
    
    conn.commit()
    conn.close()


if __name__ == "__main__":
    load_data()
    print(f"Database created: {DB_FILE}")
