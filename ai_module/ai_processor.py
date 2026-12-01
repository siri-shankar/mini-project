import re

# Common symptoms
SYMPTOMS = {
    "fever": [r"\bfever\b", r"\bfeverish\b"],
    "headache": [r"\bheadache\b", r"\bhead pain\b"],
    "cold": [r"\bcold\b"],
    "cough": [r"\bcough(?:ing)?\b"],
    "stomach pain": [
        r"\bstomach pain\b",
        r"\babdominal pain\b"
    ],
    "vomiting": [r"\bvomit(?:ing)?\b"],
    "dizziness": [r"\bdizz(?:y|iness)\b"],
    "sore throat": [r"\bsore throat\b"],
    "fatigue": [r"\bfatigue\b", r"\bweakness\b"],
    "diarrhea": [r"\bdiarrh(?:ea|oea)\b"]
}

# Common medications
MEDICINES = [
    "paracetamol",
    "dolo",
    "crocin",
    "ibuprofen",
    "amoxicillin",
    "cetirizine",
    "metformin"
]

# Common previous illnesses
ILLNESSES = [
    "asthma",
    "diabetes",
    "hypertension",
    "thyroid disease",
    "tuberculosis",
    "pneumonia"
]


def mentioned(text, pattern):
    """Detect a term while excluding simple negations."""

    for match in re.finditer(pattern, text, re.I):
        before = text[max(0, match.start() - 45):match.start()]
        before = re.split(r"[.,;!?]", before)[-1]

        if re.search(
            r"\b(?:no|not|without|denies|never had|"
            r"don't have|doesn't have|do not have)\s+"
            r"(?:(?:any|a|an)\s+)?$",
            before,
            re.I
        ):
            continue

        return True

    return False


def extract_label(text, labels):
    """Extract information from labelled medical history."""

    names = "|".join(re.escape(x) for x in labels)

    pattern = (
        rf"\b(?:{names})\s*:\s*(.*?)"
        r"(?=\s+(?:symptoms?|allergies|medications?|"
        r"medicines?|previous illnesses|past medical history)"
        r"\s*:|$)"
    )

    match = re.search(pattern, text, re.I)

    if match:
        return match.group(1).strip(" .;,") or None

    return None


def generate_summary(history_text):
    """
    Accept medical history text and return
    a structured patient case history summary.
    """

    if not isinstance(history_text, str):
        raise TypeError("Medical history must be a string")

    text = re.sub(r"\s+", " ", history_text).strip()

    if not text:
        return (
            "PATIENT CASE HISTORY\n"
            "--------------------\n"
            "No medical history provided."
        )

    # 1. Extract symptoms
    symptoms = extract_label(
        text, ["symptoms", "symptom"]
    )

    if not symptoms:
        found = [
            name
            for name, patterns in SYMPTOMS.items()
            if any(mentioned(text, p) for p in patterns)
        ]

        symptoms = ", ".join(found) if found else None

    # 2. Extract allergies
    allergies = extract_label(
        text, ["allergies", "allergy"]
    )

    if not allergies:
        match = re.search(
            r"\ballergic to\s+(.+?)(?=[.!;]|$)",
            text,
            re.I
        )

        if match:
            allergies = match.group(1).strip()

    if re.search(
        r"\b(?:no known allergies|no allergies)\b",
        text,
        re.I
    ):
        allergies = "No known allergies reported"

    # 3. Extract medications
    medications = extract_label(
        text,
        ["medications", "medication", "medicine"]
    )

    if not medications:
        found = [
            medicine
            for medicine in MEDICINES
            if mentioned(
                text,
                rf"\b{re.escape(medicine)}\b"
            )
        ]

        medications = ", ".join(found) if found else None

    # Explicitly no medications
    if re.search(
        r"\b(?:not taking any medications?|"
        r"no (?:current )?medications?|"
        r"not on any medications?)\b",
        text,
        re.I
    ):
        medications = "None reported"

    # 4. Extract previous illnesses
    previous = extract_label(
        text,
        ["previous illnesses", "past medical history"]
    )

    if not previous:
        found = [
            illness
            for illness in ILLNESSES
            if mentioned(
                text,
                rf"\b{re.escape(illness)}\b"
            )
        ]

        previous = ", ".join(found) if found else None

    # Explicitly no previous illnesses
    if re.search(
        r"\b(?:no previous illnesses|"
        r"no past medical history|"
        r"no known previous illnesses)\b",
        text,
        re.I
    ):
        previous = "None reported"

    # 5. Generate structured summary
    summary = (
        "PATIENT CASE HISTORY\n"
        "--------------------\n"
        f"Symptoms: {symptoms or 'Not reported'}\n"
        f"Allergies: {allergies or 'Not reported'}\n"
        f"Medications: {medications or 'Not reported'}\n"
        f"Previous Illnesses: {previous or 'Not reported'}"
    )

    return summary


# Test the AI processor
if __name__ == "__main__":

    history = (
        "Patient has cough but no fever. "
        "No known allergies. "
        "Not taking any medications. "
        "No previous illnesses."
    )

    print(generate_summary(history))
