import streamlit as st
import plotly.express as px
from analysis import (
    get_cell_frequency,
    get_responder_comparison,
    get_statistical_report,
    get_baseline_summary,
)

st.set_page_config(page_title="Teiko Technical", layout="wide")
st.title("Teiko Technical")


# part2: cell frequency table
st.header("Part 2: Cell Population Frequencies")
st.write("Relative frequency of each immune cell population per sample")

freq_df = get_cell_frequency()

col1, col2 = st.columns(2)
with col1:
    pop_filter = st.multiselect(
        "Filter by population",
        options=freq_df["population"].unique(),
        default=freq_df["population"].unique(),
    )
with col2:
    sample_search = st.text_input("Search by sample ID")

filtered_freq = freq_df[freq_df["population"].isin(pop_filter)]
if sample_search:
    filtered_freq = filtered_freq[
        filtered_freq["sample"].str.contains(sample_search, case=False)
    ]

st.dataframe(filtered_freq, width="stretch", height=400)
st.caption(f"Showing {len(filtered_freq):,} of {len(freq_df):,} rows")


# part3: comparing responder v/s non-responder
st.header("Part 3: Responder vs Non-Responder")
st.write("Melanoma patients treated with miraclib (PBMC samples only)")

comp_df = get_responder_comparison()

fig = px.box(
    comp_df,
    x="population",
    y="percentage",
    color="response",
    title="Cell Population Frequencies: Responders vs Non-Responders",
    labels={
        "population": "Cell Population",
        "percentage": "Relative Frequency (%)",
        "response": "Response",
    },
)
fig.update_layout(height=500)
st.plotly_chart(fig, width="stretch")

st.subheader("Statistical Report")
st.write("Mann-Whitney U test for each cell population (p < 0.05 = significant).")
stat_df = get_statistical_report()
st.dataframe(stat_df, width="stretch")


# part4: summary for baseline question
st.header("Part 4: Baseline Subset Analysis")
st.write(
    "Melanoma PBMC samples at baseline (time=0) from patients treated with miraclib."
)

summary = get_baseline_summary()
st.metric("Total Baseline Samples", len(summary["samples"]))

col1, col2, col3 = st.columns(3)
with col1:
    st.subheader("Samples per Project")
    st.dataframe(summary["samples_per_project"], width="stretch")
with col2:
    st.subheader("Response Breakdown")
    st.dataframe(summary["response_counts"], width="stretch")
with col3:
    st.subheader("Gender Breakdown")
    st.dataframe(summary["gender_counts"], width="stretch")

st.subheader("Baseline Samples")
st.dataframe(summary["samples"], width="stretch", height=300)
