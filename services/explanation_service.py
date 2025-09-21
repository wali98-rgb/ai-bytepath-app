def generate_explanations(user_answers):
    explanations = []
    for q in user_answers:
        explanations.append({
            "question": q['question'],
            "user_answer": q['user_answer'],
            "correct_answer": q['correct_answer'],
            "explanation": f"Pembahasan soal ini berkaitan dengan topik {q['topic']}. " +
                           f"Jawaban yang benar adalah: {q['correct_answer']}. " +
                           "Untuk memperdalam, pelajari modul terkait yang telah direkomendasikan."
        })
    return explanations
