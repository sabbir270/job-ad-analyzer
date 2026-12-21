"""Load job ads and compute skill statistics with pandas."""
from pathlib import Path

import pandas as pd

from .skills import category_of, extract_skills, german_requirement

REQUIRED_COLUMNS = ["title", "company", "location", "description"]


def load_jobs(path: str | Path) -> pd.DataFrame:
    """Read a CSV of job ads and add derived columns (skills, German requirement)."""
    df = pd.read_csv(path)
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"CSV is missing columns: {missing}")
    df = df.dropna(subset=["title"]).drop_duplicates(subset=["title", "company"]).reset_index(drop=True)
    df["description"] = df["description"].fillna("")
    text = df["title"] + " " + df["description"]
    df["skills"] = text.map(extract_skills)
    df["german"] = text.map(german_requirement)
    return df


def skill_frequency(df: pd.DataFrame, by: str | None = None) -> pd.DataFrame:
    """Share of ads mentioning each skill, overall or per group (e.g. by='role')."""
    exploded = df[["skills"] + ([by] if by else [])].explode("skills").dropna(subset=["skills"])
    if by:
        counts = exploded.groupby([by, "skills"]).size().rename("ads").reset_index()
        totals = df.groupby(by).size().rename("total")
        counts = counts.join(totals, on=by)
    else:
        counts = exploded.groupby("skills").size().rename("ads").reset_index()
        counts["total"] = len(df)
    counts["share_%"] = (100 * counts["ads"] / counts["total"]).round(1)
    counts["category"] = counts["skills"].map(category_of)
    sort = [by, "share_%"] if by else ["share_%"]
    return counts.sort_values(sort, ascending=[True, False] if by else False).drop(columns="total").reset_index(drop=True)


def match_jobs(df: pd.DataFrame, my_skills: list[str]) -> pd.DataFrame:
    """Score each ad by how many of its skills you have (0-100) and list the missing ones."""
    mine = {s.lower() for s in my_skills}

    def score(skills: list[str]) -> tuple[float, list[str]]:
        if not skills:
            return 0.0, []
        missing = [s for s in skills if s.lower() not in mine]
        return round(100 * (len(skills) - len(missing)) / len(skills), 1), missing

    out = df.copy()
    out[["match_%", "missing_skills"]] = out["skills"].apply(lambda s: pd.Series(score(s)))
    return out.sort_values("match_%", ascending=False).reset_index(drop=True)
