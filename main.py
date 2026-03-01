import csv
import re
import pandas as pd
from jobspy import scrape_jobs  # pip install -U python-jobspy


MCP_JOB_TITLES = [
    # Direct MCP roles
    "MCP Engineer",
    "Model Context Protocol Engineer",
    "MCP Software Engineer",
    "MCP Backend Engineer",
    "MCP Platform Engineer",

    # AI Infrastructure / Platform
    "AI Infrastructure Engineer",
    "AI Platform Engineer",
    "AI Systems Engineer",
    "AI Backend Engineer",
    "AI Infrastructure Developer",
    "AI Systems Developer",

    # Agent & LLM ecosystem
    "AI Agent Engineer",
    "AI Agent Developer",
    "Agent Systems Engineer",
    "Agent Platform Engineer",
    "LLM Engineer",
    "LLM Platform Engineer",
    "LLM Infrastructure Engineer",
    "Generative AI Engineer",
    "GenAI Engineer",

    # Applied AI engineering
    "AI Engineer",
    "Artificial Intelligence Engineer",
    "Applied AI Engineer",
    "AI Application Engineer",

    # Backend roles mentioning MCP/Agents
    "Backend Engineer AI",
    "Backend Engineer LLM",
    "Backend Software Engineer AI",
    "AI Backend Software Engineer",
    "Python AI Engineer",

    # Full stack AI roles
    "Full Stack AI Engineer",
    "LLM Full Stack Engineer",
    "AI Full Stack Developer",

    # Platform & tooling
    "Developer Tools Engineer AI",
    "AI Integration Engineer",
    "AI Automation Engineer",
    "AI Solutions Engineer",

    # Enterprise naming variants
    "Machine Learning Platform Engineer",
    "ML Platform Engineer",
    "AI Enablement Engineer",
    "AI Runtime Engineer",
    "AI Systems Platform Engineer"
]
for job in MCP_JOB_TITLES:

# --- 1) Collect jobs (start reliable: indeed + glassdoor) ---
    jobs = scrape_jobs(
        site_name=["indeed", "linkedin"],   # add "linkedin" later if you want
        search_term='("Data analyst" OR "data scientist" OR "applied scientist")',
        location="Poland",                   # you can narrow: "Warsaw, Poland"
        results_wanted=200,
        hours_old=24 * 14,                   # last 14 days
        country_indeed="Poland",             # supported by Indeed/Glassdoor list
        description_format="markdown",
        # linkedin_fetch_description=True,   # only if you enable linkedin in site_name
        # proxies=["user:pass@host:port"],   # if you hit 429 / blocking
    )

# Expected columns include title/company/job_url/description, etc. (varies by site)
    jobs.to_csv(f"data\\{job}_analysis.csv", quoting=csv.QUOTE_NONNUMERIC, escapechar="\\", index=False)

    # --- 2) Build canonical text for extraction ---
    jobs["canonical_text"] = (
        jobs.get("title", "").fillna("").astype(str)
        + "\n"
        + jobs.get("description", "").fillna("").astype(str)
)

# --- 3) Simple skill dictionary + alias normalization ---
# ALIASES = {
#     "python": ["python"],
#     "sql": ["sql", "postgresql", "postgres", "mysql", "tsql"],
#     "pandas": ["pandas"],
#     "excel": ["excel"],
#     "PowerBi": ["PowerBi", "powerbi", "Power-BI","Power-Bi", "power bi"],
#     "numpy": ["numpy"],
#     "scikit-learn": ["scikit-learn", "sklearn", "scikit learn"],
#     "pytorch": ["pytorch", "torch"],
#     "tensorflow": ["tensorflow", "tf"],
#     "xgboost": ["xgboost"],
#     "lightgbm": ["lightgbm", "lgbm"],
#     "docker": ["docker"],
#     "kubernetes": ["kubernetes", "k8s"],
#     "mlflow": ["mlflow"],
#     "airflow": ["airflow"],
#     "spark": ["spark", "pyspark"],
#     "aws": ["aws", "amazon web services"],
#     "gcp": ["gcp", "google cloud"],
#     "azure": ["azure"],
#     "transformers": ["transformers", "huggingface"],
#     "llm": ["llm", "large language model", "large language models"],
# }


ALIASES = {

    # ---------- MCP CORE ----------
    "Model Context Protocol": [
        "MCP",
        "MCP servers",
        "Model Context Protocol servers",
        "MCP tooling",
        "MCP integrations",
        "FastMCP",
        "MCP client development"
    ],

    # ---------- LLM ECOSYSTEM ----------
    "Large Language Models": [
        "LLM",
        "LLM engineering",
        "GenAI",
        "Generative AI",
        "Foundation models",
        "AI models integration"
    ],

    "LLM APIs": [
        "OpenAI API",
        "Anthropic API",
        "Claude API",
        "AI API integration",
        "model APIs"
    ],

    "Agent Systems": [
        "AI agents",
        "agentic systems",
        "agent architecture",
        "agent workflows",
        "autonomous agents",
        "multi-agent systems"
    ],

    # ---------- AGENT FRAMEWORKS ----------
    "Agent Frameworks": [
        "LangChain",
        "LangGraph",
        "AutoGen",
        "CrewAI",
        "Semantic Kernel",
        "agent orchestration frameworks"
    ],

    # ---------- PROGRAMMING ----------
    "Python": [
        "Python development",
        "Python backend",
        "Python async",
        "asyncio"
    ],

    "TypeScript": [
        "Node.js",
        "JavaScript backend",
        "TS backend"
    ],

    # ---------- BACKEND ----------
    "Backend Development": [
        "API development",
        "REST APIs",
        "backend services",
        "microservices",
        "service architecture"
    ],

    "API Integration": [
        "third-party integrations",
        "service integration",
        "external APIs",
        "tool integrations"
    ],

    # ---------- DATA & CONTEXT ----------
    "Vector Databases": [
        "vector DB",
        "embedding database",
        "semantic search",
        "RAG",
        "retrieval augmented generation",
        "pgvector",
        "Qdrant",
        "Pinecone"
    ],

    "Databases": [
        "PostgreSQL",
        "SQL",
        "NoSQL",
        "database integration"
    ],

    # ---------- CLOUD & INFRA ----------
    "Cloud Platforms": [
        "AWS",
        "Azure",
        "GCP",
        "cloud infrastructure",
        "cloud-native"
    ],

    "Containers": [
        "Docker",
        "containerization",
        "OCI containers"
    ],

    "Kubernetes": [
        "K8s",
        "container orchestration"
    ],

    # ---------- SYSTEM DESIGN ----------
    "Distributed Systems": [
        "scalable systems",
        "high availability",
        "event-driven architecture",
        "system architecture"
    ],

    # ---------- ASYNC & PERFORMANCE ----------
    "Async Programming": [
        "async",
        "concurrency",
        "parallel processing",
        "non-blocking IO"
    ],

    "Performance Optimization": [
        "latency optimization",
        "scaling",
        "throughput optimization",
        "cost optimization"
    ],

    # ---------- OBSERVABILITY ----------
    "Observability": [
        "monitoring",
        "logging",
        "metrics",
        "OpenTelemetry",
        "tracing"
    ],

    # ---------- SECURITY ----------
    "Security Engineering": [
        "authentication",
        "authorization",
        "IAM",
        "access control",
        "secure APIs",
        "least privilege"
    ],

    # ---------- DEVOPS ----------
    "DevOps": [
        "CI/CD",
        "deployment pipelines",
        "infrastructure as code",
        "automation"
    ],

    # ---------- AI WORKFLOW ----------
    "Prompt Engineering": [
        "prompt design",
        "prompt optimization",
        "LLM prompting"
    ],

    "Error Handling": [
        "failure recovery",
        "resilience",
        "retry logic"
    ]
}


def extract_skills(text: str) -> set[str]:
    t = (text or "").lower()
    found = set()
    for canonical, variants in ALIASES.items():
        for v in variants:
            # word-boundary-ish match
            if re.search(rf"(?<!\w){re.escape(v.lower())}(?!\w)", t):
                found.add(canonical)
                break
    return found

rows = []
i=0
for job in MCP_JOB_TITLES:
    print(f"iteration {i}|{len(MCP_JOB_TITLES)}")
    i+=1
    df = pd.read_csv(f"data\\{job}_analysis.csv")
    df["canonical_text"] = (
            df.get("title", "").fillna("").astype(str)
            + "\n"
            + df.get("description", "").fillna("").astype(str)
    )
    for _, row in df.iterrows():
        skills = extract_skills(row["canonical_text"])
        for s in skills:
            rows.append(s)

counts = pd.Series(rows).value_counts()
print("\nTop skills:")
print(counts.head(30))

