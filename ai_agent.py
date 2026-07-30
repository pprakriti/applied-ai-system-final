import os
import re
from pydantic import BaseModel, Field, field_validator
from langchain_anthropic.chat_models import ChatAnthropic
from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.prompts import PromptTemplate


class PetTask(BaseModel):
    pet_name: str
    task_title: str
    start_time: str = Field(..., description="HH:MM 24-hour format")
    duration_minutes: int
    priority: int = Field(..., ge=1, le=3)
    frequency: str

    @field_validator("start_time")
    def validate_start_time(cls, value: str) -> str:
        if not re.match(r"^(?:[01]\d|2[0-3]):[0-5]\d$", value):
            raise ValueError("start_time must be HH:MM in 24-hour format")
        return value

    @field_validator("frequency")
    def validate_frequency(cls, value: str) -> str:
        allowed = {"Once", "Daily", "Weekly"}
        if value not in allowed:
            raise ValueError(f"frequency must be one of {allowed}")
        return value


def check_medical_guardrail(user_input: str) -> dict:
    emergency_terms = [
        "vomiting",
        "bleeding",
        "seizure",
        "lethargic",
        "collapsed",
        "unresponsive",
        "difficulty breathing",
    ]

    normalized = user_input.lower()
    found = [term for term in emergency_terms if term in normalized]

    if found:
        return {
            "is_emergency": True,
            "message": (
                "Emergency symptom detected: "
                f"{', '.join(found)}. Please consult a veterinarian immediately."
            ),
        }

    return {"is_emergency": False, "message": "No emergency symptoms detected."}


def parse_task_with_llm(user_input: str) -> dict:
    parser = PydanticOutputParser(pydantic_object=PetTask)

    prompt = PromptTemplate(
        template=(
            "You are a JSON extractor for a pet care task system.\n"
            "Extract a single task from the user request and return only a JSON object "
            "matching this schema:\n\n"
            "{format_instructions}\n\n"
            "User request:\n"
            "{user_input}\n"
        ),
        input_variables=["user_input"],
        partial_variables={"format_instructions": parser.get_format_instructions()},
    )

    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise ValueError(
            "Missing ANTHROPIC_API_KEY environment variable. "
            "Set it before using AI task parsing."
        )

    llm = ChatAnthropic(model_name="claude-3-5-sonnet-20241022", api_key=api_key)
    rendered_prompt = prompt.format(
        user_input=user_input,
        format_instructions=parser.get_format_instructions(),
    )
    response = llm.invoke(rendered_prompt)
    raw_output = getattr(response, "content", None)
    if raw_output is None:
        raw_output = str(response)
    pet_task = parser.parse(raw_output)

    return pet_task.dict()
