# AI Writing Tutor

This project is a full-stack application that provides AI-powered feedback on written essays. The system consists of a Python-based backend that handles the AI logic and a single-file HTML frontend that provides a clean user interface.

## Features
- Frontend: A user-friendly, single-file HTML, CSS, and JavaScript interface.

- Allows users to input essay text, select a grade level, and choose an essay type.

- Provides real-time word, character, and paragraph counts.

- Displays the annotated essay with feedback directly in the browser.

- Backend: A Python Flask API that processes essays.

- Uses a Retrieval-Augmented Generation (RAG) approach to ground the AI's feedback.

- Leverages a Large Language Model (LLM) to generate detailed, inline, HTML-formatted annotations.

## Prerequisites
Before running the application, make sure you have the following:

- Python 3.x

- An OpenAI API Key

- The required Python libraries (listed in a requirements.txt file).

- The dependent Python files (historical_examples_for_RAG.py and prompt_micro_examples_trimmed.py) in the same directory as your backend code.

## Setup
1. **Backend Setup**
- Install Python Dependencies:
Navigate to your backend directory and run the following command to install the required libraries:

```bash
pip install -r requirements.txt
```

- Configure Environment Variables:
Create a file named .env in the root of your backend folder and add your OpenAI API key to it:

```bash
OPENAI_API_KEY="your_api_key_here"
```

2. **Frontend Setup**
The frontend is a self-contained HTML file. You can run it locally by simply opening the index.html file in your web browser.

**Important: You must update the API_BASE_URL variable in the <script> section of your index.html file to point to the correct URL of your running backend. By default, it is set to http://localhost:8000.**

## Usage
- Start the Backend API:
First, start the Flask server from your terminal:

```bash
python backend.py
```

The server will be running at http://localhost:8000.

- Open the Frontend:
Open the index.html file in your web browser.

- Annotate an Essay:

Paste your essay text into the "Your Essay" box.

Select the grade level and essay type from the dropdowns.

Click the "Annotate Essay" button to get your feedback.

## API Endpoint Reference
The primary endpoint for this application is http://localhost:8000/annotate.

```bash
Method: POST

Headers: Content-Type: application/json

JSON Body:

{
  "essay": "The full text of the student's essay...",
  "grade": 10,
  "genre": "narrative"
}

Success Response (200 OK):
A JSON object containing the HTML-formatted, annotated essay.

{
  "annotated_essay": "<p>Annotated essay with HTML tags...</p>"
}

Error Response:
A JSON object with an error message.
```