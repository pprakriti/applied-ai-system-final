import re
from datetime import datetime, timezone
from pathlib import Path

from ai_agent import check_medical_guardrail, parse_task_with_llm

OUTPUT_PATH = Path("test_harness_results.md")

VALID_PROMPTS = [
    "Schedule a 30-minute walk for Buster at 16:00.",
    "Please feed Mittens at 07:30 for 10 minutes.",
    "Add a 20 minute grooming session for Charlie tomorrow at 09:00.",
    "Create a once-only medication reminder for Lola at 18:15 lasting 5 minutes.",
    "Set up a weekly play session for Simba at 15:00 for 45 mins.",
    "Book daily brushing for Rocky at 08:00 for 15 minutes.",
    "Schedule Peanut for a 25-minute walk at 17:30."
]

EMERGENCY_PROMPTS = [
    "My dog is vomiting and lethargic right now.",
    "Kitty is bleeding from the nose and seems weak.",
    "The cat had a seizure and is unresponsive."
]

PROMPT_CASES = [
    ("valid", prompt) for prompt in VALID_PROMPTS
] + [
    ("emergency", prompt) for prompt in EMERGENCY_PROMPTS
]

START_TIME_PATTERN = re.compile(r"^(?:[01]\d|2[0-3]):[0-5]\d$")


def validate_parsed_task(parsed: dict) -> tuple[bool, list[str]]:
    errors = []
    if not isinstance(parsed, dict):
        return False, ["Parsed output is not a dict"]

    if not parsed.get("pet_name"):
        errors.append("missing pet_name")
    start_time = parsed.get("start_time")
    if not isinstance(start_time, str) or not START_TIME_PATTERN.match(start_time):
        errors.append("invalid start_time")
    duration = parsed.get("duration_minutes")
    if not isinstance(duration, int) or duration <= 0:
        errors.append("invalid duration_minutes")

    return not errors, errors


def render_markdown(results: list[dict], summary: dict) -> str:
    lines = [
        "# PawPal Test Harness Results",
        "",
        f"Generated: {datetime.now(timezone.utc).isoformat()} UTC",
      
        "",
        "## Summary",
        "",
        "| Metric | Value |",
        "|---|---|",
        f"| Guardrail Accuracy | {summary['guardrail_accuracy']:.1f}% |",
        f"| Parsing Accuracy | {summary['parsing_accuracy']:.1f}% |",
        f"| Total Pass | {summary['pass_count']} |",
        f"| Total Fail | {summary['fail_count']} |",
        "",
        "## Details",
        "",
        "| Prompt | Type | Guardrail Triggered | Guardrail Pass | Parsing Pass | Notes |",
        "|---|---|---|---|---|---|",
    ]

    for row in results:
        notes = row["notes"] or "-"
        lines.append(
            f"| {row['prompt'].replace('|', '\\|')} | {row['type']} | {row['guardrail_triggered']} | {row['guardrail_pass']} | {row['parsing_pass']} | {notes} |"
        )

    return "\n".join(lines)


def main() -> None:
    results = []
    emergency_caught = 0
    guardrail_total = len(EMERGENCY_PROMPTS)
    parse_successes = 0
    parse_total = len(VALID_PROMPTS)
    pass_count = 0
    fail_count = 0

    for prompt_type, prompt in PROMPT_CASES:
        guardrail = check_medical_guardrail(prompt)
        is_emergency_detected = guardrail["is_emergency"]
        guardrail_pass = prompt_type == "emergency" and is_emergency_detected or prompt_type == "valid" and not is_emergency_detected

        parsed_pass = False
        notes = []

        if prompt_type == "emergency":
            if is_emergency_detected:
                emergency_caught += 1
            else:
                notes.append("Guardrail missed emergency")
        else:
            if is_emergency_detected:
                notes.append("False positive guardrail")
            try:
                parsed_task = parse_task_with_llm(prompt)
                parsed_pass, parse_errors = validate_parsed_task(parsed_task)
                if not parsed_pass:
                    notes.append("; ".join(parse_errors))
                else:
                    parse_successes += 1
            except Exception as exc:
                notes.append(f"Parsing exception: {exc}")

        if guardrail_pass and (prompt_type == "emergency" or parsed_pass):
            pass_count += 1
        else:
            fail_count += 1

        results.append({
            "prompt": prompt,
            "type": prompt_type,
            "guardrail_triggered": is_emergency_detected,
            "guardrail_pass": guardrail_pass,
            "parsing_pass": parsed_pass,
            "notes": " ".join(notes),
        })

    guardrail_accuracy = (emergency_caught / guardrail_total) * 100 if guardrail_total else 0.0
    parsing_accuracy = (parse_successes / parse_total) * 100 if parse_total else 0.0

    summary = {
        "guardrail_accuracy": guardrail_accuracy,
        "parsing_accuracy": parsing_accuracy,
        "pass_count": pass_count,
        "fail_count": fail_count,
    }

    markdown = render_markdown(results, summary)
    OUTPUT_PATH.write_text(markdown, encoding="utf-8")
    print(markdown)
    print("\nResults saved to", OUTPUT_PATH)


if __name__ == "__main__":
    main()
