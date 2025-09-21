from flask import Flask, request, jsonify
from rapidfuzz import fuzz
from collections import defaultdict
from statistics import mean
from sklearn.cluster import KMeans
import numpy as np
import json
import ast
from dotenv import load_dotenv
import os
import google.generativeai as genai

load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

app = Flask(__name__)

# Load modules.json once
# with open("data/modules.json", encoding="utf-8") as f:
    # all_modules = json.load(f)

CATEGORY_MAP = {
    "1": "Struktur Data",
    "2": "Logika dan Algoritma",
    "3": "OOP",
    "4": "Implementasi",
    "5": "Penanganan Error"
}

# Inisialisasi model chat
model = genai.GenerativeModel(model_name="gemini-1.5-flash")

def generate_explanation(question, correct_answer):
    try:
        prompt = (
            f"Sebuah soal berbunyi: \"{question}\"\n"
            f"Apa maksud dari soal ini? Jelaskan secara singkat dan jelas dalam Bahasa Indonesia, "
            f"serta berikan alasan mengapa jawaban yang benar adalah: \"{correct_answer}\"."
        )
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        return f"Gagal mengambil penjelasan dari Gemini: {str(e)}"

def analyze_code_structure(user_code, reference_code):
    try:
        user_tree = ast.parse(user_code)
        ref_tree = ast.parse(reference_code)

        user_nodes = [type(node).__name__ for node in ast.walk(user_tree)]
        ref_nodes = [type(node).__name__ for node in ast.walk(ref_tree)]

        common = set(user_nodes) & set(ref_nodes)
        similarity = (len(common) / len(set(ref_nodes))) * 100

        feedback = []
        missing = set(ref_nodes) - set(user_nodes)
        if missing:
            feedback.append(f"Struktur kode yang kurang: {', '.join(missing)}")
        else:
            feedback.append("Struktur kode kamu sudah sesuai dengan jawaban benar.")

        return round(similarity, 2), " ".join(feedback)
    except Exception as e:
        return 0, f"Gagal menganalisis struktur kode: {str(e)}"

def score_to_grade(score):
    if score >= 90: return "A"
    if score >= 80: return "B"
    if score >= 70: return "C"
    if score >= 60: return "D"
    return "E"

@app.route("/evaluate", methods=["POST"])
def evaluate():
    data = request.json
    answers = data.get("answers", [])

    category_scores = defaultdict(list)
    question_results = defaultdict(list)
    all_scores = []

    for item in answers:
        category_id = item["category_id"]
        user_answer = item["user_answer"]
        correct_answer = item["correct_answer"]
        question = item["question"]

        score = fuzz.token_set_ratio(user_answer.lower(), correct_answer.lower())
        explanation = generate_explanation(question, correct_answer)
        code_analysis_score = None
        code_analysis_feedback = None

        if "buat" in question.lower() or "program" in question.lower() or "algoritma" in question.lower():
            code_analysis_score, code_analysis_feedback = analyze_code_structure(user_answer, correct_answer)
            score = round((score * 0.6) + (code_analysis_score * 0.4), 2)

        question_results[category_id].append({
            "code": item["code_question"],
            "question": question,
            "score": score,
            "explanation": explanation,
            "user_answer": user_answer,
            "correct_answer": correct_answer,
            "code_analysis": code_analysis_feedback if code_analysis_feedback else "Analisis kode tidak diperlukan untuk soal ini."
        })

        all_scores.append(score)
        category_scores[category_id].append(score)

    categories_output = []
    score_vector = []

    for category_id, scores in category_scores.items():
        avg_score = round(mean(scores), 2)
        grade = score_to_grade(avg_score)
        score_vector.append(avg_score)

        categories_output.append({
            "category": CATEGORY_MAP.get(category_id, category_id),
            "final_score": avg_score,
            "grade": grade,
            "questions": question_results[category_id]
        })

    if len(score_vector) >= 2:
        score_arr = np.array(score_vector).reshape(-1, 1)
        kmeans = KMeans(n_clusters=2, n_init='auto', random_state=0).fit(score_arr)
        centers = kmeans.cluster_centers_.flatten()
        threshold = sum(centers) / 2
    else:
        threshold = 70  # Atur default threshold sesuai kebutuhan

    category_analysis = {"strong": [], "weak": []}
    for cat in categories_output:
        if cat["final_score"] >= threshold:
            category_analysis["strong"].append(cat["category"])
        else:
            category_analysis["weak"].append(cat["category"])

    overall_score = round(mean(score_vector), 2)
    overall_grade = score_to_grade(overall_score)

    return jsonify({
        "categories": categories_output,
        "category_analysis": category_analysis,
        "overall_score": overall_score,
        "overall_grade": overall_grade
    })

if __name__ == "__main__":
    app.run(debug=True)
