---
title: HSK Mandarin Speaking Partner
emoji: 🀄
colorFrom: indigo
colorTo: purple
sdk: gradio
sdk_version: 6.17.3
app_file: app.py
pinned: false
---

# HSK Mandarin Speaking Partner

AI-powered Mandarin conversation practice for Indonesian learners. Users select HSK 1–6, answer contextual questions in Hanzi, receive concise grammar and vocabulary feedback, request hints, and obtain an end-of-session evaluation.

## Core features

- HSK 1–6 level selection
- Cumulative vocabulary loading from lower HSK levels
- Contextual multi-turn conversation with Gemini
- Concise grammar, vocabulary, naturalness, and score feedback
- Hint button with answer ideas
- End-session summary and recommended review words
- Gradio web interface

## Project architecture

```text
User → Gradio UI → Prompt Builder → HSK CSV Dataset → Gemini API → Tutor Feedback
```

## Dataset

The application uses six CSV files in `data/` with these fields:

- `hanzi`
- `pinyin`
- `meaning`

When a user selects HSK 4, the loader combines HSK 1, 2, 3, and 4. The prompt builder samples vocabulary from every active level so the model receives a balanced reference rather than only early alphabetic entries.

## Run locally

1. Install Python 3.10 or newer.
2. Create and activate a virtual environment.
3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Copy `.env.example` to `.env` and add your Gemini API key:

```env
GOOGLE_API_KEY=your_key_here
GEMINI_MODEL=gemini-3.1-flash-lite
```

5. Run the app:

```bash
python app.py
```

6. Open `http://127.0.0.1:7860`.

## Deploy to Hugging Face Spaces

1. Create a new **Gradio Space**.
2. Upload the files in this repository.
3. Open **Settings → Variables and secrets**.
4. Add a secret named `GOOGLE_API_KEY`.
5. Optionally add `GEMINI_MODEL` as a variable.
6. Restart the Space and verify the live demo.

Never commit `.env` or an API key to GitHub.

## Evaluation metrics

The project can be evaluated using:

- **Task completion rate:** percentage of sessions that start, accept responses, provide hints, and end successfully.
- **Format adherence:** percentage of normal replies containing Mandarin response, concise feedback, score, and optional natural correction.
- **HSK appropriateness:** human rating of whether generated questions match the selected HSK level.
- **Feedback usefulness:** learner rating on a 1–5 Likert scale.
- **Response latency:** average time from message submission to response display.

See `EVALUATION.md` for a practical test plan.

## Limitations

- LLM feedback may be inconsistent or incorrect.
- HSK control is prompt-guided rather than a strict tokenizer-level constraint.
- The current version focuses on text, not pronunciation or speech recognition.
- Scores are AI estimates, not standardized HSK assessment scores.

## Future improvements

- Voice input and pronunciation scoring
- User accounts and progress tracking
- Spaced-repetition vocabulary review
- Structured response schemas for more reliable scoring
- Automated HSK vocabulary validation
