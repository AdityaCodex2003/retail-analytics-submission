# Retail Analytics Submission Video Narration Script

## Slide 1: Intro

This submission converts retail store videos and layouts into validated JSONL events, analytics, tests, and a small API.

## Slide 2: Challenge fit

The solution focuses on event quality: detection-ready records, staff exclusion, re-entry, groups, hidden faces, and queue edge cases.

## Slide 3: Workflow

Store videos and layouts feed the event generator. The validator checks the mandatory JSONL file, then the API serves analytics.

## Slide 4: Store calibration

The layouts define revenue zones and camera roles for Store 1 and Store 2, including entry, zone, and billing areas.

## Slide 5: Outputs

The generated event log contains 56 valid events, 11 customer entries, 10 unique customers, and queue analytics.

## Slide 6: Production plan

For production, deterministic annotations can be replaced by person detection, tracking, re-identification, and camera health checks.

## Slide 7: Submission

Upload retail_analytics_submission.zip as source code and retail_analytics_pitch_deck.pptx as the presentation.