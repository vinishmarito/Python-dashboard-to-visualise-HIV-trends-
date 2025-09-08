import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="📊 HIV & AIDs Data Dashboard", layout="wide")
st.title("📍 HIV/AIDS data from the HIV Surveillance Annual Report Data (2017–2021)")
# Cache for better performance
@st.cache_data 
def load_data():
    return pd.read_csv("cleaned_hiv_data.csv")

df = load_data()

#  Sidebar for Filter
st.sidebar.header("🔍 Filter Data")

# Year filter (aloows multiple selection)
years = sorted(df["Year"].unique())
selected_years = st.sidebar.multiselect("Select Year(s):", years, default=years)
filtered_df = df[df["Year"].isin(selected_years)]
# Borough filter
boroughs = sorted(filtered_df["Borough"].unique())
selected_boroughs = st.sidebar.multiselect("Select Borough(s):", boroughs, default=boroughs)
filtered_df = filtered_df[filtered_df["Borough"].isin(selected_boroughs)]
# Race filter
races = sorted(filtered_df["Race"].unique())
selected_races = st.sidebar.multiselect("Select Race(s):", races, default=races)
filtered_df = filtered_df[filtered_df["Race"].isin(selected_races)]

st.sidebar.success(f" {len(filtered_df)} records matched your selection.")

# Preview of the Data
st.subheader(" Preview of the Data")
st.dataframe(filtered_df.head(), use_container_width=True)
st.write(f"✅ Loaded {len(filtered_df)} records.")


# HIV Diagnoses Over Time by Race (Line Graph- based on selection))
st.markdown("## 📈 HIV Diagnoses Over Time by Race")

if not filtered_df.empty:
    race_trend_df = filtered_df.groupby(["Year", "Race"], as_index=False)["HIV diagnoses"].sum()

    fig = px.line(
        race_trend_df,
        x="Year",
        y="HIV diagnoses",
        color="Race",
        markers=True,
        title="Trend of HIV Diagnoses Over the Years by Race",
        labels={"HIV diagnoses": "Diagnoses"}
    )
    st.plotly_chart(fig, use_container_width=True)
else:
    st.warning("No data available for the selected filter combination.")


# HIV Diagnoses by Gender (Bar Graph- based on selection))
st.markdown("## 🧑🏽‍🤝‍🧑🏿 HIV Diagnoses by Gender")

# Gender filter (in-line)
gender_options = sorted(filtered_df["Gender"].unique())
year_label = ", ".join(map(str, selected_years))
selected_genders = st.multiselect(
    "Select Gender(s) to Compare:",
    gender_options,
    default=gender_options,
    key="inline_gender_filter"
)
gender_df = filtered_df[filtered_df["Gender"].isin(selected_genders)]

if not gender_df.empty:
    gender_grouped_df = gender_df.groupby("Gender", as_index=False)["HIV diagnoses"].sum().sort_values(by="HIV diagnoses", ascending=True)

    fig = px.bar(
        gender_grouped_df,
        x="HIV diagnoses",
        y="Gender",
        orientation="h",
        color="HIV diagnoses",
        color_continuous_scale="Blues",
        labels={"HIV diagnoses": "Diagnoses"},
        title=f"HIV Diagnoses by Gender ({year_label})"
    )
    st.plotly_chart(fig, use_container_width=True)
else:
    st.warning("No data available for the selected gender(s).")


# HIV vs AIDS Diagnoses (Scatter Plot- based on selection))
st.markdown("## 🔬 Scatter Plot: HIV Diagnoses vs. AIDS Diagnoses")
scatter_df = filtered_df.copy()

fig = px.scatter(
    scatter_df,
    x="HIV diagnoses",
    y="AIDS diagnoses",
    size="Deaths",                  # sized based on absolute Deaths
    color="Borough",                # color based on Borough
    hover_name="Borough",           # hovering over shows Borough
    hover_data=["Year", "Gender", "Race"],
    title="HIV vs. AIDS Diagnoses Across the Boroughs",
    labels={
        "HIV diagnoses": "HIV Diagnoses",
        "AIDS diagnoses": "AIDS Diagnoses",
        "Deaths": "Deaths"
    },
    size_max=10,
    opacity=0.6,
    template="plotly_dark"
)
fig.update_traces(marker_line_width=0)
st.plotly_chart(fig, use_container_width=True)

# Summary Metrics
st.markdown("## 📊 Key Summary Metrics")
total_hiv = int(filtered_df["HIV diagnoses"].sum())
total_aids_diagnoses = int(filtered_df["AIDS diagnoses"].sum())

col1, col2 = st.columns(2)

with col1:
    st.metric(label=f"Total HIV Diagnoses ({year_label})", value=f"{total_hiv:,}")
with col2:
    st.metric(label=f"Total AIDS Diagnoses ({year_label})", value=f"{total_aids_diagnoses:,}")


# HIV Diagnoses Hierarchy (Treemap- based on selection))
st.markdown("## 🔲 Treemap: HIV Diagnoses by Borough → Race → Gender")
if not filtered_df.empty:
    # sum aggregate and average rates
    tree_df = (
        filtered_df
        .groupby(["Borough", "Race", "Gender"], as_index=False)
        .agg({
            "HIV diagnoses": "sum",
            "HIV diagnosis rate": "mean"
        })
        .rename(columns={"HIV diagnoses": "Total HIV Diagnoses", 
                         "HIV diagnosis rate": "Avg HIV Diagnosis Rate"})
    )
    fig = px.treemap(
        tree_df,
        path=["Borough", "Race", "Gender"],
        values="Total HIV Diagnoses",
        color="Avg HIV Diagnosis Rate",
        color_continuous_scale="Viridis",
        hover_data=["Total HIV Diagnoses"],
        title="Treemap of HIV Diagnoses (size) & Diagnosis Rate (color)"
    )
    st.plotly_chart(fig, use_container_width=True)
else:
    st.warning("No data available to build the treemap.")
