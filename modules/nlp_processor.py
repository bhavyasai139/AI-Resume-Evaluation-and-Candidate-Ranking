"""
modules/nlp_processor.py
Text preprocessing, skill extraction, and normalization using NLP techniques.
"""
import re
import string
from config import SKILL_ALIASES, ROLE_SKILLS

# ── Safe NLTK import ──────────────────────────────────────────────────────────
try:
    from nltk.corpus import stopwords
    from nltk.stem import WordNetLemmatizer
    from nltk.corpus import wordnet
    STOP_WORDS = set(stopwords.words("english"))
    wordnet.ensure_loaded()  # no runtime downloads
    _lemmatizer = WordNetLemmatizer()
    _USE_NLTK = True
except Exception:
    STOP_WORDS = {"the", "a", "an", "is", "in", "of", "to", "and", "or", "for"}
    _USE_NLTK = False


# ─────────────────────────────────────────────────────────────────────────────
def clean_text(text: str) -> str:
    """Lowercase, remove punctuation, collapse whitespace."""
    text = text.lower()
    text = re.sub(r"[^\w\s\.\+\#]", " ", text)   # keep . + # for C#, C++, etc.
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def normalize_skill(skill: str) -> str:
    """Apply alias map to standardise skill names."""
    s = skill.lower().strip()
    return SKILL_ALIASES.get(s, s)


def extract_skills(cleaned_text: str, required_skills: list[str]) -> list[str]:
    """
    Find which required skills appear in the cleaned resume text.
    Uses substring matching after normalisation.
    Returns a list of matched skill names (normalised).
    """
    found = []
    for skill in required_skills:
        norm = normalize_skill(skill)
        # Try exact word-boundary match first
        pattern = r'\b' + re.escape(norm) + r'\b'
        if re.search(pattern, cleaned_text):
            found.append(norm)
        # Also check original alias key
        elif norm != skill and re.search(r'\b' + re.escape(skill) + r'\b', cleaned_text):
            found.append(norm)
    return list(set(found))


def extract_all_skills(cleaned_text: str) -> list[str]:
    """Extract ALL known skills from the text (used for auto role detection)."""
    all_found = []
    all_skills = set()
    for skills in ROLE_SKILLS.values():
        all_skills.update(skills)
    for skill in all_skills:
        norm = normalize_skill(skill)
        pattern = r'\b' + re.escape(norm) + r'\b'
        if re.search(pattern, cleaned_text):
            all_found.append(norm)
        # check aliases
        for alias, canonical in SKILL_ALIASES.items():
            if canonical == norm and re.search(r'\b' + re.escape(alias) + r'\b', cleaned_text):
                if norm not in all_found:
                    all_found.append(norm)
    return list(set(all_found))


def detect_role(cleaned_text: str) -> str:
    """Auto-detect the best matching job role based on skill overlap."""
    found_all = extract_all_skills(cleaned_text)
    best_role = "General Candidate"
    best_score = 0
    for role, skills in ROLE_SKILLS.items():
        matched = [s for s in skills if s in found_all]
        score = len(matched) / len(skills) if skills else 0
        if score > best_score:
            best_score = score
            best_role = role
    return best_role


def get_missing_skills(found: list[str], required: list[str]) -> list[str]:
    """Return skills from required that are NOT in found."""
    found_norm = {normalize_skill(s) for s in found}
    return [s for s in required if normalize_skill(s) not in found_norm]


def preprocess_for_tfidf(text: str) -> str:
    """Full preprocessing pipeline for TF-IDF vectorisation."""
    text = clean_text(text)
    tokens = text.split()
    tokens = [t for t in tokens if t not in STOP_WORDS and len(t) > 1]
    if _USE_NLTK:
        tokens = [_lemmatizer.lemmatize(t) for t in tokens]
    return " ".join(tokens)