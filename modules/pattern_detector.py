"""Context-aware scam signal detection. Never treats a single common word alone as proof."""
import re

PATTERNS = [
    (
        "advance_fee",
        re.compile(
            r"\b(?:pay|payment|transfer|send|deposit)\b.{0,45}\b(?:fee|fees|processing|registration|security deposit|hostel deposit|seat confirmation|charge|charges|tax)\b"
            r"|\b(?:processing|registration|joining|handling|scholarship|placement|hostel|exam|seat)\s+(?:fee|fees|charge|charges|deposit)\b",
            re.I,
        ),
        "Requests an upfront payment or fee before delivering a promised benefit",
        "Advance-fee fraud",
        3,
    ),
    (
        "otp_request",
        re.compile(
            r"\b(?:share|send|tell|provide|verify|forward|reply with)\b.{0,35}\b(?:otp|one[- ]time password|verification code|security code)\b",
            re.I,
        ),
        "Asks you to share a one-time verification code (OTP)",
        "Credential theft",
        5,
    ),
    (
        "credential_request",
        re.compile(
            r"\b(?:share|send|confirm|provide|enter|update)\b.{0,45}\b(?:password|pin|upi pin|cvv|card details|bank details|login credentials|netbanking|aadhaar|pan card)\b",
            re.I,
        ),
        "Requests sensitive banking, identity, or login credentials",
        "Credential theft",
        5,
    ),
    (
        "prize_claim",
        re.compile(
            r"\b(?:you have won|you won|winner|congratulations|selected as winner|lucky draw)\b.{0,55}\b(?:prize|lottery|jackpot|cash|reward|gift|bonus)\b"
            r"|\b(?:lottery|jackpot|sweepstakes)\b.{0,40}\b(?:win|won|claim|prize)\b",
            re.I,
        ),
        "Announces an unexpected prize, reward, or lottery winning",
        "Prize / lottery scam",
        2,
    ),
    (
        "job_fee",
        re.compile(
            r"\b(?:job|internship|work from home|employment|offer letter|recruitment)\b.{0,70}\b(?:registration fee|joining fee|security deposit|training fee|pay to apply)\b"
            r"|\b(?:registration fee|joining fee|training fee)\b.{0,50}\b(?:job|internship|interview|offer)\b",
            re.I,
        ),
        "Links a job or internship opportunity to an upfront fee",
        "Employment scam",
        4,
    ),
    (
        "loan_guarantee",
        re.compile(
            r"\b(?:guaranteed|instant|pre[- ]approved|100%)\b.{0,45}\b(?:loan|credit)\b"
            r"|\b(?:loan|credit)\b.{0,45}\b(?:no documents|no credit check|guaranteed approval)\b",
            re.I,
        ),
        "Promises unusually easy, instant, or guaranteed loan approval",
        "Loan scam",
        2,
    ),
    (
        "account_threat",
        re.compile(
            r"\b(?:account|bank|upi|sim|wallet|kyc|email|portal|student id|campus id|scholarship)\b.{0,45}\b(?:blocked|suspended|will be closed|deactivated|frozen|restricted|expired)\b",
            re.I,
        ),
        "Uses an account suspension or KYC expiry threat to prompt immediate action",
        "Impersonation / phishing",
        3,
    ),
    (
        "threatening_language",
        re.compile(
            r"\b(?:legal action|arrest warrant|cyber cell|police complaint|fir will be|court notice|heavy penalty|seize your account)\b",
            re.I,
        ),
        "Uses intimidation or legal threats to pressure compliance",
        "Coercion / intimidation scam",
        4,
    ),
    (
        "urgent_threat",
        re.compile(
            r"\b(?:act now|act immediately|within \d+ hours|last warning|final notice|expires today|immediate action required)\b"
            r"|\burgent\b.{0,30}\b(?:verify|click|pay|update|kyc|claim)\b",
            re.I,
        ),
        "Creates artificial urgency to rush your decision",
        "High-pressure social engineering",
        1,
    ),
    (
        "suspicious_url",
        re.compile(
            r"\b(?:https?://|www\.)\S+|\b(?:bit\.ly|tinyurl\.com|t\.co|goo\.gl|rb\.gy)/\S+",
            re.I,
        ),
        "Contains a web link or shortened URL that should be verified independently",
        "Phishing / suspicious link",
        2,
    ),
    (
        "payment_instruction",
        re.compile(
            r"\b(?:scan (?:the )?qr|send money|pay now|upi id|wallet address|approve (?:the )?collect request)\b",
            re.I,
        ),
        "Directs you to execute a payment or QR/collect approval",
        "Payment fraud",
        2,
    ),
    (
        "impersonation",
        re.compile(
            r"\b(?:customer care|bank officer|bank support|income tax department|courier department|customs officer|hr team|it helpdesk|campus support|placement cell|university admin|registrar|scholarship office|hostel office)\b.{0,55}\b(?:verify|pay|share|click|update|confirm)\b",
            re.I,
        ),
        "Claims an authority, support, or recruiter identity while requesting action",
        "Impersonation",
        2,
    ),
]


def detect_patterns(message: str) -> list[dict]:
    """Return contextual scam patterns matched in the original message."""
    found = []
    seen_phrases = set()
    for key, regex, reason, technique, weight in PATTERNS:
        for match in regex.finditer(message):
            # Do not interpret protective advice ("do not share your OTP") as a scam request.
            prefix = message[max(0, match.start() - 22) : match.start()].lower()
            if re.search(r"\b(?:do not|don't|never|should not|shouldn't|avoid)\s+(?:ever\s+)?$", prefix):
                continue
            phrase = match.group(0).strip()
            norm = phrase.lower()
            if phrase and norm not in seen_phrases:
                seen_phrases.add(norm)
                found.append(
                    {
                        "key": key,
                        "phrase": phrase,
                        "reason": reason,
                        "technique": technique,
                        "weight": weight,
                    }
                )
    return found
