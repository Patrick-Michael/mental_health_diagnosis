
import json
import sys

from rules import DEPRESSION, ANXIETY, MANIA, KNOWN_SYMPTOMS, CLASSIFICATION_CRITERIA


def match_symptoms(symptoms, group):
    return symptoms & group


def check_classifications(depression, anxiety, mania):
    groups = {
        "depression": depression,
        "anxiety": anxiety,
        "mania": mania
    }

    disorders = []

    for disorder, requirements in CLASSIFICATION_CRITERIA.items():
        satisfied = True

        for group, criteria in requirements.items():
            matched = groups[group]

            enough_symptoms = len(matched) >= criteria["minimum"]
            core_present = bool(matched & set(criteria["core_any"]))

            if not enough_symptoms or not core_present:
                satisfied = False
                break

        if satisfied:
            disorders.append(disorder)

    return disorders


def classify(data):
    # Validate input
    if not isinstance(data, dict) or not isinstance(
        data.get("symptoms"), list
    ):
        raise ValueError("Expected JSON object with a symptoms list.")

    symptoms = data["symptoms"]
    
# Throw an error if any symptom is not a string
    if any(not isinstance(s, str) for s in symptoms):
        raise ValueError("Symptoms must be strings.")

    symptoms = set(symptoms)

    unknown = symptoms - KNOWN_SYMPTOMS
    if unknown:
        raise ValueError(f"Unknown symptoms: {sorted(unknown)}")

    # Match symptoms
    depression = match_symptoms(symptoms, DEPRESSION)
    anxiety = match_symptoms(symptoms, ANXIETY)
    mania = match_symptoms(symptoms, MANIA)

    # Run inference
    disorders = check_classifications(
        depression, anxiety, mania
    )

    # Return structured result
    return {
        "symptoms": sorted(symptoms),
        "disorders": disorders
    }


if __name__ == "__main__":
    try:
        data = json.load(sys.stdin)
        result = classify(data)
        print(json.dumps(result, indent=2))
    except (ValueError, json.JSONDecodeError) as error:
        print(f"Error: {error}", file=sys.stderr)
        sys.exit(1)
