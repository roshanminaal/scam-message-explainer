# Team allocation (3 people)

| Member | Ownership | Deliverables |
|---|---|---|
| 1 | Streamlit UI / UX | `app.py`, `assets/styles.css`, responsive layout, demo flow |
| 2 | Dataset / ML | UCI download, `models/train_model.py`, metrics, threshold validation |
| 3 | Analysis / integration | `modules/`, Gemini opt-in, phrase highlighting, tests, integration |

**Integration contract:** `Analyzer.analyze(message, allow_external_ai=False)` returns a dictionary containing `classification`, `confidence`, `confidence_note`, `reasons`, `explanation`, `phrases`, `advice`, `ml_available`, and `similar_examples`.
