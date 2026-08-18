# 🐾 PawPal+ — AI Pet Care Scheduler

PawPal+ is an AI-assisted pet care scheduling application built with Python and Streamlit. It helps pet owners organize daily care tasks using either manual task entry or natural-language instructions.

The project combines AI task parsing, structured validation, safety guardrails, scheduling logic, and reliability testing in one application.

## ✨ Features

- Add and manage pet profiles
- Create pet care tasks manually
- Schedule tasks using natural-language prompts
- AI-powered task extraction using Google Gemini
- Structured AI output validation with Pydantic
- Emergency and medical-language guardrails
- Automatic task priority assignment
- Daily, weekly, and one-time task support
- Schedule sorting by time
- Schedule conflict detection
- Local fallback parser for selected AI/API failures
- Reliability testing with a custom test harness
- Interactive Streamlit interface

## 🤖 Smart AI Scheduling

Instead of filling out every field manually, users can describe a task naturally.

Example:

```text
Walk Max every day at 4 PM for 30 minutes
```

PawPal+ converts the request into structured task information such as:

```text
Pet: Max
Task: Walk
Time: 16:00
Duration: 30 minutes
Priority: 2
Frequency: Daily
```

The structured result is validated before it is added to the pet's schedule.

## 🛡️ Safety Guardrails

PawPal+ checks user input for potentially urgent pet-health language before sending a scheduling request to the AI model.

Examples include:

- vomiting
- bleeding
- seizures
- difficulty breathing
- choking
- poisoning
- chocolate ingestion
- collapse or unresponsiveness

If an emergency phrase is detected, PawPal+ blocks normal task scheduling and directs the user to contact a veterinarian.

> PawPal+ is a scheduling application and is not a substitute for professional veterinary care.

## 🧠 Structured AI Output

AI responses are converted into a `PetTask` model using Pydantic.

The application validates fields including:

- Pet name
- Task title
- Start time
- Duration
- Priority
- Frequency

For example, start time must use the `HH:MM` 24-hour format, and frequency must be one of:

```text
Once
Daily
Weekly
```

This prevents malformed AI output from being added directly to the scheduling system.

## 🔄 Fallback Handling

PawPal+ includes a lightweight local parser that can handle common pet-care requests when selected Gemini API failures occur.

The fallback parser can extract basic information such as:

- Pet name
- Task type
- Time
- Duration
- Frequency
- Priority

This provides graceful degradation when the external AI service encounters supported authentication, quota, service, or output-parsing failures.

## 🏗️ Architecture

The project is separated into several components:

### `app.py`

Streamlit user interface responsible for:

- Pet management
- Manual task entry
- AI scheduling
- Schedule generation
- User feedback and validation messages

### `ai_agent.py`

AI and safety layer responsible for:

- Medical/emergency guardrails
- Gemini integration
- Prompt construction
- Structured output parsing
- Pydantic validation
- Local fallback parsing

### `pawpal_system.py`

Core application logic containing:

- `Owner`
- `Pet`
- `Task`
- `Scheduler`

The scheduler handles task collection, time sorting, and conflict detection.

### `test_harness.py`

Reliability evaluation used to test AI parsing and guardrail behavior across multiple prompts.

## 🔄 Application Flow

```text
User
  │
  ▼
Streamlit UI
  │
  ├──────────────► Manual Task Entry
  │
  ▼
Natural-Language Request
  │
  ▼
Safety Guardrail
  │
  ├── Emergency detected ──► Block scheduling / show warning
  │
  ▼
Gemini Task Parser
  │
  ▼
Pydantic Validation
  │
  ▼
Pet / Task Model
  │
  ▼
Scheduler
  │
  ▼
Sorted Pet Care Plan
```

## 🛠️ Technologies Used

- Python
- Streamlit
- Google Gemini
- LangChain Google GenAI
- Pydantic
- Pytest
- Git & GitHub

## 📁 Project Structure

```text
applied-ai-system-final/
├── app.py
├── ai_agent.py
├── pawpal_system.py
├── main.py
├── test_pawpal.py
├── test_harness.py
├── test_harness_results.md
├── requirements.txt
├── README.md
├── model_card.md
├── reflection.md
├── ai_interactions.md
├── assets/
└── diagrams/
    ├── architecture.mmd
    ├── uml.mmd
    ├── uml.png
    └── uml.svg
```

## 🚀 Setup

Clone the repository:

```bash
git clone https://github.com/pprakriti/applied-ai-system-final.git
cd applied-ai-system-final
```

Create a virtual environment:

```bash
python3 -m venv venv
```

Activate it:

```bash
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## 🔑 Gemini API Key

AI scheduling requires a Google Gemini API key.

Set the key as an environment variable:

```bash
export GOOGLE_API_KEY="your_api_key_here"
```

Never commit API keys to GitHub.

The `.gitignore` file excludes local environment and secret files such as `.env` and Streamlit secrets.

## ▶️ Run PawPal+

Start the Streamlit application:

```bash
streamlit run app.py
```

Streamlit will display a local address such as:

```text
http://localhost:8501
```

Open it in your browser.

## 🧪 Example Usage

### Manual Scheduling

Create a pet:

```text
Name: Max
Species: Dog
```

Then create a task:

```text
Task: Morning walk
Time: 08:00
Duration: 30 minutes
Priority: High
Frequency: Daily
```

### AI Scheduling

Enter:

```text
Feed Max every day at 6 PM for 15 minutes
```

PawPal+ parses the request, validates the structured output, and adds the task to the schedule.

### Safety Guardrail

Enter a potentially urgent request such as:

```text
Max is vomiting and having difficulty breathing.
```

PawPal+ detects the emergency language and prevents it from being treated as a normal scheduling request.

## 🧪 Testing

Run the automated tests with:

```bash
pytest
```

The project also contains a reliability harness:

```bash
python test_harness.py
```

The harness evaluates guardrail and AI-parsing behavior across predefined prompts.

> Reliability results can depend on the configured AI model, API availability, and the version of the evaluation harness. Run the harness again after changing the model or parsing logic before reporting current metrics.

## 🎯 What I Learned

This project helped me gain hands-on experience with:

- Integrating an LLM into an application
- Prompt engineering for structured output
- Pydantic validation
- Designing AI safety guardrails
- Handling non-deterministic AI output
- Graceful handling of external API failures
- Building fallback behavior
- Testing AI-assisted workflows
- Separating UI, AI, and application logic
- Building an interactive application with Streamlit

## 🔮 Future Improvements

Possible future improvements include:

- Persistent pet and task storage
- User authentication
- Calendar integration
- Reminder notifications
- More comprehensive emergency-language detection
- Expanded automated AI evaluation datasets
- Additional scheduling conflict resolution
- Deployment for public access

## 📚 Additional Documentation

The repository also includes:

- `model_card.md` — model behavior and limitations
- `reflection.md` — project reflection
- `ai_interactions.md` — AI development interactions
- `test_harness_results.md` — reliability evaluation output
- `diagrams/` — architecture and UML diagrams

## 👩‍💻 Author

**Prakriti Pokharel**

GitHub repository:  
`https://github.com/pprakriti/applied-ai-system-final`

Built as an applied AI project for Codepath course.