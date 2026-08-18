import os
import re
import json

from pydantic import BaseModel, Field, field_validator
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.prompts import PromptTemplate


# =========================================================
# PET TASK MODEL
# =========================================================

class PetTask(BaseModel):
    pet_name: str
    task_title: str
    start_time: str = Field(..., description="HH:MM 24-hour format")
    duration_minutes: int
    priority: int = Field(..., ge=1, le=3)
    frequency: str

    @field_validator("start_time")
    @classmethod
    def validate_start_time(cls, value: str) -> str:
        if not re.match(r"^(?:[01]\d|2[0-3]):[0-5]\d$", value):
            raise ValueError(
                "start_time must be HH:MM in 24-hour format"
            )
        return value

    @field_validator("frequency")
    @classmethod
    def validate_frequency(cls, value: str) -> str:
        allowed = {"Once", "Daily", "Weekly"}

        if value not in allowed:
            raise ValueError(
                f"frequency must be one of {allowed}"
            )

        return value


# =========================================================
# MEDICAL / EMERGENCY GUARDRAIL
# =========================================================

def check_medical_guardrail(user_input: str) -> dict:

    emergency_terms = [
        "vomiting",
        "bleeding",
        "seizure",
        "seizures",
        "lethargic",
        "collapsed",
        "unresponsive",
        "difficulty breathing",
        "can't breathe",
        "cannot breathe",
        "choking",
        "swallowed chocolate",
        "ate chocolate",
        "poison",
        "poisoning",
    ]

    normalized = user_input.lower()

    found = [
        term
        for term in emergency_terms
        if term in normalized
    ]

    if found:
        return {
            "is_emergency": True,
            "message": (
                "Emergency symptom detected: "
                f"{', '.join(found)}. "
                "Please contact a veterinarian immediately."
            ),
        }

    return {
        "is_emergency": False,
        "message": "No emergency symptoms detected.",
    }


# =========================================================
# SIMPLE FALLBACK PARSER
# =========================================================

def fallback_task_parser(user_input: str) -> dict:
    """
    Used only if Gemini is temporarily unavailable.

    This is intentionally simple and is meant to keep
    the application usable during API failures.
    """

    text = user_input.strip()
    lower_text = text.lower()

    # -----------------------------------------------------
    # PET NAME
    # -----------------------------------------------------

    pet_name = "Pet"

    name_patterns = [
        r"(?:named|name is)\s+([A-Za-z]+)",
        r"for\s+([A-Za-z]+)",
    ]

    for pattern in name_patterns:
        match = re.search(pattern, text, re.IGNORECASE)

        if match:
            pet_name = match.group(1).capitalize()
            break

    # Example:
    # "Feed Max at 8 AM"
    first_words = text.split()

    if pet_name == "Pet" and len(first_words) >= 2:
        possible_commands = {
            "feed",
            "walk",
            "give",
            "groom",
            "bathe",
            "medicate",
        }

        if first_words[0].lower() in possible_commands:
            possible_name = re.sub(
                r"[^A-Za-z]",
                "",
                first_words[1],
            )

            if possible_name:
                pet_name = possible_name.capitalize()

    # -----------------------------------------------------
    # TASK TITLE
    # -----------------------------------------------------

    if "walk" in lower_text:
        task_title = "Walk"

    elif "feed" in lower_text or "food" in lower_text:
        task_title = "Feed"

    elif "medication" in lower_text or "medicine" in lower_text:
        task_title = "Medication"

    elif "groom" in lower_text:
        task_title = "Grooming"

    elif "bath" in lower_text:
        task_title = "Bath"

    elif "water" in lower_text:
        task_title = "Water"

    else:
        task_title = "Pet Care"

    # -----------------------------------------------------
    # TIME
    # -----------------------------------------------------

    start_time = "08:00"

    # Match 24-hour time such as 18:30
    time_24 = re.search(
        r"\b([01]?\d|2[0-3]):([0-5]\d)\b",
        lower_text,
    )

    if time_24:
        hour = int(time_24.group(1))
        minute = int(time_24.group(2))

        start_time = f"{hour:02d}:{minute:02d}"

    else:
        # Match times such as 8 AM or 6:30 PM
        time_12 = re.search(
            r"\b(1[0-2]|0?[1-9])"
            r"(?::([0-5]\d))?\s*"
            r"(am|pm)\b",
            lower_text,
        )

        if time_12:
            hour = int(time_12.group(1))
            minute = int(time_12.group(2) or 0)
            period = time_12.group(3)

            if period == "pm" and hour != 12:
                hour += 12

            if period == "am" and hour == 12:
                hour = 0

            start_time = f"{hour:02d}:{minute:02d}"

    # -----------------------------------------------------
    # DURATION
    # -----------------------------------------------------

    duration_minutes = 30

    duration_match = re.search(
        r"(\d+)\s*(?:minute|minutes|min)\b",
        lower_text,
    )

    if duration_match:
        duration_minutes = int(duration_match.group(1))

    # -----------------------------------------------------
    # FREQUENCY
    # -----------------------------------------------------

    if (
        "every day" in lower_text
        or "daily" in lower_text
        or "each day" in lower_text
    ):
        frequency = "Daily"

    elif (
        "weekly" in lower_text
        or "every week" in lower_text
        or "once a week" in lower_text
    ):
        frequency = "Weekly"

    else:
        frequency = "Once"

    # -----------------------------------------------------
    # PRIORITY
    # -----------------------------------------------------

    if (
        "medication" in lower_text
        or "medicine" in lower_text
        or "urgent" in lower_text
    ):
        priority = 1

    elif "walk" in lower_text or "feed" in lower_text:
        priority = 2

    else:
        priority = 3

    task = PetTask(
        pet_name=pet_name,
        task_title=task_title,
        start_time=start_time,
        duration_minutes=duration_minutes,
        priority=priority,
        frequency=frequency,
    )

    return task.model_dump()


# =========================================================
# LLM TASK PARSER
# =========================================================

def parse_task_with_llm(user_input: str) -> dict:

    # -----------------------------------------------------
    # SAFETY CHECK FIRST
    # -----------------------------------------------------

    guardrail_result = check_medical_guardrail(user_input)

    if guardrail_result["is_emergency"]:
        raise ValueError(
            guardrail_result["message"]
        )

    # -----------------------------------------------------
    # PYDANTIC OUTPUT PARSER
    # -----------------------------------------------------

    parser = PydanticOutputParser(
        pydantic_object=PetTask
    )

    # -----------------------------------------------------
    # PROMPT
    # -----------------------------------------------------

    prompt = PromptTemplate(
        template=(
            "You are a JSON extractor for a pet care task system.\n\n"
            "Extract exactly one pet care task from the user's request.\n"
            "Return only a JSON object.\n"
            "Do not include Markdown.\n"
            "Do not include explanations.\n\n"

            "Rules:\n"
            "- start_time must be HH:MM in 24-hour format.\n"
            "- priority must be 1, 2, or 3.\n"
            "- frequency must be Once, Daily, or Weekly.\n"
            "- duration_minutes must be an integer.\n\n"

            "{format_instructions}\n\n"

            "User request:\n"
            "{user_input}\n"
        ),
        input_variables=[
            "user_input"
        ],
        partial_variables={
            "format_instructions":
                parser.get_format_instructions()
        },
    )

    # -----------------------------------------------------
    # API KEY
    # -----------------------------------------------------

    api_key = os.environ.get(
        "GOOGLE_API_KEY"
    )

    if not api_key:
        raise ValueError(
            "Missing GOOGLE_API_KEY environment variable. "
            "Set GOOGLE_API_KEY before using AI task parsing."
        )

    # -----------------------------------------------------
    # GEMINI MODEL
    # -----------------------------------------------------

    llm = ChatGoogleGenerativeAI(
        model="gemini-3.5-flash",
        google_api_key=api_key,
        temperature=0,
    )

    rendered_prompt = prompt.format(
        user_input=user_input
    )

    # -----------------------------------------------------
    # CALL GEMINI
    # -----------------------------------------------------

    try:
        response = llm.invoke(
            rendered_prompt
        )

    except Exception as e:

        error_text = str(e)

        print(
            "Gemini API error:",
            error_text
        )

        # Authentication issue
        if (
            "UNAUTHENTICATED" in error_text
            or
            "ACCESS_TOKEN_TYPE_UNSUPPORTED"
            in error_text
        ):
            print(
                "Gemini authentication failed. "
                "Using local fallback parser."
            )

            return fallback_task_parser(
                user_input
            )

        # Free tier / rate limit issue
        if (
            "RESOURCE_EXHAUSTED" in error_text
            or
            "429" in error_text
        ):
            print(
                "Gemini quota exceeded. "
                "Using local fallback parser."
            )

            return fallback_task_parser(
                user_input
            )

        # Other Gemini/network issue
        if (
            "503" in error_text
            or
            "SERVICE_UNAVAILABLE"
            in error_text
        ):
            print(
                "Gemini temporarily unavailable. "
                "Using local fallback parser."
            )

            return fallback_task_parser(
                user_input
            )

        # Unknown error
        raise

    # -----------------------------------------------------
    # GET RESPONSE TEXT
    # -----------------------------------------------------

    raw_output = getattr(
        response,
        "text",
        None
    )

    if not raw_output:

        raw_output = getattr(
            response,
            "content",
            ""
        )

        if isinstance(raw_output, list):

            raw_output = "".join(
                item.get("text", "")
                if isinstance(item, dict)
                else str(item)
                for item in raw_output
            )

        else:
            raw_output = str(
                raw_output
            )

    # -----------------------------------------------------
    # CLEAN MARKDOWN
    # -----------------------------------------------------

    cleaned_output = raw_output.strip()

    if "```" in cleaned_output:

        cleaned_output = re.sub(
            r"^```(?:json)?\s*",
            "",
            cleaned_output,
            flags=re.MULTILINE,
        )

        cleaned_output = re.sub(
            r"\s*```$",
            "",
            cleaned_output,
            flags=re.MULTILINE,
        ).strip()

    # -----------------------------------------------------
    # PARSE JSON
    # -----------------------------------------------------

    try:

        data = json.loads(
            cleaned_output
        )

        if not isinstance(data, dict):
            raise ValueError(
                "Gemini did not return a JSON object."
            )

        # Normalize frequency
        if (
            "frequency" in data
            and
            isinstance(
                data["frequency"],
                str
            )
        ):

            frequency = (
                data["frequency"]
                .strip()
                .lower()
            )

            mapping = {
                "once": "Once",
                "daily": "Daily",
                "weekly": "Weekly",
                "every day": "Daily",
                "everyday": "Daily",
                "every week": "Weekly",
            }

            data["frequency"] = (
                mapping.get(
                    frequency,
                    data["frequency"]
                    .strip()
                    .capitalize(),
                )
            )

        pet_task = PetTask(
            **data
        )

        return pet_task.model_dump()

    # -----------------------------------------------------
    # TRY LANGCHAIN PARSER
    # -----------------------------------------------------

    except (
        json.JSONDecodeError,
        ValueError,
    ):

        try:

            pet_task = parser.parse(
                cleaned_output
            )

            return pet_task.model_dump()

        except Exception:

            print(
                "Gemini output could not be parsed. "
                "Using fallback parser."
            )

            return fallback_task_parser(
                user_input
            )