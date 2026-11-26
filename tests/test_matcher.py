from matcher import find_skills, match, split_job_skills, text_similarity


def test_aliases_map_to_one_skill():
    found = find_skills("Worked with Postgres and sklearn")
    assert "PostgreSQL" in found
    assert "scikit-learn" in found


def test_no_false_matches_on_common_words():
    found = find_skills("I want to go and rest, then express my ideas in c-suite talks")
    assert "Go" not in found
    assert "REST APIs" not in found
    assert "Express" not in found
    assert "C" not in found


def test_c_and_cpp_are_different():
    assert "C" in find_skills("Languages: C, Python")
    found = find_skills("Languages: C++")
    assert "C++" in found and "C" not in found


def test_evidence_is_the_line_that_mentions_the_skill():
    found = find_skills("Intro line\n- Built REST APIs in Flask")
    assert found["Flask"] == "Built REST APIs in Flask"


def test_nice_to_have_section_is_preferred():
    job = "Requirements:\n- Python\nNice to have:\n- Docker\n- React"
    required, preferred = split_job_skills(job)
    assert required == [frozenset({"Python"})]
    assert set(preferred) == {frozenset({"Docker"}), frozenset({"React"})}


def test_inline_preferred_phrase():
    required, preferred = split_job_skills("- Python\n- AWS is a plus")
    assert frozenset({"AWS"}) in preferred and frozenset({"Python"}) in required


def test_or_means_any_one_is_enough():
    required, _ = split_job_skills("- REST APIs with Flask, FastAPI or Node.js")
    assert frozenset({"Flask", "FastAPI", "Node.js"}) in required
    r = match("Built REST APIs in Flask", "- REST APIs with Flask, FastAPI or Node.js")
    assert r.missing_required == []


def test_weak_bullets_need_an_action_verb():
    from matcher import bullets_without_numbers
    text = "Relevant coursework: DBMS, OOP, Algorithms and more\nBuilt a web app for the lab team\nBuilt a web app for 40 users"
    assert bullets_without_numbers(text) == ["Built a web app for the lab team"]


def test_similarity_bounds():
    assert text_similarity("", "anything") == 0.0
    assert text_similarity("flask api python", "flask api python") > 0.99


def test_full_match_on_sample(sample_texts):
    resume, job = sample_texts
    r = match(resume, job)
    assert 0 <= r.score <= 100
    assert "Flask" in r.matched and "PostgreSQL" in r.missing_required
    assert any("LLMs" in m for m in r.missing_preferred)
    assert any("PostgreSQL" in s for s in r.suggestions)


def test_perfect_resume_scores_higher_than_empty_one(sample_texts):
    _, job = sample_texts
    strong = match(job, job).score
    weak = match("I like painting and long walks.", job).score
    assert strong > 90 and weak < 20
