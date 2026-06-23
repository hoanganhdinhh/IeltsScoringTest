import re
import language_tool_python
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
# from sentence_transformers import SentenceTransformer, util


tool = language_tool_python.LanguageTool("en-US")
# embedder = SentenceTransformer("all-MiniLM-L6-v2")


LINKING_WORDS = [
    "however", "therefore", "moreover", "furthermore",
    "in addition", "for example", "for instance",
    "on the other hand", "as a result", "consequently",
    "firstly", "secondly", "finally", "overall",
    "in conclusion", "to conclude", "in summary"
]


ACADEMIC_WORDS = [
    "significant", "increase", "decrease", "illustrate",
    "indicate", "proportion", "percentage", "trend",
    "fluctuate", "whereas", "approximately", "considerable",
    "majority", "minority", "benefit", "drawback",
    "advantage", "disadvantage", "impact", "development"
]


COMPLEX_MARKERS = [
    "although", "because", "while", "whereas",
    "which", "that", "who", "when", "if",
    "despite", "even though"
]


def round_band(score):
    score = max(0, min(9, float(score)))
    return round(score * 2) / 2


def get_stats(essay):
    words = re.findall(r"\b[a-zA-Z]+\b", essay.lower())
    sentences = re.split(r"[.!?]+", essay)
    sentences = [s.strip() for s in sentences if s.strip()]
    paragraphs = [p.strip() for p in essay.split("\n") if p.strip()]

    return {
        "word_count": len(words),
        "sentence_count": len(sentences),
        "paragraph_count": len(paragraphs),
        "unique_words": len(set(words)),
        "lexical_diversity": len(set(words)) / len(words) if words else 0
    }


# def task_achievement_score(question, essay, task_type):
#     stats = get_stats(essay)

#     q_emb = embedder.encode(question, convert_to_tensor=True)
#     e_emb = embedder.encode(essay, convert_to_tensor=True)

#     similarity = float(util.cos_sim(q_emb, e_emb)[0][0])

#     score = 4.0

#     min_words = 150 if task_type == "Task 1" else 250

#     if stats["word_count"] >= min_words:
#         score += 1.0
#     if stats["word_count"] >= min_words + 50:
#         score += 0.5
#     if similarity >= 0.30:
#         score += 1.0
#     if similarity >= 0.45:
#         score += 1.0

#     essay_lower = essay.lower()

#     if task_type == "Task 1":
#         if "overall" in essay_lower:
#             score += 1.0
#     else:
#         if "in conclusion" in essay_lower or "to conclude" in essay_lower:
#             score += 1.0

#     if stats["paragraph_count"] >= 3:
#         score += 0.5

#     return round_band(score), similarity


def calculate_similarity(question, essay):
    vectorizer = TfidfVectorizer(stop_words="english")
    vectors = vectorizer.fit_transform([question, essay])
    similarity = cosine_similarity(vectors[0], vectors[1])[0][0]
    return float(similarity)


def task_achievement_score(question, essay, task_type):
    stats = get_stats(essay)

    similarity = calculate_similarity(question, essay)

    score = 4.0

    min_words = 150 if task_type == "Task 1" else 250

    if stats["word_count"] >= min_words:
        score += 1.0
    if stats["word_count"] >= min_words + 50:
        score += 0.5
    if similarity >= 0.10:
        score += 1.0
    if similarity >= 0.20:
        score += 1.0

    essay_lower = essay.lower()

    if task_type == "Task 1":
        if "overall" in essay_lower:
            score += 1.0
    else:
        if "in conclusion" in essay_lower or "to conclude" in essay_lower:
            score += 1.0

    if stats["paragraph_count"] >= 3:
        score += 0.5

    if task_type == "Task 2":
        if stats["word_count"] < 250:
            score -= 2

        if stats["word_count"] < 200:
            score -= 1

    if task_type == "Task 1":
        if stats["word_count"] < 150:
            score -= 2



    return round_band(score), similarity

def coherence_cohesion_score(essay):
    stats = get_stats(essay)
    essay_lower = essay.lower()

    linking_count = sum(essay_lower.count(w) for w in LINKING_WORDS)

    score = 4.0

    if stats["paragraph_count"] >= 3:
        score += 1.0
    if linking_count >= 3:
        score += 1.0
    if linking_count >= 6:
        score += 1.0
    if stats["sentence_count"] >= 8:
        score += 1.0
    if stats["paragraph_count"] >= 4:
        score += 0.5

    return round_band(score), linking_count


def lexical_resource_score(essay):
    stats = get_stats(essay)
    essay_lower = essay.lower()

    academic_count = sum(essay_lower.count(w) for w in ACADEMIC_WORDS)
    matches = tool.check(essay)

    # spelling_errors = [
    #     m for m in matches
    #     if "misspelling" in m.ruleIssueType.lower()
    #     or "spelling" in m.message.lower()
    # ]
    
    spelling_errors = [
    m for m in matches
    if "misspelling" in getattr(m, "rule_issue_type", "").lower()
    or "spelling" in m.message.lower()
]

    score = 4.0

    if stats["lexical_diversity"] >= 0.45:
        score += 1.0
    if stats["lexical_diversity"] >= 0.55:
        score += 1.0
    if academic_count >= 5:
        score += 1.0
    if academic_count >= 10:
        score += 1.0
    if len(spelling_errors) <= 5:
        score += 0.5
    if len(spelling_errors) > 15:
        score -= 1.0

    return round_band(score), academic_count, len(spelling_errors)


def grammar_score(essay):
    stats = get_stats(essay)
    matches = tool.check(essay)

    word_count = max(stats["word_count"], 1)
    error_rate = len(matches) / word_count

    essay_lower = essay.lower()
    complex_count = sum(essay_lower.count(w) for w in COMPLEX_MARKERS)

    score = 4.0

    if error_rate < 0.10:
        score += 1.0
    if error_rate < 0.07:
        score += 1.0
    if error_rate < 0.04:
        score += 1.0
    if complex_count >= 4:
        score += 1.0
    if complex_count >= 8:
        score += 0.5

    return round_band(score), len(matches), error_rate, complex_count


def generate_feedback(ta, cc, lr, gra):
    feedback = []

    if ta < 6:
        feedback.append("Task Achievement: The response may not fully address the question. Add clearer overview, key features, or conclusion.")
    else:
        feedback.append("Task Achievement: The essay generally addresses the task well.")

    if cc < 6:
        feedback.append("Coherence and Cohesion: Improve paragraphing and use more logical linking words.")
    else:
        feedback.append("Coherence and Cohesion: The essay has acceptable organisation and progression.")

    if lr < 6:
        feedback.append("Lexical Resource: Use a wider range of vocabulary and avoid repetition.")
    else:
        feedback.append("Lexical Resource: Vocabulary range is generally suitable.")

    if gra < 6:
        feedback.append("Grammar Range and Accuracy: Reduce grammar mistakes and use more complex sentence structures.")
    else:
        feedback.append("Grammar Range and Accuracy: Grammar control is generally acceptable.")

    return feedback


def score_by_rubric(question, essay, task_type="Task 2"):
    stats = get_stats(essay)

    ta, similarity = task_achievement_score(question, essay, task_type)
    cc, linking_count = coherence_cohesion_score(essay)
    lr, academic_count, spelling_error_count = lexical_resource_score(essay)
    gra, grammar_error_count, error_rate, complex_count = grammar_score(essay)

    overall = round_band((ta + cc + lr + gra) / 4)

    return {
        "task_achievement": ta,
        "coherence_cohesion": cc,
        "lexical_resource": lr,
        "grammar_range_accuracy": gra,
        "rubric_overall": overall,
        "details": {
            "word_count": stats["word_count"],
            "sentence_count": stats["sentence_count"],
            "paragraph_count": stats["paragraph_count"],
            "lexical_diversity": round(stats["lexical_diversity"], 3),
            "question_similarity": round(similarity, 3),
            "linking_words": linking_count,
            "academic_words": academic_count,
            "spelling_errors": spelling_error_count,
            "grammar_errors": grammar_error_count,
            "grammar_error_rate": round(error_rate, 3),
            "complex_structures": complex_count
        },
        "feedback": generate_feedback(ta, cc, lr, gra)
    }