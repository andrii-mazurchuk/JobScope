# job-analytics

Job market analytics pipeline built on JobSpy:
1) Load config (YAML)
2) Scrape jobs (JobSpy)
3) Save all jobs into **one raw dataset**
4) Run analytics modules (scalable; starts with skills)
5) Save processed dataset(s)

## Install

```bash
git clone <YOUR_GITHUB_REPO_URL>
cd job-analytics

python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

pip install -e ".[dev]"