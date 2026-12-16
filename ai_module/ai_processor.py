import re


# ---------- COMMON SYMPTOMS ----------

SYMPTOMS = {
    "fever": r"\b(?:fever|feverish)\b",
    "headache": r"\b(?:headaches?|head pain)\b",
    "cold": r"\bcold\b",
    "cough": r"\bcough(?:ing)?\b",
    "stomach pain": r"\b(?:stomach pain|abdominal pain)\b",
    "vomiting": r"\bvomit(?:ing|ed)?\b",
    "dizziness": r"\bdizz(?:y|iness)\b",
    "sore throat": r"\bsore throat\b",
    "fatigue": r"\b(?:fatigue|weakness)\b",
    "diarrhea": r"\bdiarrh(?:ea|oea)\b"
}


# ---------- MEDICAL LABELS ----------

LABELS = {
    "symptoms": "symptoms?",
    "allergies": "allerg(?:y|ies)",
    "medications": "medications?|medicines?",
    "previous": "previous illnesses|past medical history",
    "other": "patient name|name|age|duration"
}


# ---------- EXTRACT LABELLED INFORMATION ----------

def parse_history(text):

    pattern = r"\b(?:" + "|".join(
        f"(?P<{key}>{value})"
        for key, value in LABELS.items()
    ) + r")\s*:"

    matches = list(re.finditer(pattern, text, re.I))

    fields = {}

    for i, match in enumerate(matches):

        if i + 1 < len(matches):
            end = matches[i + 1].start()
        else:
            end = len(text)

        value = text[match.end():end].strip(" \n\t;,.")

        if value:

            key = match.lastgroup

            fields.setdefault(key, []).append(value)

    if matches:
        free_text = text[:matches[0].start()]
    else:
        free_text = text

    return fields, free_text


# ---------- FILTER PATIENT INFORMATION ----------

def patient_clauses(text):

    clauses = re.split(
        r"\.(?!\d)|[;!?\n]+|\b(?:but|however)\b",
        text,
        flags=re.I
    )

    for clause in clauses:

        clause = clause.strip(" ,")

        if not clause:
            continue

        # Avoid confusing family history with patient history

        if re.search(
            r"\b(?:mother|father|sister|brother|son|"
            r"daughter|wife|husband|parents?|family|"
            r"grandmother|grandfather|friend)\b",
            clause,
            re.I
        ):
            continue

        # Avoid uncertain or hypothetical statements

        if re.search(
            r"\b(?:possible|possibly|suspected|"
            r"might|maybe|if|rule out)\b",
            clause,
            re.I
        ):
            continue

        yield clause


# ---------- NEGATION DETECTION ----------

def mentioned(clause, pattern):

    for match in re.finditer(pattern, clause, re.I):

        before = clause[:match.start()]

        cues = list(re.finditer(
            r"\b(?:(?P<negative>"
            r"no|not\s+(?:have|has|report|reports|"
            r"experience|experiences)|not|without|"
            r"denies|denied|never\s+(?:had|has|have)|"
            r"never|negative for)"
            r"|(?P<positive>"
            r"has|have|reports?|experiences?|"
            r"developed|complains of))\b",
            before,
            re.I
        ))

        if cues and cues[-1].lastgroup == "negative":
            continue

        after = clause[match.end():]

        if re.match(
            r"\s+(?:is\s+)?(?:absent|denied|negative)\b",
            after,
            re.I
        ):
            continue

        return True

    return False


# ---------- REMOVE DUPLICATE INFORMATION ----------

def unique_join(values):

    if not values:
        return None

    return "; ".join(dict.fromkeys(values))


# ---------- GENERATE MEDICAL SUMMARY ----------

def generate_summary(history_text):

    if not isinstance(history_text, str):

        raise TypeError(
            "Medical history must be a string"
        )

    text = history_text.strip()

    if not text:

        return (
            "PATIENT CASE HISTORY\n"
            "--------------------\n"
            "No medical history provided."
        )

    fields, free_text = parse_history(text)

    clauses = list(patient_clauses(free_text))

    # ---------- 1. SYMPTOMS ----------

    symptoms = unique_join(
        fields.get("symptoms", [])
    )

    if not symptoms:

        found = [
            name
            for name, pattern in SYMPTOMS.items()
            if any(
                mentioned(clause, pattern)
                for clause in clauses
            )
        ]

        symptoms = ", ".join(found) if found else None

    # ---------- 2. ALLERGIES ----------

    allergies = list(
        fields.get("allergies", [])
    )

    # ---------- 3. MEDICATIONS ----------

    medications = list(
        fields.get("medications", [])
    )

    # ---------- 4. PREVIOUS ILLNESSES ----------

    previous = list(
        fields.get("previous", [])
    )

    for clause in clauses:

                # Allergy extraction

        if re.fullmatch(
            r"(?:no known allergies|no allergies)",
            clause,
            re.I
        ):
            allergies.append("No known allergies reported")

        elif re.search(
            r"\b(?:not allergic to|no allergy to|denies allergy to)\b",
            clause,
            re.I
        ):
            negative_allergy = re.sub(
                r"^.*?\b(?:not allergic to|no allergy to|denies allergy to)\s*",
                "No allergy to ",
                clause,
                flags=re.I
            )
            allergies.append(negative_allergy.strip() + " reported")

        elif re.search(r"\ballergic to\b", clause, re.I):
            allergies.append(clause)
        # Medication extraction

        if re.fullmatch(
            r"(?:not taking any medications?|"
            r"no (?:current )?medications?|"
            r"not on any medications?)",
            clause,
            re.I
        ):

            medications.append("None reported")

        elif re.search(
            r"\b(?:taking|currently on|"
            r"currently using|prescribed|"
            r"no (?:current )?medications?)\b",
            clause,
            re.I
        ):

            medications.append(clause)

        # Previous illness extraction

        if re.fullmatch(
            r"(?:no (?:known )?previous illnesses|"
            r"no past medical history)",
            clause,
            re.I
        ):

            previous.append("None reported")

        elif re.search(
            r"\b(?:history of|previously had|"
            r"past illness|previous illnesses|"
            r"past medical history)\b",
            clause,
            re.I
        ):

            previous.append(clause)

    # ---------- 5. STRUCTURED SUMMARY ----------

    summary = (
        "PATIENT CASE HISTORY\n"
        "--------------------\n"
        f"Symptoms: {symptoms or 'Not reported'}\n"
        f"Allergies: {unique_join(allergies) or 'Not reported'}\n"
        f"Medications: {unique_join(medications) or 'Not reported'}\n"
        f"Previous Illnesses: {unique_join(previous) or 'Not reported'}"
    )

    return summary + "\n\nNote: AI-generated summary. Requires doctor review."


# ---------- TEST AI PROCESSOR ----------

if __name__ == "__main__":

    print("\n================================")
    print("    MEDIKIOSK AI PROCESSOR")
    print("================================")

    history = input(
        "\nEnter patient medical history:\n"
    ).strip()

    print("\n" + generate_summary(history))

    print(
        "\nIMPORTANT: Verify the summary "
        "against the original patient history."
    )
