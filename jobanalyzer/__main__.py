"""Command line interface.

python -m jobanalyzer stats    data/sample_jobs.csv [--by role]
python -m jobanalyzer match    data/sample_jobs.csv --skills "Python,Django,Docker,Linux"
python -m jobanalyzer evaluate data/sample_jobs.csv
python -m jobanalyzer train    data/sample_jobs.csv
"""
import argparse

import pandas as pd

from . import analyze, classify


def main() -> None:
    p = argparse.ArgumentParser(prog="jobanalyzer")
    p.add_argument("command", choices=["stats", "match", "evaluate", "train"])
    p.add_argument("csv")
    p.add_argument("--by", default=None, help="group statistics by a column, e.g. role")
    p.add_argument("--skills", default="", help="comma-separated list of your skills (for match)")
    p.add_argument("--top", type=int, default=15)
    a = p.parse_args()

    df = analyze.load_jobs(a.csv)
    pd.set_option("display.width", 160, "display.max_colwidth", 60)

    if a.command == "stats":
        print(f"{len(df)} ads | German: {df['german'].value_counts().to_dict()}\n")
        freq = analyze.skill_frequency(df, by=a.by)
        print(freq.groupby(a.by).head(a.top).to_string(index=False) if a.by else freq.head(a.top).to_string(index=False))
    elif a.command == "match":
        skills = [s.strip() for s in a.skills.split(",") if s.strip()]
        res = analyze.match_jobs(df, skills)
        print(res[["title", "company", "german", "match_%", "missing_skills"]].head(a.top).to_string(index=False))
    elif a.command == "evaluate":
        print(classify.evaluate(df))
    elif a.command == "train":
        classify.train(df)
        print("Model saved to models/role_classifier.joblib")


if __name__ == "__main__":
    main()
