"""Skill dictionary and skill extraction from job-ad text.

Each skill has a canonical name, a category, and regex patterns that find it in text.
Regex with word boundaries avoids false matches (e.g. "Java" inside "JavaScript").
"""
import re
from functools import lru_cache

# canonical name -> (category, [regex patterns])
SKILLS: dict[str, tuple[str, list[str]]] = {
    # Programming languages
    "Python": ("Programming", [r"\bpython\b"]),
    "Java": ("Programming", [r"\bjava\b(?!\s*script)"]),
    "JavaScript": ("Programming", [r"\bjavascript\b", r"\bjs\b"]),
    "TypeScript": ("Programming", [r"\btypescript\b"]),
    "C++": ("Programming", [r"\bc\+\+"]),
    "C#": ("Programming", [r"\bc#", r"\.net\b"]),
    "Go": ("Programming", [r"\bgolang\b", r"\bgo\b(?=\s*(,|/|und|and|or|oder)?\s*(rust|python|java|kotlin))"]),
    "PHP": ("Programming", [r"\bphp\b"]),
    "SQL": ("Programming", [r"\bsql\b"]),
    "Bash": ("Programming", [r"\bbash\b", r"\bshell[- ]?script"]),
    # Backend / web
    "Django": ("Backend", [r"\bdjango\b"]),
    "FastAPI": ("Backend", [r"\bfastapi\b"]),
    "Flask": ("Backend", [r"\bflask\b"]),
    "Spring": ("Backend", [r"\bspring( boot)?\b"]),
    "Node.js": ("Backend", [r"\bnode(\.js|js)?\b"]),
    "Laravel": ("Backend", [r"\blaravel\b"]),
    "React": ("Frontend", [r"\breact\b"]),
    "REST APIs": ("Backend", [r"\brest(ful)?\b", r"\bapi(s)?\b"]),
    # Data / AI
    "pandas": ("Data & AI", [r"\bpandas\b"]),
    "NumPy": ("Data & AI", [r"\bnumpy\b"]),
    "scikit-learn": ("Data & AI", [r"\bscikit[- ]learn\b", r"\bsklearn\b"]),
    "PyTorch": ("Data & AI", [r"\bpytorch\b"]),
    "TensorFlow": ("Data & AI", [r"\btensorflow\b"]),
    "Machine Learning": ("Data & AI", [r"\bmachine learning\b", r"\bml\b"]),
    "LLMs": ("Data & AI", [r"\bllms?\b", r"\blarge language models?\b", r"\bgenai\b", r"\bgenerative ai\b"]),
    "RAG": ("Data & AI", [r"\brag\b", r"\bretrieval[- ]augmented\b"]),
    "Power BI": ("Data & AI", [r"\bpower ?bi\b"]),
    "Spark": ("Data & AI", [r"\b(py)?spark\b"]),
    # Databases
    "PostgreSQL": ("Databases", [r"\bpostgres(ql)?\b"]),
    "MySQL": ("Databases", [r"\bmysql\b"]),
    "MongoDB": ("Databases", [r"\bmongo(db)?\b"]),
    # DevOps / Cloud
    "Docker": ("DevOps & Cloud", [r"\bdocker\b", r"\bcontainer(s|isierung)?\b"]),
    "Kubernetes": ("DevOps & Cloud", [r"\bkubernetes\b", r"\bk8s\b"]),
    "CI/CD": ("DevOps & Cloud", [r"\bci/cd\b", r"\bgithub actions\b", r"\bgitlab ci\b", r"\bjenkins\b"]),
    "Terraform": ("DevOps & Cloud", [r"\bterraform\b", r"\binfrastructure as code\b", r"\biac\b"]),
    "Ansible": ("DevOps & Cloud", [r"\bansible\b"]),
    "AWS": ("DevOps & Cloud", [r"\baws\b", r"\bamazon web services\b"]),
    "Azure": ("DevOps & Cloud", [r"\bazure\b"]),
    "GCP": ("DevOps & Cloud", [r"\bgcp\b", r"\bgoogle cloud\b"]),
    "Git": ("DevOps & Cloud", [r"\bgit\b"]),
    "Linux": ("Systems & Network", [r"\blinux\b", r"\bunix\b"]),
    "Windows Server": ("Systems & Network", [r"\bwindows server\b", r"\bactive directory\b"]),
    "Networking": ("Systems & Network", [
        r"\btcp/ip\b", r"\bnetzwerk", r"\bnetwork(ing)?\b", r"\bdns\b", r"\bvlan", r"\brouting\b",
    ]),
    "Monitoring": ("Systems & Network", [r"\bmonitoring\b", r"\bprometheus\b", r"\bgrafana\b"]),
    "IT Security": ("Systems & Network", [r"\bsecurity\b", r"\bsicherheit\b", r"\bfirewall"]),
}

# Phrases that signal German is required, and phrases that signal English is enough.
GERMAN_REQUIRED = [
    r"(sehr )?gute deutschkenntnisse", r"fließend(e)? deutsch", r"deutsch.{0,20}(c1|c2|fließend|verhandlungssicher)",
    r"fluent (in )?german", r"german.{0,15}(c1|c2|fluent|native)", r"business[- ]fluent german",
]
ENGLISH_OK = [r"english[- ]speaking (team|environment)", r"german (is )?(a plus|nice to have|not required)",
              r"no german required", r"working language (is )?english"]


@lru_cache(maxsize=None)
def _compiled() -> dict[str, re.Pattern]:
    return {name: re.compile("|".join(pats), re.IGNORECASE) for name, (_, pats) in SKILLS.items()}


def extract_skills(text: str) -> list[str]:
    """Return the canonical skills mentioned in `text`, in dictionary order."""
    text = text or ""
    return [name for name, rx in _compiled().items() if rx.search(text)]


def german_requirement(text: str) -> str:
    """Classify the German-language requirement of an ad: 'required', 'english_ok' or 'unclear'."""
    t = (text or "").lower()
    if any(re.search(p, t) for p in ENGLISH_OK):
        return "english_ok"
    if any(re.search(p, t) for p in GERMAN_REQUIRED):
        return "required"
    return "unclear"


def category_of(skill: str) -> str:
    return SKILLS[skill][0]
