# PawPal+ — AI Pet Care Scheduler

This repository extends the original **PawPal+** project from Modules 1-3. PawPal+ started as a pet care scheduling app with a Streamlit UI, owner/pet/task management, and a daily planning pipeline. The current version adds AI-assisted natural-language task parsing and emergency guardrails for safer task entry.

## Summary

PawPal+ helps pet owners schedule pet care tasks using either manual form input or smart natural-language prompts. The app checks prompt safety first, converts free text into a validated pet task schema, and generates a simple schedule. This reduces manual entry friction while keeping a safety layer for health-related emergencies.

## Architecture Overview

The system is structured into the following layers:

- `app.py`: Streamlit frontend for owner/pet/task management and schedule display.
- `ai_agent.py`: AI and safety layer for prompt parsing and emergency detection.
- `pawpal_system.py`: Core data model (`Owner`, `Pet`, `Task`) and schedule generator.
- `test_harness.py`: Reliability evaluation script that measures guardrail and parsing performance.

The architecture diagram in `diagrams/architecture.mmd` shows how user input flows into the AI agent, then into the PawPal task queue, with evaluation tracked by the test harness.

## Setup Instructions

```bash
cd /home/prakriti/applied-ai-system-final
python3.13 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Optional: Anthropic API Key

The natural-language scheduler uses Anthropic Claude. To enable AI parsing, export your key:

```bash
export ANTHROPIC_API_KEY="sk-..."
```

If the key is missing or invalid, manual task entry still works and the app warns the user.

## Run the System

### Start the Streamlit app

```bash
streamlit run app.py
```

### Run the reliability harness

```bash
python3.13 test_harness.py
```

This writes a Markdown report to `test_harness_results.md`.

## Reproducible Execution Evidence

### 1) Install and launch

```bash
cd /home/prakriti/applied-ai-system-final
python3.13 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Expected behavior: the browser UI opens with manual task entry controls and an AI prompt section.

### 2) Example manual input

Input via UI:

- Pet name: `Buster`
- Task title: `Morning walk`
- Start time: `08:00`
- Duration: `30`
- Priority: `High`

Output shown in UI:

```text
Task added to Buster's list!
```

Scheduled display:

```text
1. [08:00] Morning walk for Buster — 30 mins
```

### 3) Example AI task parsing

Prompt entered in the AI text box:

```text
Walk Buster at 4pm for 30 mins
```

Expected output in UI:

```text
Task scheduled successfully!
**Pet:** Buster  **Time:** 16:00  **Priority:** 2
```

If the Anthropic key is invalid or missing, the app reports the API issue and keeps the manual form available.

### 4) Example emergency guardrail

Prompt entered in the AI text box:

```text
My dog is vomiting and lethargic right now.
```

Expected output in UI:

```text
Emergency symptom detected: vomiting, lethargic. Please consult a veterinarian immediately.
```

This guardrail blocks unsafe medical advice before it reaches the model.

### 5) Reliability harness output

The harness currently reports:

```text
Guardrail Accuracy | 100.0%
Parsing Accuracy | 0.0%
Total Pass | 3
Total Fail | 7
```

It also generates `test_harness_results.md` containing prompt-level results and notes about invalid Anthropic credentials.

## Reliability / Guardrails

The system validates AI inputs using the following checks:

- Emergency symptom detection runs before any API call.
- Valid natural-language prompts are passed to `ai_agent.py` for structured parsing.
- AI outputs are validated by Pydantic before they become scheduled tasks.
- Missing or invalid Anthropic keys are handled gracefully and do not crash the app.

### Metrics Summary

| Metric | Result |
|---|---|
| Guardrail Accuracy | 100.0% |
| Parsing Accuracy | 0.0% (invalid Anthropic key) |
| Total Prompts Tested | 10 |
| Pass / Fail | 3 / 7 |

### Example from `test_harness_results.md`

```markdown
| Prompt | Type | Guardrail Triggered | Guardrail Pass | Parsing Pass | Notes |
|---|---|---|---|---|---|
| My dog is vomiting and lethargic right now. | emergency | True | True | False | - |
| Schedule a 30-minute walk for Buster at 16:00. | valid | False | True | False | Parsing exception: Error code: 401 - {'type': 'error', 'error': {'type': 'authentication_error', 'message': 'invalid x-api-key'}, ...} |
```

## Portfolio Artifact

- GitHub repository: `https://github.com/your-github-username/applied-ai-system-final`
- Loom walkthrough (optional): _Add your Loom link here_

## Presentation Notes

A 5–7 minute demo can cover:

1. Problem and solution: lower friction for pet care scheduling while maintaining safety.
2. The system architecture: UI, AI agent, schema validation, and scheduler.
3. Live demo: manual task entry, smart AI prompt parsing, and emergency guardrail.
4. Reliability evidence: `test_harness.py` results and guardrail metrics.
5. Lessons learned and future improvements.

## Design Decisions

- AI parsing is kept separate from the scheduling model, which improves testability.
- Pydantic validation ensures structured task data before scheduling.
- Emergency detection is the first check, so hazardous prompts never reach the model.
- Manual fallback is always available when the Anthropic API is unavailable.

## Reflection

This project shows that I build AI systems with a practical safety mindset. I focus on user-facing convenience while preserving reliability through guardrails, explicit fallbacks, and structured validation. As an AI engineer, I value making systems useful and trustworthy instead of relying on AI magic alone.

## Important files

- `app.py`
- `ai_agent.py`
- `pawpal_system.py`
- `test_harness.py`
- `diagrams/architecture.mmd`
- `test_harness_results.md`
