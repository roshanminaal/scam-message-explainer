# SCAMSHIELD AI — Architecture

```mermaid
flowchart TD
    A[Streamlit message input] --> B[Input validation]
    B --> C[Pattern detector]
    B --> D[TF-IDF + Logistic Regression]
    D --> E[Binary ham / spam evidence]
    C --> F[Evidence fusion]
    E --> F
    F --> G[Likely Scam / Suspicious / Safe]
    F --> H[Reasons + safety advice]
    C --> I[Exact phrase highlighter]
    J[UCI SMS reference dataset] --> K[Training + evaluation]
    J --> L[TF-IDF similar-example retrieval]
    K --> D
    L --> M[Similar labelled examples]
    G --> N[Optional Gemini explanation]
    H --> O[Result UI]
    I --> O
    M --> O
    N --> O
```

## Data boundary
- Static public reference dataset and trained model are local project assets.
- A submitted message is held only in Streamlit session state and in process memory while being analyzed.
- The app does not write submitted messages to files, a database, or a persistent vector index.
- Gemini is opt-in. If enabled, the submitted text is sent to Google's API; otherwise explanation remains local.
