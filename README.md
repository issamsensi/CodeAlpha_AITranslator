# CodeAlpha AI Internship - Task 1: Language Translation Tool

This repository is my submission for the CodeAlpha Artificial Intelligence Internship.

## About This Project

This is a Flask-based web app that translates text between multiple languages.

It supports two translation modes:
- Standard translation using MyMemory API
- AI translation using Groq (with source language detection)

## Completed Internship Task

- Task 1: Language Translation Tool

## Key Features

- Simple and clean translation UI
- Source and target language selection
- Optional automatic source language detection
- Dedicated AI translation page powered by Groq
- Shared language list loaded from JSON
- Copy, clear, and swap text actions

## Project Captures

### Main Translator

![Main Translator](static/images/translate.png)

### AI Translator

![AI Translator](static/images/groq_translate.png)

## Project Structure

```text
app.py
.env.exemple
requirements.txt
static/
   css/
      style.css
      style-ai.css
   data/
      languages.json
   images/
      translate.png
      groq_translate.png
   js/
      script.js
      translate-ai.js
templates/
   index.html
   translate-ai.html
```

## Run Locally

1. Create and activate a virtual environment.

```bash
python -m venv .venv
source .venv/bin/activate
```

2. Install dependencies.

```bash
pip install -r requirements.txt
```

3. Create your environment file from the example.

```bash
cp .env.exemple .env
```

4. Add your Groq API key in `.env`.

```env
GROQ_API_KEY="your_real_groq_api_key"
```

5. Load environment variables.

```bash
source .env
```

6. Start the app.

```bash
python app.py
```

7. Open your browser.

```text
http://127.0.0.1:5000
```

## API Endpoints

- `GET /api/languages` - Get available languages
- `POST /translate` - Standard translation
- `POST /translate-groq` - AI translation

## Environment Variables

- `GROQ_API_KEY` (required for AI translation and source language detection)

## CodeAlpha AI Internship Context

CodeAlpha provides practical internship experience in AI through real project tasks, mentorship, and industry-oriented workflows.

## Author

[ISSAM SENSI](https://issamsensi.com)
