import os
import textwrap
import streamlit as st

from pawpal_system import Owner, Pet, Task, Scheduler
from ai_agent import check_medical_guardrail, parse_task_with_llm


# =========================================================
# PAGE CONFIG
# =========================================================

st.set_page_config(
    page_title="PawPal+",
    page_icon="🐾",
    layout="centered",
)


# =========================================================
# CUSTOM STYLING
# =========================================================

st.markdown(
    """
    <style>

    .main {
        padding-top: 2rem;
    }

    .pawpal-header {
        text-align: center;
        padding: 1.5rem 0 1rem 0;
    }

    .pawpal-title {
        font-size: 3rem;
        font-weight: 800;
        margin-bottom: 0.3rem;
    }

    .pawpal-subtitle {
        color: #6b7280;
        font-size: 1.05rem;
        margin-bottom: 1.5rem;
    }

    .feature-card {
        padding: 1rem 1.2rem;
        border: 1px solid #e5e7eb;
        border-radius: 12px;
        margin-bottom: 1rem;
        background-color: #ffffff;
    }

    .ai-box {
        padding: 1rem 1.2rem;
        border-radius: 12px;
        background-color: #f5f3ff;
        border: 1px solid #ddd6fe;
        margin-bottom: 1rem;
    }

    .guardrail-box {
        padding: 0.8rem 1rem;
        border-radius: 10px;
        background-color: #fff7ed;
        border: 1px solid #fed7aa;
        margin-bottom: 1rem;
        font-size: 0.92rem;
    }

    .schedule-card {
        padding: 0.8rem 1rem;
        border-left: 4px solid #7c3aed;
        background-color: #fafafa;
        border-radius: 8px;
        margin-bottom: 0.7rem;
    }

    </style>
    """,
    unsafe_allow_html=True,
)


# =========================================================
# HEADER
# =========================================================

st.markdown(
    textwrap.dedent(
        """
        <div class="pawpal-header">
            <div class="pawpal-title">🐾 PawPal+</div>
            <div class="pawpal-subtitle">
                Smart pet care scheduling with AI-assisted task parsing,
                validation, and safety guardrails.
            </div>
        </div>
        """
    ),
    unsafe_allow_html=True,
)


# =========================================================
# OWNER SESSION
# =========================================================

if "owner" not in st.session_state:
    st.session_state.owner = Owner(name="My User")

owner = st.session_state.owner


# =========================================================
# APP OVERVIEW
# =========================================================

with st.expander(
    "ℹ️ How PawPal+ works",
    expanded=False,
):
    st.write(
        """
        PawPal+ helps pet owners organize daily care tasks.

        You can:

        - Add pet profiles
        - Create care tasks manually
        - Describe tasks in natural language
        - Use AI to convert requests into structured tasks
        - Detect potentially urgent medical language
        - Generate a sorted daily care schedule
        """
    )


# =========================================================
# 1. PET MANAGEMENT
# =========================================================

st.divider()

st.header("1. Your Pets")

st.caption(
    f"Currently managing {len(owner.pets)} pet profile(s)."
)

col_name, col_species = st.columns(2)

with col_name:
    pet_name = st.text_input(
        "Pet name",
        placeholder="e.g. Max",
    )

with col_species:
    species = st.selectbox(
        "Species",
        [
            "Dog",
            "Cat",
            "Other",
        ],
    )


if st.button(
    "➕ Add Pet",
    use_container_width=True,
):

    clean_pet_name = pet_name.strip()

    if clean_pet_name:

        existing_pet = next(
            (
                p
                for p in owner.pets
                if p.name.lower()
                == clean_pet_name.lower()
            ),
            None,
        )

        if existing_pet:

            st.warning(
                f"{clean_pet_name} already exists."
            )

        else:

            new_pet = Pet(
                name=clean_pet_name,
                species=species,
            )

            owner.add_pet(new_pet)

            st.success(
                f"🐾 {clean_pet_name} added successfully!"
            )

    else:

        st.error(
            "Please enter a pet name."
        )


if owner.pets:

    st.subheader("Pet Profiles")

    for pet in owner.pets:

        st.markdown(
            textwrap.dedent(
                f"""
                <div class="feature-card">
                    <strong>🐾 {pet.name}</strong><br>
                    <span>
                        Species: {pet.species}
                        &nbsp; • &nbsp;
                        Tasks: {len(pet.tasks)}
                    </span>
                </div>
                """
            ),
            unsafe_allow_html=True,
        )


# =========================================================
# 2. CARE TASKS
# =========================================================

st.divider()

st.header("2. Add a Care Task")


if not owner.pets:

    st.info(
        "👆 Add a pet profile before creating tasks."
    )

else:

    pet_names = [
        pet.name
        for pet in owner.pets
    ]

    selected_pet_name = st.selectbox(
        "Assign task to",
        pet_names,
    )


    col_title, col_time = st.columns(2)

    with col_title:

        task_title = st.text_input(
            "Task title",
            value="Morning walk",
        )

    with col_time:

        start_time = st.time_input(
            "Start time"
        )


    col_duration, col_priority, col_frequency = (
        st.columns(3)
    )

    with col_duration:

        duration = st.number_input(
            "Duration (minutes)",
            min_value=1,
            max_value=240,
            value=20,
        )

    with col_priority:

        priority_text = st.selectbox(
            "Priority",
            [
                "High",
                "Medium",
                "Low",
            ],
        )

    with col_frequency:

        frequency_text = st.selectbox(
            "Frequency",
            [
                "Once",
                "Daily",
                "Weekly",
            ],
        )


    priority_map = {
        "High": 1,
        "Medium": 2,
        "Low": 3,
    }


    if st.button(
        "Add Manual Task",
        use_container_width=True,
    ):

        clean_title = task_title.strip()

        if not clean_title:

            st.error(
                "Please enter a task title."
            )

        else:

            selected_pet = next(
                pet
                for pet in owner.pets
                if pet.name
                == selected_pet_name
            )

            new_task = Task(
                name=clean_title,
                duration_minutes=int(
                    duration
                ),
                priority=priority_map[
                    priority_text
                ],
                start_time=start_time.strftime(
                    "%H:%M"
                ),
                frequency=frequency_text,
            )

            selected_pet.add_task(
                new_task
            )

            st.success(
                f"✅ Task added to "
                f"{selected_pet.name}'s schedule."
            )


    # =====================================================
    # AI SCHEDULING
    # =====================================================

    st.subheader(
        "✨ Smart AI Scheduling"
    )

    st.info(
        """
        Describe a pet care task naturally and PawPal+ will convert it
        into a structured schedule.

        **Example:** Walk Max every day at 4 PM for 30 minutes
        """
)

    st.warning(
        """
        ⚠️ **Safety Guardrail**

        PawPal+ checks for potentially urgent medical language before
        sending a scheduling request to the AI model.
        """
    )


    nl_input = st.text_input(
        "Describe your pet care task",
        placeholder=(
            "Walk Max every day at 4 PM "
            "for 30 minutes"
        ),
        key="nl_task_input",
    )


    if st.button(
        "✨ Schedule with AI",
        use_container_width=True,
    ):

        if not nl_input.strip():

            st.error(
                "Please describe a task first."
            )

        elif not os.environ.get(
            "GOOGLE_API_KEY"
        ):

            st.error(
                "AI scheduling requires "
                "GOOGLE_API_KEY. "
                "Set the environment variable "
                "and reload PawPal+."
            )

        else:

            guardrail = (
                check_medical_guardrail(
                    nl_input
                )
            )

            if guardrail[
                "is_emergency"
            ]:

                st.error(
                    guardrail["message"]
                )

            else:

                try:

                    with st.spinner(
                        "Understanding your task..."
                    ):

                        parsed_task = (
                            parse_task_with_llm(
                                nl_input
                            )
                        )

                except Exception as exc:

                    st.error(
                        f"Could not schedule "
                        f"the task: {exc}"
                    )

                else:

                    parsed_pet_name = (
                        parsed_task.get(
                            "pet_name"
                        )
                    )

                    parsed_title = (
                        parsed_task.get(
                            "task_title"
                        )
                    )

                    parsed_time = (
                        parsed_task.get(
                            "start_time"
                        )
                    )

                    parsed_duration = int(
                        parsed_task.get(
                            "duration_minutes",
                            0,
                        )
                    )

                    parsed_priority = int(
                        parsed_task.get(
                            "priority",
                            3,
                        )
                    )

                    parsed_frequency = (
                        parsed_task.get(
                            "frequency",
                            "Once",
                        )
                    )


                    target_pet = next(
                        (
                            pet
                            for pet in owner.pets
                            if pet.name.lower()
                            == parsed_pet_name.lower()
                        ),
                        None,
                    )


                    if target_pet is None:

                        target_pet = Pet(
                            name=parsed_pet_name,
                            species="Unknown",
                        )

                        owner.add_pet(
                            target_pet
                        )

                        st.info(
                            "Created a new pet "
                            f"profile for "
                            f"'{parsed_pet_name}'."
                        )


                    smart_task = Task(
                        name=parsed_title,
                        duration_minutes=(
                            parsed_duration
                        ),
                        priority=(
                            parsed_priority
                        ),
                        start_time=(
                            parsed_time
                        ),
                        frequency=(
                            parsed_frequency
                        ),
                    )


                    target_pet.add_task(
                        smart_task
                    )


                    st.success(
                        "✅ AI task scheduled successfully!"
                    )


                    col_a, col_b = st.columns(2)

                    with col_a:

                        st.metric(
                            "Pet",
                            parsed_pet_name,
                        )

                        st.metric(
                            "Task",
                            parsed_title,
                        )

                    with col_b:

                        st.metric(
                            "Time",
                            parsed_time,
                        )

                        st.metric(
                            "Frequency",
                            parsed_frequency,
                        )


# =========================================================
# 3. SMART SCHEDULE
# =========================================================

st.divider()

st.header(
    "3. Smart Schedule"
)

st.write(
    "Generate a daily plan from all "
    "care tasks currently assigned "
    "to your pets."
)


if st.button(
    "📅 Generate Schedule",
    use_container_width=True,
):

    all_tasks = owner.get_all_tasks()


    if not all_tasks:

        st.warning(
            "Add at least one task "
            "before generating a schedule."
        )

    else:

        brain = Scheduler(
            owner=owner
        )


        conflicts = brain.detect_conflicts()


        if conflicts:

            st.warning(
                "⚠️ Schedule conflicts detected"
            )

            for conflict in conflicts:

                st.write(
                    f"- {conflict}"
                )


        sorted_tasks = brain.sort_by_time()


        st.success(
            "✅ Daily schedule generated"
        )


        for index, item in enumerate(
            sorted_tasks,
            start=1,
        ):

            task = item["task"]

            st.markdown(
                textwrap.dedent(
                    f"""
                    <div class="schedule-card">
                        <strong>
                            {index}. {task.start_time} — {task.name}
                        </strong>
                        <br>
                        🐾 {item["pet_name"]}
                        &nbsp; • &nbsp;
                        ⏱️ {task.duration_minutes} min
                        &nbsp; • &nbsp;
                        🔁 {task.frequency}
                    </div>
                    """
                ),
                unsafe_allow_html=True,
            )


# =========================================================
# FOOTER
# =========================================================

st.divider()

st.caption(
    "🐾 PawPal+ • AI-assisted pet care scheduling "
    "with structured validation and safety guardrails"
)