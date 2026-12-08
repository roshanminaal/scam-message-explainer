# Likely judge questions and answers

**Why three labels when UCI is binary?**  The source dataset only labels ham/spam. The app uses a transparent decision layer to create an intermediate Suspicious outcome. We do not claim that the dataset itself provides three-class labels. A separately labelled three-class test set is needed to validate that mapping.

**What happens if Gemini is unavailable?**  Core local pattern analysis and (once trained) ML classification still run. Gemini is optional and never determines the label.

**How do you protect user messages?**  Submitted messages are not written to persistent application storage. They exist temporarily in session/process memory and are removed from the current Streamlit session when Clear Analysis is pressed. Gemini is opt-in and disclosed.

**Can Safe guarantee a message is genuine?**  No. The app explicitly says Safe means no significant warning signs were detected, not that the sender is verified.

**What are the limitations?**  UCI SMS data is older and SMS-focused. Modern multilingual, image-based, social-media and targeted scams may differ. The system is an awareness aid, not a substitute for official verification.

**How do you evaluate the model?**  The training script uses a stratified held-out test split and reports accuracy, spam precision, spam recall, F1 and a confusion matrix. Thresholds and the three-class mapping still need validation on labelled examples representing the target use case.
