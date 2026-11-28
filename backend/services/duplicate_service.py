from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

MODEL_NAME = "all-MiniLM-L6-v2"

model = None


def get_model():
    global model

    if model is None:
        model = SentenceTransformer(MODEL_NAME)

    return model


def find_similar_complaints(new_description, existing_complaints, threshold=0.75):
    if not existing_complaints:
        return []

    ai_model = get_model()

    descriptions = [
        complaint.description
        for complaint in existing_complaints
    ]

    all_text = [new_description] + descriptions

    embeddings = ai_model.encode(all_text)

    similarities = cosine_similarity(
        [embeddings[0]],
        embeddings[1:]
    )[0]

    matches = []

    for index, score in enumerate(similarities):
        if score >= threshold:
            matches.append({
                "tracking_id": existing_complaints[index].tracking_id,
                "title": existing_complaints[index].title,
                "similarity": round(float(score), 2),
                "status": existing_complaints[index].status
            })

    return sorted(
        matches,
        key=lambda item: item["similarity"],
        reverse=True
    )
