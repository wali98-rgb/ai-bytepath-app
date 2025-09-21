import json
import os

def get_recommendations(user_scores, language="id"):
    file_path = os.path.join(os.path.dirname(__file__), '../data/modules.json')
    with open(file_path, encoding='utf-8') as f:
        modules = json.load(f)

    valid_modules = [
        m for m in modules
        if "category" in m and "language" in m
    ]

    recommendations = {}

    for category, score in user_scores.items():
        if score < 80:
            recommended = [
                m for m in valid_modules
                if m["category"] == category and m["language"] == language
            ][:3]
            recommendations[category] = recommended

    return recommendations
