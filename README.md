# SCAMSHIELD AI

**Don't Just Detect Scams. Understand Them.**

An AI-powered, privacy-first Streamlit cybersecurity assistant built for **Problem Statement 19 (Generative AI | AI Assistants)**. SCAMSHIELD AI helps students identify scam warning signs in job offers, prize claims, loan messages, OTP requests, and phishing links—classifying messages into **Likely Scam**, **Suspicious**, or **Safe**, explaining warning signs in plain language, and highlighting exact suspicious phrases.

## Project Structure

```text
spam_H/
├── app.py                          # Streamlit multi-page application
├── requirements.txt                # Python dependencies
├── .env.example                    # Optional Gemini / Groq API configuration
├── data/
│   ├── README.md                   # UCI dataset source & instructions
│   └── SMSSpamCollection           # Public UCI SMS Spam Collection dataset (5,572 rows)
├── models/
│   ├── train_model.py              # Text cleaning, stratified training, evaluation & threshold validation
│   ├── classifier.py               # Runtime loader for trained TF-IDF + Logistic Regression pipeline
│   └── saved_model/
│       ├── sms_classifier.joblib   # Trained scikit-learn pipeline
│       └── metrics.json            # Held-out evaluation & threshold validation metrics
├── modules/
│   ├── analyzer.py                 # Hybrid 7-step analysis pipeline
│   ├── text_cleaner.py             # Shared preprocessing & normalization
│   ├── pattern_detector.py         # 12 context-aware scam pattern rules
│   ├── phrase_highlighter.py       # HTML-safe exact-span highlighter
│   ├── retrieval.py                # In-memory TF-IDF similarity search on static UCI corpus
│   └── explanation_generator.py    # Optional Gemini / Groq plain-language explanation with local fallback
├── components/
│   ├── header.py                   # Hero banner component
│   ├── sidebar.py                  # Navigation, system status & privacy notice
│   └── result_cards.py             # Result banner, Plotly charts, phrase cards & safety advice
├── assets/
│   └── styles.css                  # Navy & blue cybersecurity theme
├── tests/
│   └── test_analyzer.py            # 20 automated unit & integration tests
└── docs/
    ├── architecture.md
    ├── hackathon_demo.md
    ├── judge_qa.md
    ├── team_plan.md
    └── test_report.md
```

## Setup & Run

```bash
pip install -r requirements.txt
python -m models.train_model
streamlit run app.py
```

## Model Evaluation Results (UCI SMS Spam Collection)

Dataset: [UCI SMS Spam Collection](https://archive.ics.uci.edu/dataset/228/sms+spam+collection) (`5,572` raw rows; `5,169` deduplicated: `4,516` ham, `653` spam; 80/20 stratified split: `4,135` train / `1,034` held-out test).

- **Accuracy:** `97.97%`
- **Spam Precision:** `91.04%`
- **Spam Recall:** `93.13%`
- **Spam F1-Score:** `92.08%`
- **Macro F1-Score:** `95.46%`
- **Confusion Matrix (`[ham, spam]`):** `[[891, 12], [9, 122]]`

### Three-Class Decision Strategy & Threshold Validation

Because the UCI dataset provides binary (`ham` / `spam`) labels, SCAMSHIELD AI applies a conservative, transparent decision layer combining ML probability thresholds with contextual pattern weights:

- Held-out ML probability band distribution (`1,034` test rows):
  - **Safe (`prob < 0.45`):** `890` ham, `9` spam
  - **Suspicious (`0.45 ≤ prob < 0.85`):** `11` ham, `25` spam
  - **Likely Scam (`prob ≥ 0.85`):** `2` ham, `97` spam

## Optional Generative AI (Gemini or Groq)

Copy `.env.example` to `.env` and set `GEMINI_API_KEY` or `GROQ_API_KEY`.
- External AI is **opt-in** via a checkbox in the Scam Analyzer UI.
- Before sending, emails and 10+ digit numbers are masked (`[REDACTED_EMAIL]`, `[REDACTED_NUMBER]`).
- If no API key is configured or the external API is unreachable, SCAMSHIELD AI automatically uses its local evidence-based explainer.

## Privacy & Session-Only Processing

- **Your submitted message is processed temporarily for analysis and is not saved in a persistent application database.**
- No SQLite, file logs, cloud storage, or persistent vector DB (ChromaDB/FAISS) stores user messages.
- Clicking **Clear analysis** removes the message text and result from Streamlit `session_state`.

## Tests

```bash
python -m pytest -v
```

See [docs/test_report.md](docs/test_report.md) for all 20 verified test cases and results.
