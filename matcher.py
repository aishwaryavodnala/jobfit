"""Core matching logic: compare a resume with a job description.

The score is explainable on purpose. It is a weighted sum of three parts:

  * required-skill coverage   (60%)  how many must-have skills the resume shows
  * preferred-skill coverage  (15%)  how many nice-to-have skills it shows
  * text similarity           (25%)  TF-IDF cosine similarity of the two texts

Every matched skill comes with the resume line that proves it, and every
missing skill is listed, so a candidate can see exactly why they got the score.
"""

import re
from dataclasses import dataclass, field, asdict

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from parsing import split_lines
from skills import SKILLS

WEIGHTS = {"required": 0.60, "preferred": 0.15, "similarity": 0.25}

# Headings that start the "nice to have" part of a job description.
PREFERRED_HEADINGS = re.compile(
    r"^(nice[- ]to[- ]have|preferred|bonus|good to have|plus(es)?|desirable)\b",
    re.IGNORECASE,
)
# Headings that start the "must have" part again.
REQUIRED_HEADINGS = re.compile(
    r"^(requirements?|required|must[- ]have|qualifications|what you.ll need|you have|skills)\b",
    re.IGNORECASE,
)
# Phrases inside a single line that mark that line as optional.
PREFERRED_INLINE = re.compile(r"\b(nice to have|preferred|is a plus|bonus|good to have)\b", re.IGNORECASE)


def _compile_patterns():
    patterns = {}
    for skill, aliases in SKILLS.items():
        parts = []
        for alias in aliases:
            if alias.startswith("(?"):  # already a regex
                parts.append(alias)
            else:
                parts.append(r"(?<![\w+#.])" + re.escape(alias) + r"(?![\w+#])")
        patterns[skill] = re.compile("|".join(parts), re.IGNORECASE)
    return patterns


PATTERNS = _compile_patterns()


def find_skills(text: str) -> dict[str, str]:
    """Return {skill: first line it appears on} for every skill in the text."""
    found = {}
    for line in split_lines(text):
        for skill, pattern in PATTERNS.items():
            if skill not in found and pattern.search(line):
                found[skill] = line
    return found


LIST_SEPARATOR = re.compile(r"^[\s,/]*(?:\b(?:and|or|and/or)\b)?[\s,/]*$", re.IGNORECASE)


def _or_groups(line: str) -> list[frozenset]:
    """Group skills on one line, treating "A, B or C" as a single any-of group.

    Skills are taken in the order they appear. Neighbours separated only by
    commas, slashes, "and" or "or" belong to the same list; a list that
    contains "or" or "/" becomes one group, otherwise each skill stands alone.
    """
    hits = []
    for skill, pattern in PATTERNS.items():
        m = pattern.search(line)
        if m:
            hits.append((m.start(), m.end(), skill))
    hits.sort()

    groups, run, run_is_or = [], [], False
    prev_end = None
    for start, end, skill in hits:
        between = line[prev_end:start] if prev_end is not None else None
        if run and between is not None and LIST_SEPARATOR.match(between):
            run.append(skill)
            run_is_or |= bool(re.search(r"\bor\b|/", between, re.IGNORECASE))
        else:
            groups += [frozenset(run)] if run_is_or else [frozenset([s]) for s in run]
            run, run_is_or = [skill], False
        prev_end = end
    groups += [frozenset(run)] if run_is_or else [frozenset([s]) for s in run]
    return groups


def split_job_skills(job_text: str) -> tuple[list[frozenset], list[frozenset]]:
    """Split the job's skills into required and preferred groups.

    Each group is a set of skills where any one is enough. A line like
    "Flask, FastAPI or Node.js" becomes one group of three, while a line with
    no "or" gives one group per skill.

    A group is preferred if it sits under a "nice to have" heading or its line
    says "preferred" / "is a plus". Anything else is required.
    """
    required, preferred = [], []
    in_preferred_section = False
    for line in split_lines(job_text):
        heading = line.rstrip(":").strip()
        if PREFERRED_HEADINGS.match(heading):
            in_preferred_section = True
        elif REQUIRED_HEADINGS.match(heading):
            in_preferred_section = False

        groups = _or_groups(line)
        if not groups:
            continue

        target = preferred if (in_preferred_section or PREFERRED_INLINE.search(line)) else required
        for group in groups:
            if group not in required and group not in preferred:
                target.append(group)
    return required, preferred


def text_similarity(a: str, b: str) -> float:
    """TF-IDF cosine similarity between two texts, from 0 to 1."""
    if not a.strip() or not b.strip():
        return 0.0
    vectors = TfidfVectorizer(stop_words="english", ngram_range=(1, 2)).fit_transform([a, b])
    return float(cosine_similarity(vectors[0], vectors[1])[0][0])


ACTION_VERBS = {
    "built", "developed", "designed", "implemented", "created", "trained", "led", "wrote",
    "improved", "reduced", "increased", "optimized", "optimised", "deployed", "automated",
    "analyzed", "analysed", "evaluated", "performed", "managed", "launched", "shipped",
    "migrated", "integrated", "refactored", "identified", "added", "served", "set",
}


def bullets_without_numbers(resume_text: str, limit: int = 5) -> list[str]:
    """Resume bullets that start with an action verb but give no number or result."""
    weak = []
    for line in split_lines(resume_text):
        words = line.split()
        if len(words) >= 5 and words[0].lower() in ACTION_VERBS and not re.search(r"\d", line):
            weak.append(line)
    return weak[:limit]


@dataclass
class MatchResult:
    score: int
    required_coverage: float
    preferred_coverage: float
    similarity: float
    matched: dict = field(default_factory=dict)      # skill -> resume line as evidence
    missing_required: list = field(default_factory=list)
    missing_preferred: list = field(default_factory=list)
    suggestions: list = field(default_factory=list)

    def to_dict(self):
        return asdict(self)


def _label(group: frozenset) -> str:
    return " or ".join(sorted(group))


def _coverage(groups: list[frozenset], have: set[str]) -> float:
    if not groups:
        return 1.0
    return sum(1 for g in groups if g & have) / len(groups)


def match(resume_text: str, job_text: str) -> MatchResult:
    resume_skills = find_skills(resume_text)
    required, preferred = split_job_skills(job_text)
    have = set(resume_skills)

    req_cov = _coverage(required, have)
    pref_cov = _coverage(preferred, have)
    sim = text_similarity(resume_text, job_text)

    score = (
        WEIGHTS["required"] * req_cov
        + WEIGHTS["preferred"] * pref_cov
        + WEIGHTS["similarity"] * min(sim / 0.5, 1.0)  # 0.5 cosine already counts as a strong match
    )

    missing_req = [_label(g) for g in required if not g & have]
    missing_pref = [_label(g) for g in preferred if not g & have]
    wanted = set().union(*required, *preferred) if (required or preferred) else set()

    suggestions = []
    for label in missing_req:
        suggestions.append(f"The job requires {label}. If you have used it, add a bullet that shows where.")
    for line in bullets_without_numbers(resume_text):
        suggestions.append(f'Add a number or result to: "{line[:90]}"')

    return MatchResult(
        score=round(score * 100),
        required_coverage=round(req_cov, 2),
        preferred_coverage=round(pref_cov, 2),
        similarity=round(sim, 2),
        matched={s: resume_skills[s] for s in sorted(wanted & have)},
        missing_required=missing_req,
        missing_preferred=missing_pref,
        suggestions=suggestions,
    )
