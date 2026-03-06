from app.core.settings import settings
from app.storage.db import Database


def main():
    db = Database(settings.DB_URL)
    db.create_tables()

    db.upsert_unit({
        "unit_id": "doc_kmeans",
        "content_id": "content_ml_1",
        "title": "K-means basics",
        "text": "K-means кластерлеу әдісі деректерді ұқсастығына қарай топтайды.",
        "language": "kk",
        "license": "campus",
        "audience_age": 18,
        "subject_tags": ["ml", "clustering"],
        "difficulty": "medium",
        "source_uri": "local://ml/kmeans",
    })
    db.upsert_unit({
        "unit_id": "doc_logreg",
        "content_id": "content_ml_2",
        "title": "Logistic regression intro",
        "text": "Логистикалық регрессия бинарлы классификация үшін қолданылады.",
        "language": "kk",
        "license": "campus",
        "audience_age": 18,
        "subject_tags": ["ml", "classification"],
        "difficulty": "medium",
        "source_uri": "local://ml/logreg",
    })

    db.upsert_outcome("CLO-2", description="Кластерлеу әдістерін түсіну")
    db.upsert_outcome("CLO-3", description="Классификация әдістерін түсіну")

    db.upsert_outcome_map({
        "unit_id": "doc_kmeans",
        "outcome_id": "CLO-2",
        "oas": 0.92,
        "evidence_spans": [{"start": 0, "end": 55, "text": "K-means кластерлеу әдісі деректерді ұқсастығына қарай топтайды."}],
        "method": "precomputed",
        "model_ver": "v1",
    })
    db.upsert_outcome_map({
        "unit_id": "doc_logreg",
        "outcome_id": "CLO-3",
        "oas": 0.89,
        "evidence_spans": [{"start": 0, "end": 63, "text": "Логистикалық регрессия бинарлы классификация үшін қолданылады."}],
        "method": "precomputed",
        "model_ver": "v1",
    })

    print("Seeded demo data.")


if __name__ == "__main__":
    main()
