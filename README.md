# job-analytics

Job market analytics pipeline built on **JobSpy**.

The project allows you to:

1. Load configuration from YAML
2. Scrape jobs from multiple job boards
3. Save all results into **one raw dataset**
4. Run scalable analytics modules (starting with skills analysis)
5. Save processed datasets for further analysis

Designed for:
- reproducible analytics
- extensibility
- notebook experimentation
- CLI automation

---

# Installation

```bash
git clone <YOUR_GITHUB_REPO_URL>
cd job-analytics

python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate

pip install -e ".[dev]"
````

---

# Quickstart

Copy example config:

```bash
cp examples/config.example.yaml config.yaml
```

Run full pipeline:

```bash
job-analytics run -c config.yaml
```

---

# CLI Commands

## Run everything

```bash
job-analytics run -c config.yaml
```

Pipeline:

```
config → scrape → raw dataset → analytics → processed datasets
```

---

## Scrape only

```bash
job-analytics scrape -c config.yaml
```

Creates raw dataset without analytics.

---

## Analyze existing dataset

```bash
job-analytics analyze -c config.yaml --input data/raw/jobs_raw_<runid>.csv
```

Useful when experimenting without re-scraping.

---

# Output Structure

All outputs go into `data/` (ignored by git).

```
data/
├── raw/
│   jobs_raw_<runid>.csv
│
├── processed/
│   skills_per_job_<runid>.csv
│   skills_summary_<runid>.csv
│
└── runs/
    run_<runid>/
        config_used.yaml
        metadata.json
        run.log
```

Each run is reproducible.

---

# Configuration

Start from:

```
examples/config.example.yaml
```

Main sections:

## search

JobSpy scraping parameters.

```yaml
search:
  site_name: ["indeed"]
  location: "Poland"
  results_wanted: 50
  hours_old: 72
```

---

## titles

Job titles to search.

```yaml
titles:
  - "Data Engineer"
  - "Backend Engineer"
```

---

## output

Controls file locations and formats.

```yaml
output:
  raw_format: csv
  processed_format: csv
```

---

## analytics

Enable analytics modules.

```yaml
analytics:
  enabled: ["skills"]
```

---

# Skills Analytics

The skills module scans job descriptions and produces:

### `skills_per_job`

Binary skill indicators per job posting.

### `skills_summary`

Top skills ranked by frequency and share.

---

# Custom Skill Catalogs (Industries)

Skills are organized into **Skill Catalogs**.

A catalog represents skills for a specific industry:

Examples:

* software_engineering
* data_engineering
* fintech
* gamedev
* ai_ml

You can create your own industry catalog.

---

## Step 1 — Generate a catalog using AI

Use the prompt below with ChatGPT or another LLM.

---

## ⭐ Skill Catalog Generator Prompt

Copy everything below and replace the INDUSTRY description.

```
Create a Python Skill Catalog class for a job analytics system.

GOAL:
Define skills for a specific industry using a structured catalog.

OUTPUT REQUIREMENTS:
- Output ONLY valid Python code.
- No explanations.
- No markdown.
- No comments except minimal docstring at top.
- The file must be immediately usable.

STRUCTURE:
Use this exact structure:

from .base import Skill, SkillCatalog

CATALOG_NAME = SkillCatalog(
    name="<snake_case_industry_name>",
    skills=[
        Skill("skill_name", ["alias1", "alias2"]),
    ],
)

RULES:
1. Use snake_case for catalog name.
2. Include 20–40 relevant industry skills.
3. Each Skill must contain:
   - canonical skill name (lowercase)
   - list of realistic aliases or common variations.
4. Prefer concise aliases (technologies, tools, frameworks, standards).
5. Avoid duplicates or overly generic words.
6. Keep skills focused on professional job descriptions.
7. Use regex-safe aliases where needed (example: "c\\+\\+").
8. Skills should reflect what recruiters actually list in job postings.

INDUSTRY:
<PUT INDUSTRY DESCRIPTION HERE>
```

Example industry description:

```
Game development industry focusing on gameplay programming, engines, graphics, and multiplayer systems.
```

---

## Step 2 — Save the generated file

Place the generated file into:

```
src/job_analytics/analytics/skill_catalog/
```

Example:

```
skill_catalog/gamedev.py
```

---

## Step 3 — Register the catalog

Open:

```
skill_catalog/registry.py
```

Add import:

```python
from .gamedev import GAMEDEV
```

Register:

```python
CATALOGS["gamedev"] = GAMEDEV
```

---

## Step 4 — Enable in config

```yaml
analytics:
  enabled: ["skills"]
  modules:
    skills:
      catalog: "gamedev"
```

Run pipeline again:

```bash
job-analytics run -c config.yaml
```

Your custom industry skills are now active.

---

# Notebook Workflow (Recommended)

Use:

```
examples/notebooks/run_pipeline.ipynb
```

Workflow:

1. Scrape once
2. Modify analytics code
3. Re-run analysis cells only
4. Avoid repeated scraping

Ideal for experimentation.

---

# Development

Run tests:

```bash
pytest -q
```

---

# Scraping Notes

Job boards may rate-limit scraping.

If scraping fails:

* reduce `results_wanted`
* lower `hours_old`
* try different job boards
* use proxies (especially stricter platforms)

---

# Project Philosophy

This project separates:

```
Data collection
↓
Normalization
↓
Analytics modules
↓
Industry skill catalogs
```

This allows the system to grow into a reusable analytics platform instead of a single script.

---

# License

MIT License

```

---

✅ This README now:

- teaches users how to extend your system safely
- enables AI-assisted catalog creation
- explains architecture implicitly
- makes your repo feel production-grade

---

If you want, next I can give you a **“final polish checklist before publishing”** (5-minute pass that dramatically improves how professional the repo looks to recruiters or open-source users).
```
