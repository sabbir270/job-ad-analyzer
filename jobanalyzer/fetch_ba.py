"""Optional: fetch job ads from the German Federal Employment Agency (Bundesagentur für Arbeit).

The Jobsuche API is public but unofficially documented (see https://jobsuche.api.bund.dev),
so endpoints can change. The search endpoint returns title, employer and location only;
descriptions must be added by you (or via the details page) before skill analysis is useful.

Usage:  python -m jobanalyzer.fetch_ba "Werkstudent DevOps" --where Deutschland --out data/ba_jobs.csv
"""
import argparse
import time

import pandas as pd
import requests

URL = "https://rest.arbeitsagentur.de/jobboerse/jobsuche-service/pc/v4/jobs"
HEADERS = {"X-API-Key": "jobboerse-jobsuche"}  # public client key used by the official website


def search(query: str, where: str = "Deutschland", pages: int = 2, size: int = 50) -> pd.DataFrame:
    rows = []
    for page in range(1, pages + 1):
        r = requests.get(URL, headers=HEADERS, timeout=20,
                         params={"was": query, "wo": where, "page": page, "size": size})
        r.raise_for_status()
        offers = r.json().get("stellenangebote", [])
        if not offers:
            break
        for o in offers:
            loc = o.get("arbeitsort", {})
            rows.append({
                "title": o.get("titel", ""),
                "company": o.get("arbeitgeber", ""),
                "location": loc.get("ort", ""),
                "description": "",
                "url": f"https://www.arbeitsagentur.de/jobsuche/jobdetail/{o.get('refnr', '')}",
                "published": o.get("aktuelleVeroeffentlichungsdatum", ""),
            })
        time.sleep(1)  # be polite to the API
    return pd.DataFrame(rows)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("query")
    p.add_argument("--where", default="Deutschland")
    p.add_argument("--pages", type=int, default=2)
    p.add_argument("--out", default="data/ba_jobs.csv")
    a = p.parse_args()
    df = search(a.query, a.where, a.pages)
    df.to_csv(a.out, index=False)
    print(f"Saved {len(df)} ads to {a.out}")
