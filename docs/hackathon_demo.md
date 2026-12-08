# 3-minute demo script

1. **Problem (20 sec):** Students receive fake job, prize and loan messages. They need to know not only the label but why it is risky.
2. **Show the UI (20 sec):** Open Home, then Scam Analyzer. Point out the three outcomes and privacy notice.
3. **Prize example (35 sec):** Paste: `Congratulations! You won ₹50,000. Pay ₹499 processing charges to claim your prize.` Show Likely Scam, advance-fee reason, exact highlighted phrases and safety advice.
4. **Benign example (25 sec):** Paste: `Reminder: Your dentist appointment is tomorrow at 10 AM.` Show Safe and explain that a keyword alone does not trigger a scam result.
5. **Suspicious link (25 sec):** Paste: `Your parcel is waiting. Track it here https://bit.ly/track-now`. Show Suspicious and explain why the link should be verified independently.
6. **Explain architecture (35 sec):** Describe TF-IDF + Logistic Regression (`97.97%` held-out accuracy), 12 contextual pattern signals, in-memory TF-IDF similar UCI examples, and optional Gemini/Groq explanation.
7. **Privacy (20 sec):** Show Clear Analysis. Explain that submitted content is not saved in an application database or file; optional Gemini/Groq transmission occurs only after explicit opt-in with numbers/emails masked.
