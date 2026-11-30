# TestPilot AI — AI Test Case Generator Agent

A local-first Streamlit application that turns plain-language software requirements into structured manual QA test cases using an Ollama-hosted local LLM and LangChain.

## Features

- Requirement understanding and concise feature summary
- Agent-selected positive, negative and edge scenario categories
- Structured test cases: preconditions, steps, test data, expected result and priority
- Strict Python-side JSON and field validation
- Edit and delete generated cases before saving
- Persistent SQLite history across app restarts
- CSV export using Pandas
- Clear handling for empty input, invalid model output and Ollama connection/model errors

## Architecture

```text
User requirement
      |
      v
Streamlit UI (app.py)
      |
      v
TestCaseAgent (agent.py) ---- LangChain ChatOllama ---- Ollama local model
      |                                                    |
      +<---------------- JSON response -------------------+
      |
      v
Python validation (test_case_generator.py)
      |
      +----> Session review / edit / delete
      |
      +----> SQLite persistence (database.py)
      |
      +----> Pandas CSV export (export_utils.py)
```

The agent performs a bounded workflow: understand the requirement, select scenario categories, generate test cases, then validate the structured response in Python. It is a single-agent orchestration, not a multi-agent system.

## Requirements

- Python 3.10 or newer (Python 3.11 recommended)
- Ollama installed and running
- A model downloaded in Ollama (default: `llama3.2`)
- Internet access only for initial Python dependency/model downloads; inference runs locally

## Setup and run

### 1. Download and install Ollama

Install Ollama from [https://ollama.com](https://ollama.com), then open a terminal.

```bash
ollama pull llama3.2
```

If Ollama is not already running, start it:

```bash
ollama serve
```

Keep the Ollama terminal running. On many desktop installations, Ollama starts automatically.

### 2. Open the project in VS Code

Extract the ZIP, open the `ai-test-case-generator-agent` folder in VS Code, then open its integrated terminal.

### 3. Create a virtual environment

**Windows PowerShell**
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, run:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1
```

**macOS / Linux**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 4. Install Python dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 5. Launch

```bash
streamlit run app.py
```

Streamlit prints a local URL, usually `http://localhost:8501`. Open it in your browser.

## Use the application

1. Enter a feature requirement in the **Generate & review** tab.
2. Select the Ollama model in the sidebar. The default is `llama3.2`.
3. Click **Generate test cases**.
4. Review the agent's feature summary, extracted requirements, selected categories and assumptions.
5. Edit or delete cases as required.
6. Click **Save to history** to persist the run in SQLite.
7. Download the reviewed cases as CSV.

The SQLite database is created automatically at `data/testpilot.db` the first time the app runs. It is intentionally excluded from Git.

## Run tests

```bash
python -m unittest discover -s tests -v
```

The unit tests cover response validation, malformed output, CSV export and SQLite persistence without requiring Ollama.

## Project structure

```text
ai-test-case-generator-agent/
├── app.py
├── agent.py
├── test_case_generator.py
├── prompts.py
├── database.py
├── export_utils.py
├── requirements.txt
├── .gitignore
├── README.md
└── tests/
    ├── __init__.py
    └── test_core.py
```

## Prompt and response contract

The model is instructed to return a JSON object with:

- `analysis`: `feature_summary`, `key_requirements`, `selected_categories`, `assumptions`
- `test_cases`: an array of cases containing `id`, `category`, `title`, `preconditions`, `steps`, `test_data`, `expected_result`, `priority`

Python validates required fields, non-empty text, allowed categories and priorities, non-empty steps, maximum case count and sequential IDs (`TC-001`, ...). Invalid output is rejected rather than displayed or saved.

## Database design

- `runs`: one row per saved requirement generation, including the analysis JSON, model name and timestamp.
- `test_cases`: child rows linked to a run through a foreign key with cascade delete.

## Troubleshooting

**Cannot connect to Ollama**
- Check Ollama is installed and running.
- Run `ollama serve` in a terminal if needed.
- Confirm the sidebar URL is `http://localhost:11434`.

**Model not found**
- Run `ollama list` to inspect installed models.
- Pull the selected model, e.g. `ollama pull llama3.2`.
- Enter the exact model tag shown by `ollama list` in the sidebar.

**Generation is slow or fails**
- Local inference depends on available RAM/CPU/GPU and model size.
- Try a smaller model such as `llama3.2`.
- Reduce the maximum test cases and make the requirement more focused.

**PowerShell virtual environment activation is blocked**
- Use the process-scoped execution policy command in the setup section, or use Command Prompt activation: `.venv\\Scripts\\activate.bat`.

## Resume-ready project description

**AI Test Case Generator Agent | Python, Streamlit, LangChain, Ollama, SQLite, Pandas**
- Built a local-first AI-powered QA assistant that transforms natural-language software requirements into structured positive, negative and edge-case test scenarios.
- Orchestrated requirement analysis and structured generation using LangChain with an Ollama-hosted local LLM.
- Implemented deterministic JSON validation, editable test-case review, SQLite-backed generation history and Pandas CSV export.
- Added input validation and graceful handling for malformed model output and local inference failures.

## Viva preparation

Be ready to explain:
1. Why a local model and Ollama were selected.
2. How the prompt constrains the response to a predictable JSON contract.
3. How the agent moves through understanding, category selection and generation.
4. Why model output is untrusted and validated by Python.
5. How SQLite's `runs` and `test_cases` tables are related.
6. How editing, deletion, history reload and CSV export work.
7. Limitations: generated cases need human review; model output can vary; the application does not execute tests against a real product.

## Responsible use

AI-generated test cases are drafts. A QA professional must review expected behavior, assumptions, test data and coverage before using them for actual testing. Do not enter secrets, credentials or sensitive production data into prompts.
