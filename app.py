"""Streamlit dashboard.  Run:  streamlit run app.py"""
import pandas as pd
import streamlit as st

from jobanalyzer import analyze

st.set_page_config(page_title="Job-Ad Skill Analyzer", layout="wide")
st.title("Job-Ad Skill Analyzer")
st.caption("Which skills do tech Werkstudent and internship ads in Germany ask for?")

uploaded = st.sidebar.file_uploader("Job ads CSV (title, company, location, description[, role, url])", type="csv")
df = analyze.load_jobs(uploaded if uploaded else "data/sample_jobs.csv")
if not uploaded:
    st.sidebar.info("Showing the synthetic demo dataset.")

roles = sorted(df["role"].dropna().unique()) if "role" in df else []
chosen = st.sidebar.multiselect("Roles", roles, default=roles)
if roles:
    df = df[df["role"].isin(chosen)]

c1, c2, c3 = st.columns(3)
c1.metric("Ads", len(df))
c2.metric("German required", f"{(df['german'] == 'required').mean():.0%}")
c3.metric("English OK", f"{(df['german'] == 'english_ok').mean():.0%}")

st.subheader("Most requested skills")
freq = analyze.skill_frequency(df)
top_n = st.slider("Show top", 5, 30, 15)
st.bar_chart(freq.head(top_n).set_index("skills")["share_%"], horizontal=True)

if roles:
    st.subheader("Top skills per role")
    by_role = analyze.skill_frequency(df, by="role")
    st.dataframe(by_role.groupby("role").head(5), width="stretch", hide_index=True)

st.subheader("Match the ads against my skills")
mine = st.text_input("My skills (comma-separated)", "Python, Django, REST APIs, MySQL, Docker, Linux, Git, SQL, Bash")
matched = analyze.match_jobs(df, [s.strip() for s in mine.split(",") if s.strip()])
show = matched[["title", "company", "location", "german", "match_%", "missing_skills"]].copy()
show["missing_skills"] = show["missing_skills"].map(", ".join)
st.dataframe(show, width="stretch", hide_index=True)

missing = pd.Series([s for lst in matched["missing_skills"] for s in lst]).value_counts().head(8)
if not missing.empty:
    st.subheader("Skills to learn next")
    st.write("Most common skills in these ads that are not on your list:")
    st.bar_chart(missing)
