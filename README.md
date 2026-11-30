
# TestPilot AI – AI Test Case Generator Agent

## Project Overview

TestPilot AI is an AI-powered Test Case Generator Agent that automatically analyzes software requirements written in plain English and generates structured software test cases.

The application uses a locally running Large Language Model (LLM) through Ollama to identify key requirements and generate Positive, Negative, and Edge test cases. It provides an interactive dashboard where users can review, edit, delete, save, and export generated test cases.

## Objectives

- Automate test case generation from software requirements.
- Reduce manual effort in software testing.
- Generate positive, negative, and edge test scenarios.
- Provide structured and understandable test cases.
- Allow users to review and manage generated test cases.

## Features

- **Requirement Analysis:** Analyzes software requirements entered in plain English.
- **AI Test Case Generation:** Generates test cases using a local LLM.
- **Test Case Categories:** Supports Positive, Negative, and Edge test cases.
- **Test Case Details:** Includes ID, title, category, preconditions, steps, test data, expected result, and priority.
- **Edit Test Cases:** Allows users to modify generated test cases.
- **Delete Test Cases:** Allows users to remove unwanted test cases.
- **Save History:** Stores generated test cases in an SQLite database.
- **Load Previous Results:** Allows users to retrieve previously saved test cases.
- **CSV Export:** Exports test cases into CSV format.
- **Validation:** Validates the generated JSON response and test case structure.
- **Local AI Processing:** Uses Ollama to run the language model locally.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Streamlit | User interface |
| Ollama | Local LLM execution |
| Qwen 2.5 (1.5B) | AI language model |
| LangChain | LLM integration |
| SQLite | Database and history storage |
| Pandas | CSV data handling |

## System Architecture

1. User enters a software requirement.
2. Streamlit sends the requirement to the AI agent.
3. The agent uses Ollama and the local language model to analyze the requirement.
4. The model generates structured JSON containing test cases.
5. The validation module checks and normalizes the response.
6. Generated test cases are displayed on the dashboard.
7. Users can edit, delete, save, reload, and export test cases.

## Project Structure

```text
ai-test-case-generator-agent/
│
├── app.py
├── agent.py
├── prompts.py
├── test_case_generator.py
├── database.py
├── export_utils.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── screenshots/
│   ├── dashboard.png
│   ├── requirement-prompt.png
│   └── generated-test-cases.png
│
├── tests/
│   ├── __init__.py
│   └── test_core.py
│
└── data/
```

## Installation and Setup

### Prerequisites

- Python 3.11
- Git
- Ollama

### Step 1: Clone the Repository

```bash
git clone https://github.com/YOUR-USERNAME/ai-test-case-generator-agent.git
```

### Step 2: Navigate to the Project Folder

```bash
cd ai-test-case-generator-agent
```

### Step 3: Create a Virtual Environment

```bash
python -m venv .venv
```

### Step 4: Activate the Virtual Environment

For Windows PowerShell:

```powershell
.venv\Scripts\activate
```

### Step 5: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 6: Install and Start Ollama

Download Ollama from:

https://ollama.com/download

Pull the required model:

```bash
ollama pull qwen2.5:1.5b
```

Make sure the Ollama service is running.

### Step 7: Run the Application

```bash
streamlit run app.py
```

The application will open in your browser, usually at:

```text
http://localhost:8501
```

## Screenshots

### 1. Application Dashboard

![TestPilot AI Dashboard](screenshots/dashboard.png)

### 2. Software Requirement Input

![Software Requirement](screenshots/requirement-prompt.png)

### 3. Generated Test Cases

![Generated Test Cases](screenshots/generated-test-cases.png)

## Testing

Run the automated unit tests using:

```bash
python -m unittest discover -s tests -v
```

The tests cover:

- Test case response validation.
- Invalid JSON handling.
- Priority validation.
- Test case ID validation.
- Empty test case handling.
- CSV export.
- Database save and retrieval.
- Database deletion.

## Expected Output

The application generates structured test cases containing:

- Test Case ID
- Test Case Title
- Category
- Preconditions
- Test Steps
- Test Data
- Expected Result
- Priority

Users can review and manage the generated test cases through the Streamlit dashboard.

## Future Enhancements

- Support for additional local and cloud-based LLMs.
- Export test cases to Excel and PDF.
- Integration with test management tools.
- Advanced requirement coverage analysis.
- Automated test script generation.

## Limitations

- Generated test cases depend on the quality and clarity of the input requirements.
- AI-generated results should be reviewed by a human before use.
- The current application generates test cases but does not execute them against a real application.
- Ollama and the selected local model must be installed to generate test cases.

## Author

Developed as an AI Engineering Internship Project.

**Project Name:** TestPilot AI – AI Test Case Generator Agent

**Domain:** Artificial Intelligence / Software Testing

**License:** For educational and internship purposes.
