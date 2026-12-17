# Mental Health Diagnosis

## Project overview

This project is developed as part of MSc. Global Public Health Digital Health module. It demonstrates the design and development of a simplified knowledge-based diagnostic system.

It uses a simple input-output pipeline, utilizing structured and freeform text input, for knowledgeable and non-knowledgeable users respectively. A dropdown menu is used for structured input, while an LLM is used to extract symptoms from freeform text input.

The standardized symptom input from both methods is evaluated by an inference engine against a rule-based knowledge base to determine results in the form of disorders and conditions.

The visualized results and logic are then used as an interactive output, demonstrating the entire data journey.

The developed system is distributed as a TryOmarchy plugin for convenience purposes.

## Demonstration

### Structured input

Symptom selection using a searchable dropdown menu.

![Structured input](media/structured-input.png)

Rule evaluation using the selected symptoms.

![Structured inference](media/structured-inference.png)

### Freeform text input

Symptom description using natural language.

![Freeform input](media/freeform-input.png)

LLM-based symptom extraction, standardization, and subsequent rule evaluation.

![Freeform inference](media/freeform-inference.png)

### Interactive exploration

Individual connections can be highlighted and explored, allowing users to inspect the relationship between the original input and the resulting rule evaluation.

![Inference exploration](media/inference-exploration.png)

## System design

| Component | File | Responsibility |
|---|---|---|
| Input processing | [`symptom_map.py`](symptom_map.py) | Defines symptom identifiers, display names, and linguistic variants. |
| | [`llm_extractor.py`](llm_extractor.py) | Extracts and standardizes symptoms from freeform text using a local LLM. |
| Knowledge and inference | [`rules.py`](rules.py) | Defines symptom groups and disorder classification criteria. |
| | [`classifier.py`](classifier.py) | Evaluates standardized symptom input against the classification rules. |
| System integration | [`api.py`](api.py) | Connects input processing, inference, and the frontend using FastAPI. |
| Interface and visualization | [`src/index.md`](src/index.md) | Implements the input methods and interactive visualization using Observable and D3. |
| | [`dist/`](dist/) | Contains the compiled frontend. |
| Plugin distribution | [`manifest.json`](manifest.json) | Defines the Omarchy plugin. |
| | [`Service.qml`](Service.qml) | Registers the application in the application launcher. |
| | [`launch.sh`](launch.sh) | Manages application startup, service execution, and shutdown. |
| | [`install.sh`](install.sh) | Installs missing dependencies and registers and enables the plugin. |

<p align="center">
  <img src="media/pipeline-structure.svg" alt="Functional architecture">
</p>

## Installation

The plugin requires a TryOmarchy system with Chromium installed.

Run the following commands in the terminal:

```bash
git clone https://github.com/Patrick-Michael/mental_health_diagnosis.git
cd mental_health_diagnosis
bash install.sh
```

The installation script installs missing dependencies and registers and enables the plugin.

Once installed, search for **Mental Health Diagnosis** in the application launcher. The required Ollama model (`llama3.2:3b`) is automatically downloaded if not already available.
