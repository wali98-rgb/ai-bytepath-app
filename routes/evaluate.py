from flask import Blueprint, request, jsonify
from services.scoring_service import evaluate_user
from services.recommendation_service import get_recommendations
from services.explanation_service import generate_explanations

evaluate_bp = Blueprint('evaluate', __name__)

@evaluate_bp.route('/evaluate', methods=['POST'])
def evaluate():
    user_answers = request.json["answers"]
    difficulty = request.json.get("difficulty", "menengah")

    scores, final_grade = evaluate_user(user_answers)
    explanations = generate_explanations(user_answers)
    recommendations = get_recommendations(scores)

    return jsonify({
        "scores": scores,
        "final_grade": final_grade,
        "recommendations": recommendations,
        "explanations": explanations
    })
