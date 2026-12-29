"""EduPro Learner Demographics & Course Enrollment Behavior Analytics Dashboard.

Configured for the official Unified Mentor 'EduPro Online Platform.xlsx' dataset
(Users, Teachers, Courses, Transactions) — also supports uploading any matching .xlsx.

Run locally with:
    pip install streamlit pandas numpy openpyxl plotly
    streamlit run edupro_streamlit_app.py
"""

from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="EduPro Learner Analytics",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded",
)

PRIMARY = "#1B4332"
SECONDARY = "#2D6A4F"
ACCENT = "#D97706"
TEAL = "#0F766E"
AGE_ORDER = ["<18", "18–25", "26–35", "36–45", "45+"]
LEVEL_ORDER = ["Beginner", "Intermediate", "Advanced"]


def assign_age_band(age: int) -> str:
    if age < 18:
        return "<18"
    if age <= 25:
        return "18–25"
    if age <= 35:
        return "26–35"
    if age <= 45:
        return "36–45"
    return "45+"


@st.cache_data(show_spinner=False)
def load_workbook_data(file_obj_or_path):
    users_df = pd.read_excel(file_obj_or_path, sheet_name="Users")
    users_core = users_df[["UserID", "UserName", "Age", "Gender"]].copy()
    users_core["AgeGroup"] = users_core["Age"].apply(assign_age_band)

    courses_df = pd.read_excel(file_obj_or_path, sheet_name="Courses")

    txns_df = pd.read_excel(file_obj_or_path, sheet_name="Transactions")
    txn_keep = [c for c in ["TransactionID", "UserID", "CourseID", "TransactionDate", "Amount", "PaymentMethod", "TeacherID"] if c in txns_df.columns]
    txns_core = txns_df[txn_keep].copy()
    txns_core["TransactionDate"] = pd.to_datetime(txns_core["TransactionDate"])

    merged = (
        txns_core.merge(users_core, on="UserID", how="inner")
        .merge(courses_df, on="CourseID", how="inner")
    )
    merged["YearMonth"] = merged["TransactionDate"].dt.to_period("M").astype(str)
    return users_core, courses_df, merged


# --- Header ---
st.title("EduPro Learner Demographics & Enrollment Analytics")
st.caption("Unified Mentor · Toronto Government Parks, Forestry & Recreation")

# --- Data Loading (Local Auto-Detect or Upload) ---
st.sidebar.header("Data Source")
uploaded_file = st.sidebar.file_uploader("Upload EduPro Excel (.xlsx)", type=["xlsx"])

default_paths = [
    Path(__file__).parent / "EduPro_Dataset_Analysis.xlsx",
    Path(__file__).parent / "EduPro Online Platform.xlsx",
]
selected_source = None
if uploaded_file is not None:
    selected_source = uploaded_file
    source_label = f"Uploaded: {uploaded_file.name}"
else:
    for p in default_paths:
        if p.exists():
            selected_source = p
            source_label = f"Local file: {p.name}"
            break

if selected_source is None:
    st.info("Upload **`EduPro Online Platform.xlsx`** or **`EduPro_Dataset_Analysis.xlsx`** in the sidebar to launch live analytics.")
    st.stop()

users_df, courses_df, merged_df = load_workbook_data(selected_source)
st.caption(f"Source: **{source_label}** · {len(users_df):,} Users · {len(courses_df):,} Courses · {len(merged_df):,} Enrollments")

# --- Sidebar Filters ---
st.sidebar.header("Interactive Filters")
present_ages = [b for b in AGE_ORDER if b in merged_df["AgeGroup"].unique()]
sel_ages = st.sidebar.multiselect("Age Group", options=present_ages, default=present_ages)

all_genders = sorted(merged_df["Gender"].unique())
sel_genders = st.sidebar.multiselect("Gender", options=all_genders, default=all_genders)

all_cats = sorted(merged_df["CourseCategory"].unique())
sel_cats = st.sidebar.multiselect("Course Category", options=all_cats, default=all_cats)

present_levels = [l for l in LEVEL_ORDER if l in merged_df["CourseLevel"].unique()]
sel_levels = st.sidebar.multiselect("Course Level", options=present_levels, default=present_levels)

all_types = sorted(merged_df["CourseType"].unique())
sel_types = st.sidebar.multiselect("Course Type", options=all_types, default=all_types)

min_dt, max_dt = merged_df["TransactionDate"].min().date(), merged_df["TransactionDate"].max().date()
date_range = st.sidebar.date_input("Enrollment Date Range", value=(min_dt, max_dt), min_value=min_dt, max_value=max_dt)

mask = (
    merged_df["AgeGroup"].isin(sel_ages)
    & merged_df["Gender"].isin(sel_genders)
    & merged_df["CourseCategory"].isin(sel_cats)
    & merged_df["CourseLevel"].isin(sel_levels)
    & merged_df["CourseType"].isin(sel_types)
)
if isinstance(date_range, (list, tuple)) and len(date_range) == 2:
    mask &= (merged_df["TransactionDate"].dt.date >= date_range[0]) & (merged_df["TransactionDate"].dt.date <= date_range[1])

df = merged_df.loc[mask].copy()
if df.empty:
    st.warning("No enrollments match your current filter selection. Adjust sidebar filters.")
    st.stop()

# --- KPI Row ---
total_enroll = len(df)
active_learners = df["UserID"].nunique()
avg_courses = total_enroll / active_learners
f_cnt = (df["Gender"] == "Female").sum()
m_cnt = (df["Gender"] == "Male").sum()
fm_ratio = f"{f_cnt / m_cnt:.2f}:1" if m_cnt > 0 else "N/A"
free_share = (df["CourseType"] == "Free").mean() * 100

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Total Enrollments", f"{total_enroll:,}")
k2.metric("Active Learners", f"{active_learners:,}")
k3.metric("Avg Courses / Active", f"{avg_courses:.2f}")
k4.metric("F:M Enrollment Ratio", fm_ratio)
k5.metric("Free Course Share", f"{free_share:.1f}%")

st.markdown("---")

tab1, tab2, tab3, tab4 = st.tabs([
    "Demographic Overview",
    "Course Category & Level",
    "Age & Gender Preferences",
    "Behavioral Insights & Data",
])

with tab1:
    c1, c2 = st.columns(2)
    with c1:
        age_counts = df["AgeGroup"].value_counts().reindex(present_ages).fillna(0).reset_index()
        age_counts.columns = ["AgeGroup", "Enrollments"]
        fig_age = px.bar(
            age_counts, x="AgeGroup", y="Enrollments", text="Enrollments",
            title="Enrollments by Age Group", color_discrete_sequence=[SECONDARY],
        )
        fig_age.update_traces(textposition="outside")
        st.plotly_chart(fig_age, use_container_width=True)

    with c2:
        g_counts = df["Gender"].value_counts().reset_index()
        g_counts.columns = ["Gender", "Enrollments"]
        fig_g = px.pie(
            g_counts, names="Gender", values="Enrollments", hole=0.45,
            title="Enrollment Share by Gender", color_discrete_sequence=[PRIMARY, ACCENT, TEAL],
        )
        st.plotly_chart(fig_g, use_container_width=True)

    fig_hist = px.histogram(
        df.drop_duplicates("UserID"), x="Age", nbins=21,
        title="Active Learner Age Distribution", color_discrete_sequence=[PRIMARY],
    )
    st.plotly_chart(fig_hist, use_container_width=True)

with tab2:
    c1, c2 = st.columns([1.35, 1])
    with c1:
        cat_counts = df["CourseCategory"].value_counts().sort_values(ascending=True).reset_index()
        cat_counts.columns = ["CourseCategory", "Enrollments"]
        cat_counts["PopIndex"] = (cat_counts["Enrollments"] / cat_counts["Enrollments"].mean() * 100).round(1)
        fig_cat = px.bar(
            cat_counts, y="CourseCategory", x="Enrollments", orientation="h",
            text=cat_counts.apply(lambda r: f"{int(r['Enrollments']):,} (Idx {r['PopIndex']})", axis=1),
            title="Course Category Popularity Index (100 = Mean)", color_discrete_sequence=[PRIMARY],
        )
        fig_cat.update_traces(textposition="outside")
        st.plotly_chart(fig_cat, use_container_width=True)

    with c2:
        lvl_counts = df["CourseLevel"].value_counts().reindex(present_levels).fillna(0).reset_index()
        lvl_counts.columns = ["CourseLevel", "Enrollments"]
        fig_lvl = px.bar(
            lvl_counts, x="CourseLevel", y="Enrollments", text="Enrollments",
            title="Enrollment by Course Level", color="CourseLevel",
            color_discrete_sequence=[SECONDARY, TEAL, ACCENT],
        )
        fig_lvl.update_traces(textposition="outside")
        st.plotly_chart(fig_lvl, use_container_width=True)

    tl_ct = pd.crosstab(df["CourseLevel"], df["CourseType"], normalize="index").mul(100).round(1)
    tl_m = tl_ct.reset_index().melt(id_vars="CourseLevel", var_name="CourseType", value_name="Share (%)")
    fig_tl = px.bar(
        tl_m, x="CourseLevel", y="Share (%)", color="CourseType", barmode="group",
        title="Free vs. Paid Course Share by Level (%)", color_discrete_sequence=[PRIMARY, ACCENT],
    )
    st.plotly_chart(fig_tl, use_container_width=True)

with tab3:
    hm_ct = pd.crosstab(df["AgeGroup"], df["CourseCategory"], normalize="index").reindex(present_ages).dropna(how="all").mul(100).round(1)
    fig_hm = px.imshow(
        hm_ct, text_auto=".1f", aspect="auto", color_continuous_scale="YlGn",
        title="Age Group × Course Category Heatmap (% within Age Group)",
        labels=dict(x="Course Category", y="Age Group", color="Share (%)"),
    )
    st.plotly_chart(fig_hm, use_container_width=True)

    c1, c2 = st.columns(2)
    with c1:
        gl_ct = pd.crosstab(df["Gender"], df["CourseLevel"], normalize="index").mul(100).round(1)
        gl_m = gl_ct.reset_index().melt(id_vars="Gender", var_name="CourseLevel", value_name="Share (%)")
        fig_gl = px.bar(
            gl_m, x="Gender", y="Share (%)", color="CourseLevel", barmode="stack",
            title="Course Level Share by Gender (%)", color_discrete_sequence=[SECONDARY, TEAL, ACCENT],
        )
        st.plotly_chart(fig_gl, use_container_width=True)
    with c2:
        gc_ct = pd.crosstab(df["Gender"], df["CourseCategory"], normalize="index").mul(100).round(1)
        gc_m = gc_ct.reset_index().melt(id_vars="Gender", var_name="CourseCategory", value_name="Share (%)")
        fig_gc = px.bar(
            gc_m, x="CourseCategory", y="Share (%)", color="Gender", barmode="group",
            title="Category Share by Gender (%)", color_discrete_sequence=[PRIMARY, ACCENT, TEAL],
        )
        fig_gc.update_xaxes(tickangle=28)
        st.plotly_chart(fig_gc, use_container_width=True)

with tab4:
    monthly = df.groupby("YearMonth").size().reset_index(name="Enrollments").sort_values("YearMonth")
    fig_trend = px.line(monthly, x="YearMonth", y="Enrollments", markers=True, title="Monthly Enrollment Trend", color_discrete_sequence=[PRIMARY])
    st.plotly_chart(fig_trend, use_container_width=True)

    uc = df.groupby("UserID").size().sort_values(ascending=False)
    top20_n = max(1, int(np.ceil(0.20 * len(uc))))
    top20_share = uc.iloc[:top20_n].sum() / len(df) * 100
    single_pct = (uc == 1).mean() * 100
    st.info(
        f"Top 20% of filtered active learners ({top20_n:,}) generate **{top20_share:.1f}%** of enrollments · "
        f"**{single_pct:.1f}%** completed exactly 1 course (median: {uc.median():.0f}, max: {uc.max()})."
    )

    st.subheader("Filtered Enrollment Records (Sample)")
    st.dataframe(df.head(200), use_container_width=True, hide_index=True)
