# Model Card for PawPal+

## Limitations and Biases

- The AI component is limited to parsing scheduling prompts; it does not reason about pet health or medical treatment.
- The emergency guardrail uses a fixed keyword list, which may miss less common symptoms or false positives on ambiguous language.
- The system assumes the model returns accurate names, times, and durations, so it is vulnerable to prompt misunderstanding or format drift.

## Potential Misuse and Prevention

- Misuse: users could supply medical text expecting a diagnosis. Prevention: the system rejects emergency-sounding phrases and explicitly directs users to seek a veterinarian.
- Misuse: poor or missing API credentials could cause silent failure. Prevention: the app warns clearly when `ANTHROPIC_API_KEY` is absent.

## Reliability Surprises

- The emergency guardrail performed reliably on the predefined prompts, but AI parsing only works when the Anthropic API key is valid.
- I discovered that separating the AI parser from the scheduler made it much easier to handle failures without breaking the app.

## AI Collaboration Notes

- Helpful suggestion: The AI correctly recommended using a Pydantic schema for structured task parsing, which improved validation and reduced malformed outputs.
- Flawed suggestion: I was initially given an import pattern for `langchain` that did not match the installed `langchain_core`/`langchain_anthropic` environment.

## Evaluation Summary

- Automated reliability evaluation is implemented via `test_harness.py`.
- The harness tests emergency detection and structured parsing for 10 prompts.
- Results are saved to `test_harness_results.md` in Markdown format.
