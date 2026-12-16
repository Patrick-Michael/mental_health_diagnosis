
import json
import requests
from symptom_map import symptom_map


OLLAMA_URL = "http://localhost:11434/api/generate"
OLLAMA_MODEL = "llama3.2:3b"


def extract_symptom_phrases(user_text: str, model: str = OLLAMA_MODEL) -> list[dict[str, str]]:
    if not user_text.strip():
        return []

    allowed_symptoms = "\n".join(
        f"- {item['class'].removeprefix('ex:')}: "
        f"{item['display']} ({', '.join(item['variants'][:3])})"
        for item in symptom_map
    )

    prompt = f"""
You are a symptom information extractor.

Extract symptoms explicitly supported by the user's text and
identify their standardized IDs using this symptom vocabulary:

{allowed_symptoms}

Return ONLY a valid JSON array. No explanations, code, or markdown.

Each item must contain:
- "phrase": short symptom phrase from the user's wording
- "source": shortest exact supporting quote from the user's text
- "symptom_id": the corresponding ID from the allowed vocabulary

Rules:
- Use ONLY symptom IDs from the provided vocabulary.
- Do not infer diagnoses or invent symptoms.
- Do not assign symptoms that the user explicitly denies.
- Use short, complete symptom phrases.
- Do not split one symptom into incomplete words.
- The source must be an exact quote from the user's text.
- If no symptoms are present, return [].

Good example:
Input:
"I feel sad all the time and I cant sleep"

Output:
[
  {{"phrase": "sad", "source": "I feel sad all the time", "symptom_id": "DepressedMood"}},
  {{"phrase": "cant sleep", "source": "I cant sleep", "symptom_id": "Insomnia"}}
]

Good example:
Input:
"I am losing weight and I don't want to eat"

Output:
[
  {{"phrase": "losing weight", "source": "I am losing weight", "symptom_id": "WeightLoss"}},
  {{"phrase": "don't want to eat", "source": "I don't want to eat", "symptom_id": "AppetiteDecrease"}}
]

Bad example:
[
  {{"phrase": "can", "source": "I cant sleep", "symptom_id": "Insomnia"}},
  {{"phrase": "sleep", "source": "I cant sleep", "symptom_id": "Insomnia"}}
]

User text:
{user_text}

Return JSON only.
""".strip()

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": model,
            "prompt": prompt,
            "stream": False,
            "keep_alive": -1,
            "options": {"temperature": 0},
            "format": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "phrase": {"type": "string"},
                        "source": {"type": "string"},
                        "symptom_id": {
                            "type": "string",
                            "enum": [
                                item["class"].removeprefix("ex:")
                                for item in symptom_map
                            ]
                        }
                    },
                    "required": ["phrase", "source", "symptom_id"],
                    "additionalProperties": False
                }
            }
        },
        timeout=60
    )
    response.raise_for_status()

    symptoms = json.loads(response.json()["response"])

    if not isinstance(symptoms, list):
        raise ValueError("Expected a JSON array from Ollama.")

    return symptoms
