"""
Configuration file for AI Resume Evaluation & Candidate Ranking System
"""

APP_TITLE = "AI Resume Evaluation System"
APP_ICON = "🚀"
APP_VERSION = "2.0.0"

# ─── Role Definitions with Required Skills ───────────────────────────────────
ROLE_SKILLS = {
    "Python Developer": [
        "python", "django", "flask", "fastapi", "sql", "postgresql", "mysql",
        "git", "rest api", "oop", "pandas", "numpy", "pytest", "celery", "redis"
    ],
    "Java Developer": [
        "java", "spring boot", "hibernate", "maven", "gradle", "sql", "mysql",
        "postgresql", "rest api", "microservices", "junit", "git", "oop", "multithreading"
    ],
    "Full Stack Developer": [
        "html", "css", "javascript", "react", "node.js", "express.js", "mongodb",
        "sql", "git", "rest api", "typescript", "python", "redux", "webpack"
    ],
    "Frontend Developer": [
        "html", "css", "javascript", "react", "typescript", "redux", "webpack",
        "sass", "tailwind", "vue.js", "angular", "git", "responsive design", "figma"
    ],
    "Backend Developer": [
        "python", "java", "node.js", "sql", "postgresql", "mongodb", "redis",
        "rest api", "microservices", "docker", "git", "linux", "kafka", "nginx"
    ],
    "ML Engineer": [
        "python", "machine learning", "deep learning", "tensorflow", "pytorch",
        "scikit-learn", "pandas", "numpy", "nlp", "sql", "git", "statistics", "mlops", "keras"
    ],
    "Data Analyst": [
        "python", "sql", "pandas", "numpy", "excel", "tableau", "power bi",
        "statistics", "data visualization", "r", "matplotlib", "seaborn", "git"
    ],
    "AI Engineer": [
        "python", "machine learning", "deep learning", "nlp", "tensorflow", "pytorch",
        "llm", "langchain", "vector database", "transformers", "bert", "gpt", "mlops", "rag"
    ],
    "DevOps Engineer": [
        "docker", "kubernetes", "aws", "azure", "gcp", "terraform", "ansible",
        "ci/cd", "jenkins", "linux", "bash", "git", "monitoring", "nginx"
    ],
    "Data Scientist": [
        "python", "r", "machine learning", "statistics", "pandas", "numpy",
        "scikit-learn", "tensorflow", "sql", "data visualization", "hypothesis testing",
        "feature engineering", "deep learning", "git"
    ],
}

# ─── Skill Aliases (synonyms / abbreviations) ─────────────────────────────────
SKILL_ALIASES = {
    "ml": "machine learning",
    "dl": "deep learning",
    "ai": "artificial intelligence",
    "nlp": "nlp",
    "tf": "tensorflow",
    "sk-learn": "scikit-learn",
    "sklearn": "scikit-learn",
    "js": "javascript",
    "ts": "typescript",
    "node": "node.js",
    "nodejs": "node.js",
    "react.js": "react",
    "reactjs": "react",
    "vue": "vue.js",
    "vuejs": "vue.js",
    "angular.js": "angular",
    "angularjs": "angular",
    "postgres": "postgresql",
    "mongo": "mongodb",
    "k8s": "kubernetes",
    "gke": "kubernetes",
    "rest": "rest api",
    "restapi": "rest api",
    "flask api": "flask",
    "spring": "spring boot",
    "sb": "spring boot",
    "hib": "hibernate",
    "jpa": "hibernate",
    "aws lambda": "aws",
    "amazon web services": "aws",
    "microsoft azure": "azure",
    "google cloud": "gcp",
    "oop": "oop",
    "object oriented": "oop",
    "ci cd": "ci/cd",
    "cicd": "ci/cd",
    "github actions": "ci/cd",
    "tableau desktop": "tableau",
    "power bi desktop": "power bi",
    "ms excel": "excel",
    "microsoft excel": "excel",
    "bert model": "bert",
    "gpt model": "gpt",
    "large language model": "llm",
    "lang chain": "langchain",
}

# A real ML training dataset is NOT hard-coded in the application.
# Upload independently recruiter-labelled examples via the ML Evaluation page.
PREDICTION_LABELS = {0: "Needs Improvement", 1: "Moderate", 2: "Selected"}
PREDICTION_COLORS = {0: "#ef4444", 1: "#f59e0b", 2: "#10b981"}

# ─── ATS Thresholds ───────────────────────────────────────────────────────────
ATS_STRONG = 60        # >= 60 → Strong ATS Match  (bonus = 10)
ATS_WEAK_BONUS = 5
ATS_STRONG_BONUS = 10

# ─── Final Score Weights ──────────────────────────────────────────────────────
WEIGHT_COMPATIBILITY = 0.7
WEIGHT_SIMILARITY    = 0.2
# + ATS Bonus  (0.1 contribution via bonus points)

# ─── Recruiter Credentials (SQLite-backed, defaults for demo) ─────────────────
DEFAULT_ADMIN = {"username": "admin", "password": "admin123", "role": "Recruiter"}
DEFAULT_HR    = {"username": "hr",    "password": "hr123",    "role": "HR Manager"}