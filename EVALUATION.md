# Evaluation Plan

Use this document to collect evidence before the final presentation. Do not report results until the tests have actually been run.

## 1. Functional test

Test each HSK level from 1 through 6:

| Test | Expected result | Pass/Fail |
|---|---|---|
| Start session | Onboarding and one Mandarin question appear | |
| Submit valid answer | Mandarin continuation and concise feedback appear | |
| Submit empty answer | No API call or broken chat entry | |
| Click Hint | Three relevant ideas and one example appear | |
| End session | Final evaluation appears and status changes | |
| Missing API key | Clear configuration warning appears | |

## 2. Prompt-format adherence

Run at least 20 normal responses and record whether each contains:

- Mandarin reply
- one follow-up question
- concise grammar feedback
- vocabulary feedback
- overall score

Metric:

```text
Format adherence = correctly formatted replies / total replies × 100%
```

## 3. HSK appropriateness

Ask a Mandarin teacher or intermediate/advanced learner to rate 5 generated questions per HSK level:

- 1 = far too easy
- 2 = somewhat too easy
- 3 = appropriate
- 4 = somewhat too difficult
- 5 = far too difficult

Report the median and distribution per level.

## 4. Feedback usefulness

Let at least 5 learners complete a short session, then rate:

- clarity of feedback
- usefulness of corrections
- ease of use
- willingness to use again

Use a 1–5 Likert scale and report the mean for each item.

## 5. Response latency

Measure 20 API calls and record seconds from submission to displayed response. Report mean, median, and maximum latency.
