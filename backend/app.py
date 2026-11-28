import joblib
from flask import Flask, request, jsonify
from flask_cors import CORS
from features import LinguisticFeatures

from rubric_scorer import score_by_rubric, round_band


MODEL_PATH = "models/xgb_ielts_model.pkl"

app = Flask(__name__)
CORS(app, origins=["https://ieltsapi.hoanganh.cloud"])

model = joblib.load(MODEL_PATH)


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "message": "IELTS Writing Auto Scoring API is running"
    })


@app.route("/score", methods=["POST"])
def score_essay():
    data = request.get_json()

    question = data.get("question", "")
    essay = data.get("essay", "")
    task_type = data.get("task_type", "Task 2")

    if not essay.strip():
        return jsonify({"error": "Essay is empty"}), 400

    if not question.strip():
        question = "General IELTS writing question"

    ml_score = float(model.predict([essay])[0])
    ml_score = round_band(ml_score)

    rubric_result = score_by_rubric(question, essay, task_type)
    rubric_score = rubric_result["rubric_overall"]

    final_score = round_band((0.7 * ml_score) + (0.3 * rubric_score))

    return jsonify({
        "ml_overall_score": ml_score,
        "rubric_overall_score": rubric_score,
        "final_band_score": final_score,
        "criteria_scores": {
            "task_achievement": rubric_result["task_achievement"],
            "coherence_cohesion": rubric_result["coherence_cohesion"],
            "lexical_resource": rubric_result["lexical_resource"],
            "grammar_range_accuracy": rubric_result["grammar_range_accuracy"]
        },
        "details": rubric_result["details"],
        "feedback": rubric_result["feedback"]
    })


@app.route("/test")
def test():
    question = "Some people think technology improves education."

    essay = """
Technology has become an important part of modern education.

Firstly, students can access information quickly through the internet.

Moreover, teachers can use digital tools to improve lessons.

However, excessive use of technology may reduce face-to-face communication.

In conclusion, I believe technology has significantly improved education.
"""

    ml_score = float(model.predict([essay])[0])
    ml_score = round_band(ml_score)

    rubric_result = score_by_rubric(
        question,
        essay,
        "Task 2"
    )

    return jsonify({
        "ml_score": ml_score,
        "rubric": rubric_result
    })

# if __name__ == "__main__":
#     app.run(debug=True, port=5000)
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)