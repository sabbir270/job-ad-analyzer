import pandas as pd
import pytest

from jobanalyzer import analyze, classify
from jobanalyzer.skills import extract_skills, german_requirement


@pytest.mark.parametrize("text, expected, not_expected", [
    ("Experience with Java and Spring Boot", ["Java", "Spring"], ["JavaScript"]),
    ("JavaScript, TypeScript and React", ["JavaScript", "TypeScript", "React"], ["Java"]),
    ("C++ or C# (.NET) developer", ["C++", "C#"], []),
    ("Docker, Kubernetes (k8s) and GitHub Actions", ["Docker", "Kubernetes", "CI/CD"], []),
    ("Kenntnisse in Netzwerktechnik und Linux", ["Networking", "Linux"], []),
])
def test_extract_skills(text, expected, not_expected):
    found = extract_skills(text)
    for s in expected:
        assert s in found
    for s in not_expected:
        assert s not in found


@pytest.mark.parametrize("text, expected", [
    ("Sehr gute Deutschkenntnisse erforderlich", "required"),
    ("Fluent German and English required", "required"),
    ("We work in an English-speaking team", "english_ok"),
    ("German is a plus", "english_ok"),
    ("Python experience", "unclear"),
])
def test_german_requirement(text, expected):
    assert german_requirement(text) == expected


@pytest.fixture
def jobs(tmp_path):
    df = pd.DataFrame({
        "title": ["Werkstudent DevOps", "Werkstudent Data", "Werkstudent Backend"],
        "company": ["A", "B", "C"],
        "location": ["Berlin", "Remote", "Munich"],
        "description": ["Docker, AWS, Linux", "Python, pandas, SQL", "Python, Django, Docker"],
    })
    path = tmp_path / "jobs.csv"
    df.to_csv(path, index=False)
    return analyze.load_jobs(path)


def test_skill_frequency(jobs):
    freq = analyze.skill_frequency(jobs).set_index("skills")
    assert freq.loc["Docker", "ads"] == 2
    assert freq.loc["Docker", "share_%"] == pytest.approx(66.7)


def test_match_jobs(jobs):
    res = analyze.match_jobs(jobs, ["python", "Django", "Docker"])
    assert res.iloc[0]["title"] == "Werkstudent Backend"
    assert res.iloc[0]["match_%"] == 100.0
    assert "AWS" in res[res.title == "Werkstudent DevOps"].iloc[0]["missing_skills"]


def test_missing_columns(tmp_path):
    path = tmp_path / "bad.csv"
    pd.DataFrame({"title": ["x"]}).to_csv(path, index=False)
    with pytest.raises(ValueError):
        analyze.load_jobs(path)


def test_classifier_learns_roles():
    df = analyze.load_jobs("data/sample_jobs.csv")
    model = classify.build_pipeline().fit(df["title"] + " " + df["description"], df["role"])
    new = pd.DataFrame({"title": ["Werkstudent"], "description": ["Kubernetes, Terraform and CI/CD pipelines"]})
    assert classify.predict(model, new).iloc[0] == "DevOps"
