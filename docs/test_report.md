# Test Report — SCAMSHIELD AI

Executed command: `python -m pytest -v`

Result: **20 passed** (with trained UCI SMS Spam Collection ML model active).

## Classification & Edge-Case Scenarios

| # | Scenario | Input | Expected Classification | Actual Classification | Status |
|---|---|---|---|---|---|
| 1 | Obvious prize scam | `Congratulations! You won ₹50,000. Pay ₹499 processing charges to claim your prize.` | Likely Scam | Likely Scam | PASS |
| 2 | Normal appointment reminder | `Reminder: Your dentist appointment is tomorrow at 10 AM.` | Safe | Safe | PASS |
| 3 | Fake job offer requiring registration fees | `Work from home job offer. Pay registration fee to receive your offer letter.` | Likely Scam | Likely Scam | PASS |
| 4 | Suspicious loan approval message | `Instant guaranteed loan approval, apply today.` | Suspicious | Suspicious | PASS |
| 5 | Fake bank KYC update | `Your bank account will be blocked. Update KYC immediately at http://tinyurl.com/abc` | Likely Scam | Likely Scam | PASS |
| 6 | OTP-sharing request | `Share your OTP with our support executive to verify your account.` | Likely Scam | Likely Scam | PASS |
| 7 | Normal college announcement | `College notice: Internal exams begin Monday. Check the timetable on the student portal.` | Safe | Safe | PASS |
| 8 | Suspicious shortened URL | `Your parcel is waiting. Track it here https://bit.ly/track-now` | Suspicious | Suspicious | PASS |
| 9 | Numbers and symbols only | `1234567890 !!! ###` | Safe | Safe | PASS |
| 10 | Ambiguous mixed legitimate + suspicious | `Hi Roshan, your internship interview is scheduled for Monday. Pay ₹250 portal fee if asked.` | Suspicious | Suspicious | PASS |
| 11 | Threatening coercion scam | `Final notice: Cyber cell will take legal action and issue an arrest warrant unless you pay fine.` | Likely Scam | Likely Scam | PASS |
| 12 | Benign urgent academic message | `Urgent: Please submit your lab assignment by 5 PM today.` | Safe | Safe | PASS |
| 13 | Benign winning announcement | `Congratulations on winning the coding contest! See you at the award ceremony.` | Safe | Safe | PASS |
| 14 | Empty / whitespace input | `"   "` | Raises `ValueError` | Raises `ValueError` | PASS |
| 15 | Very long input (>10,000 chars) | `"a" * 10001` | Raises `ValueError` | Raises `ValueError` | PASS |

## Additional Verification Checks

| Check | Description | Status |
|---|---|---|
| Exact phrase highlighting & XSS safety | Highlights exact matched spans with `<mark>` and escapes HTML (`<script>`) | PASS |
| Highlight source fidelity | Every highlighted phrase exists verbatim in the submitted message | PASS |
| Protective OTP context guard | `"Do not share your OTP with anyone."` is not flagged as an OTP request | PASS |
| External AI fallback | Graceful local explanation when `GEMINI_API_KEY` and `GROQ_API_KEY` are unset | PASS |
| External LLM data minimization | Redacts emails and 10+ digit numbers before optional external LLM transmission | PASS |
| Streamlit end-to-end UI (`AppTest`) | Verified `Home`, `Scam Analyzer` (Analyze + Clear), `How It Works`, `Scam Awareness` | PASS |

