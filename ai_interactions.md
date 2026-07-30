# AI Interactions Log

> **Stretch features only.** Only fill in the sections that apply to stretch features you attempted. If you did not attempt a stretch feature, leave its section blank or delete it. This file is not required for the core project.

---

## Agent Workflow (SF7)

> Document your experience using an AI agent (e.g., Cursor Agent, Claude, Copilot) to make multi-step changes autonomously.

**What task did you give the agent?**

I used the AI assistant to help implement and document the PawPal+ project, including adding AI parsing logic, emergency guardrails, and documentation updates.

**What did the agent do?**

- Reviewed the existing project files and suggested the correct LangChain namespace imports for the installed packages.
- Added `ai_agent.py` with `PetTask`, medical guardrail detection, and LLM parsing boilerplate.
- Updated `app.py` to wire the UI to the AI agent and handle missing Anthropic API keys safely.
- Created `test_harness.py` to evaluate guardrail and parsing reliability.
- Improved documentation in `README.md` and generated `model_card.md` for responsible AI reflection.

**What did you have to verify or fix manually?**

- Confirmed the package import paths and runtime compatibility with the installed Python environment.
- Fixed a malformed conditional block in `app.py` after the AI-assisted edit.
- Reviewed and polished the README content to ensure it matched project requirements.

---

## Prompt Comparison (SF11)

> Compare two different prompts (or two different models) on the same task.

| | Option A | Option B |
|-|----------|----------|
| **Model / tool used** | Claude via Anthropic | None |
| **Prompt** | Natural-language pet task input | Manual task form input |
| **Response summary** | Parsed free text into structured task fields | No AI parsing; direct UI task creation |
| **What was useful** | Reduced friction for task entry | Reliable when AI key is missing or invalid |
| **Problems noticed** | Requires valid API key and model connectivity | More typing for the user |
| **Decision** | Use AI parsing with guardrails where possible | Keep manual entry as fallback |

**Which approach did you use in your final implementation and why?**

I used the AI parsing approach for smart natural-language scheduling, but preserved manual entry as a robust fallback. This gives the app AI capability while ensuring it still works when the model or API key is unavailable.
