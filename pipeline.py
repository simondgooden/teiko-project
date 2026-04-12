import os

from load_data import load_data
from analysis import (
    get_cell_frequency,
    get_responder_comparison,
    get_statistical_report,
    plot_responder_boxplot,
    get_baseline_summary,
)

OUTPUT_DIR = "output"

def run_pipeline():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # part1: initialize database and load csv data
    print("Part 1:")
    load_data()
    print("output.db created")

    # part2: cell population frequency table
    print("Part 2:")
    freq_df = get_cell_frequency()
    freq_df.to_csv(os.path.join(OUTPUT_DIR, "part2_cell_frequency.csv"), index=False)
    print(len(freq_df), "rows saved")

    # part3: responder comparison, stats, and boxplot
    print("Part 3:")
    comp_df = get_responder_comparison()
    comp_df.to_csv(os.path.join(OUTPUT_DIR, "part3_responder_type_comparison.csv"), index=False)
    print(len(comp_df), "comparison rows saved")

    stat_df = get_statistical_report()
    stat_df.to_csv(os.path.join(OUTPUT_DIR, "part3_report.csv"), index=False)
    print("statistical report saved")

    plot_path = plot_responder_boxplot()
    print("boxplot saved to", plot_path)

    # part4: baseline analysis
    print("Part 4:")
    summary = get_baseline_summary()
    summary["samples"].to_csv(os.path.join(OUTPUT_DIR, "part4_baseline_samples.csv"), index=False)
    summary["samples_per_project"].to_csv(os.path.join(OUTPUT_DIR, "part4_samples_per_project.csv"), index=False)
    summary["response_counts"].to_csv(os.path.join(OUTPUT_DIR, "part4_response_counts.csv"), index=False)
    summary["gender_counts"].to_csv(os.path.join(OUTPUT_DIR, "part4_gender_counts.csv"), index=False)
    print(len(summary['samples']), "baseline samples saved")

    print("Pipeline complete.")


if __name__ == "__main__":
    run_pipeline()
