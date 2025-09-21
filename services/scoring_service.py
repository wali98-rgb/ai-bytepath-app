from sklearn.cluster import KMeans
import numpy as np

def evaluate_user(user_answers):
    category_scores = {}
    all_categories = ['logika_dan_algoritma', 'struktur_data', 'oop', 'implementasi', 'penanganan_error']

    # Hitung skor per kategori dari jawaban
    for category in all_categories:
        category_answers = [q for q in user_answers if q['category'] == category]
        if category_answers:
            correct_count = sum([1 for q in category_answers if q['user_answer'] == q['correct_answer']])
            score = (correct_count / len(category_answers)) * 100
            category_scores[category] = round(score, 2)
        else:
            category_scores[category] = 0

    # Lakukan clustering dengan KMeans (K=5 untuk A-E)
    score_values = np.array(list(category_scores.values())).reshape(-1, 1)
    kmeans = KMeans(n_clusters=5, random_state=0, n_init='auto').fit(score_values)
    clusters = kmeans.predict(score_values)

    # Tentukan ranking dari skor tertinggi ke terendah dan tetapkan A-E
    sorted_indices = np.argsort(score_values.reshape(-1))[::-1]
    grades = ['A', 'B', 'C', 'D', 'E']
    grade_mapping = {}
    for i, idx in enumerate(sorted_indices):
        grade_mapping[idx] = grades[i]

    final_grade = grades[np.argmin(score_values.mean() - kmeans.cluster_centers_.reshape(-1))]

    return category_scores, final_grade
