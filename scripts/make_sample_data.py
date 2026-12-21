"""Generate a synthetic demo dataset (data/sample_jobs.csv) so the project runs out of the box.

The ads are artificial and only for testing the pipeline. Replace them with real ads you
collect (same columns) for meaningful results.
"""
import random
from pathlib import Path

import pandas as pd

random.seed(7)

ROLES = {
    "Backend": {
        "titles": ["Werkstudent Backend Development", "Working Student Software Engineer Backend",
                   "Praktikum Backend-Entwicklung", "Werkstudent Python Developer", "Intern Java Backend"],
        "skills": ["Python", "Django", "FastAPI", "Java", "Spring Boot", "REST APIs", "PostgreSQL", "MySQL",
                   "Docker", "Git", "SQL", "Node.js", "TypeScript", "MongoDB"],
        "tasks": ["develop and maintain REST APIs", "write unit and integration tests",
                  "design database schemas", "work on our microservices"],
    },
    "DevOps": {
        "titles": ["Werkstudent DevOps", "Working Student Cloud Engineering", "Praktikum Cloud & DevOps",
                   "Werkstudent Platform Engineering", "Intern Site Reliability Engineering"],
        "skills": ["Docker", "Kubernetes", "Terraform", "Ansible", "AWS", "Azure", "GCP", "CI/CD",
                   "GitHub Actions", "Linux", "Bash", "Python", "Prometheus", "Grafana", "Git"],
        "tasks": ["automate our CI/CD pipelines", "manage cloud infrastructure as code",
                  "improve monitoring and alerting", "containerize applications"],
    },
    "Data/AI": {
        "titles": ["Werkstudent Data Science", "Working Student Machine Learning", "Praktikum Data Analytics",
                   "Werkstudent AI Engineering", "Intern Data Engineering"],
        "skills": ["Python", "pandas", "NumPy", "scikit-learn", "PyTorch", "TensorFlow", "SQL",
                   "machine learning", "LLMs", "RAG", "Spark", "Power BI", "Docker"],
        "tasks": ["build machine learning models", "analyze large datasets",
                  "develop LLM-based prototypes", "create dashboards and reports"],
    },
    "Network/SysAdmin": {
        "titles": ["Werkstudent IT-Administration", "Working Student Network Engineering",
                   "Praktikum IT-Infrastruktur", "Werkstudent System Administration", "Intern IT Operations"],
        "skills": ["Linux", "Windows Server", "Active Directory", "TCP/IP", "DNS", "VLAN", "routing",
                   "firewall", "Bash", "PowerShell", "monitoring", "network security"],
        "tasks": ["support our IT infrastructure", "administer Linux and Windows servers",
                  "configure network components", "monitor systems and solve incidents"],
    },
}
COMPANIES = ["Nordlicht Software GmbH", "Datenwerk AG", "CloudBay GmbH", "Fränkische Systems GmbH",
             "Mainfeld Analytics", "Rheinstack GmbH", "Isar Robotics", "Elbe Logistics IT", "Spree Labs"]
CITIES = ["Berlin", "Munich", "Hamburg", "Nuremberg", "Frankfurt", "Cologne", "Remote", "Stuttgart", "Bamberg"]
LANG = ["Fluent English required, German is a plus.", "Sehr gute Deutschkenntnisse (C1) und gute Englischkenntnisse.",
        "We work in an English-speaking team.", "Fluent German and English required.", "Good English skills."]


def make(n_per_role: int = 30) -> pd.DataFrame:
    rows = []
    for role, spec in ROLES.items():
        for i in range(n_per_role):
            skills = random.sample(spec["skills"], k=random.randint(3, 6))
            tasks = random.sample(spec["tasks"], k=2)
            title = random.choice(spec["titles"])
            company = random.choice(COMPANIES)
            desc = (f"As a {title.split(' ', 1)[1] if ' ' in title else title} you will {tasks[0]} and {tasks[1]}. "
                    f"Your profile: student in computer science or similar, experience with {', '.join(skills)}. "
                    f"{random.choice(LANG)} 15-20 hours per week.")
            rows.append({"title": f"{title} ({i + 1})", "company": company, "location": random.choice(CITIES),
                         "description": desc, "role": role, "url": ""})
    return pd.DataFrame(rows).sample(frac=1, random_state=1).reset_index(drop=True)


if __name__ == "__main__":
    out = Path(__file__).resolve().parents[1] / "data" / "sample_jobs.csv"
    make().to_csv(out, index=False)
    print(f"Wrote {out}")
