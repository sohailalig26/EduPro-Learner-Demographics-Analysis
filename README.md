# EduPro Learner Demographics & Course Enrollment Behavior Analysis

**Unified Mentor · Toronto Government Parks, Forestry & Recreation**

This submission package contains the complete descriptive analytics study built from the official `EduPro Online Platform.xlsx` dataset (3,000 learners, 60 courses, 60 instructors, and 10,000 enrollment transactions from January–December 2025).

## Package Contents

| File / Folder | Description |
| :--- | :--- |
| `EduPro_Research_Paper_Final.pdf` | 7-page research paper covering methodology, EDA, charts, insights, and recommendations |
| `EduPro_Executive_Summary_Final.pdf` | 2-page decision-ready executive brief for government stakeholders |
| `EduPro_Dataset_Analysis.xlsx` | Formula-linked workbook (`Executive_KPIs`, `Users`, `Teachers`, `Courses`, `Transactions`) with 53,055 validated formulas |
| `edupro_streamlit_app.py` | Interactive Streamlit analytics dashboard with age, gender, category, type, level, and date filters |
| `eda_analysis.py` | Standalone Python script reproducing core EDA summaries |
| `requirements.txt` | Python dependencies |
| `charts/` | 6 high-DPI Matplotlib PNG figures used in the reports |

## Key Findings Summary

- **Total Enrollments:** 10,000 across 3,000 active learners (100.0% activation; 3.33 avg courses/learner)
- **Age Profile:** Ages 15–35 only (mean 24.97, median 25.0); zero learners aged 36+
- **Gender Parity:** Female 5,078 (50.8%) vs. Male 4,922 (49.2%); F:M ratio **1.032:1**
- **Course Type & Level:** Free 6,403 (64.0%) vs. Paid 3,597 (36.0%); Advanced has the highest Paid share (42.3%)
- **Top Category:** Data Science (916 enrollments, Popularity Index 109.9)
- **Concentration:** Top 20% of learners generate **66.5%** of enrollments; **54.0%** take only 1 course

## How to Run the Live Streamlit Dashboard

```bash
pip install -r requirements.txt
streamlit run edupro_streamlit_app.py
```

To reproduce summary statistics from the terminal:

```bash
python3 eda_analysis.py
```
