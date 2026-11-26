# JobFit — resume-to-job matcher

JobFit tells you how well your resume fits a job description, and **why**. Upload your resume (PDF or text), paste a job description, and you get:

- a **fit score out of 100**, broken into parts you can check
- every skill you match, with **the exact resume line that proves it**
- the required and nice-to-have skills you're missing
- suggestions: skills to add, and bullets that need a number or result

![Result page](screenshot_result.png)

## Run it

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py                   # open http://127.0.0.1:5000
```

Run the tests:

```bash
pip install pytest reportlab
python -m pytest -q
```

## How the score works

```
score = 60% × required-skill coverage
      + 15% × preferred-skill coverage
      + 25% × text similarity (TF-IDF cosine, capped at 0.5 = full marks)
```

1. **Skill extraction** (`skills.py`, `matcher.find_skills`). There's a taxonomy of about 60 skills, each with aliases, so "Postgres", "PostgreSQL" and "psql" all count as one skill. Matching uses word boundaries, so "rest" in "the rest of" isn't read as REST APIs, and "C" doesn't match inside "C++".
2. **Required vs preferred** (`matcher.split_job_skills`). The job description is read line by line. A skill is *preferred* if it sits under a heading like "Nice to have" or "Preferred", or if its line says "is a plus". Otherwise it's *required*.
3. **"Or" lists** (`matcher._or_groups`). "Flask, FastAPI or Node.js" means any one of them is enough, so those skills become one group. "REST APIs with Flask" needs both, so they stay separate. Skills are grouped by looking only at the text *between* them: commas, slashes, "and", "or".
4. **Text similarity**. This is TF-IDF with word pairs (bigrams) and cosine similarity. It catches overlap the skill list misses, such as domain words.
5. **Suggestions**. It lists each missing required skill. It also flags bullets that start with an action verb but have no number, since recruiters look for results.

Every match is saved in SQLite, and the History page ranks the jobs you've checked by score.

## API

```bash
curl -X POST http://127.0.0.1:5000/api/match \
  -H "Content-Type: application/json" \
  -d '{"job_title": "SWE Intern", "resume": "Built REST APIs in Flask...", "job": "Requirements: Python, Flask..."}'
```

It returns the score, its breakdown, the matched skills with evidence, the missing skills and the suggestions as JSON.

## Project layout

| File | What it does |
|---|---|
| `app.py` | Flask app factory, routes, JSON API, file uploads (5 MB limit) |
| `matcher.py` | Skill extraction, required/preferred split, "or" groups, scoring |
| `skills.py` | Skill taxonomy and aliases |
| `parsing.py` | PDF-to-text with pypdf, text cleanup |
| `db.py` | SQLite storage for match history |
| `tests/` | 16 pytest tests: matcher logic, API, PDF upload flow |

## Design choices

- **Explainable over clever.** A single similarity number can't tell a candidate what to fix. Splitting the score into parts and showing the evidence line makes every point traceable.
- **Rules plus a statistical signal.** Skill rules are precise but miss synonyms they don't know. TF-IDF covers some of that, and it's weighted lower because it's noisier.
- **No external API needed.** Everything runs locally, so the app is free, fast and private.

## Next steps

- Use an LLM (or sentence embeddings) to rewrite a weak bullet for a specific job, and to match skills the taxonomy doesn't know.
- Read years of experience ("3+ years of Python") and compare against the resume.
- Ship it with Docker and deploy it on Render or Railway.
