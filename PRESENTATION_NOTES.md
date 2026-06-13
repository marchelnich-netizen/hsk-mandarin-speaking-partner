# Presentation Structure

## Slide 1 — Problem

Mandarin learners often lack a practice partner who is always available, provides immediate corrections, and adapts conversation difficulty to their HSK level.

## Slide 2 — Objective

Build a web-based AI tutor that conducts level-appropriate Mandarin conversations, gives concise Indonesian feedback, offers contextual hints, and summarizes performance at the end of a session.

## Slide 3 — User flow

1. Select HSK level
2. Start session
3. Answer in Hanzi
4. Receive reply and feedback
5. Request a hint when needed
6. End session and receive evaluation

## Slide 4 — Architecture

```text
Gradio UI
   ↓
Session memory
   ↓
Prompt builder + HSK vocabulary sample
   ↓
Gemini API
   ↓
Formatted tutor response
```

## Slide 5 — Dataset

- Source file converted from JSON to six HSK CSV files
- Fields: Hanzi, pinyin, meaning
- Cumulative loading: selecting HSK 4 loads HSK 1–4
- Balanced sampling prevents the prompt from containing only alphabetically early words

## Slide 6 — Methodology

- Data extraction and cleaning
- Cumulative vocabulary loader
- Level-aware prompt engineering
- Multi-turn memory
- Gradio interface
- Manual functional and quality evaluation

## Slide 7 — Metrics

Present only measured results:

- functional pass rate
- response-format adherence
- HSK appropriateness rating
- learner feedback usefulness
- average response latency

## Slide 8 — Challenges and learning

- Python environment and dependency management
- Secure API-key handling
- Gemini quota and temporary server errors
- Gradio message-format compatibility
- Controlling response length and level appropriateness

## Slide 9 — Demo

Demonstrate:

- HSK level selection
- one normal answer
- Hint
- End Session

## Slide 10 — Limitations and future work

- Scores are model estimates, not standardized test results
- Voice and pronunciation are not yet supported
- Future: speech recognition, pronunciation scoring, progress tracking, strict vocabulary validation
