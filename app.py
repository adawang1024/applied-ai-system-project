import streamlit as st

from pawpal_system import Owner, Pet, Task, Scheduler

st.set_page_config(page_title="PawPal+", page_icon="🐾", layout="centered")

st.title("🐾 PawPal+")

st.markdown(
    """
Welcome to the PawPal+ starter app.

This file is intentionally thin. It gives you a working Streamlit app so you can start quickly,
but **it does not implement the project logic**. Your job is to design the system and build it.

Use this app as your interactive demo once your backend classes/functions exist.
"""
)

with st.expander("Scenario", expanded=True):
    st.markdown(
        """
**PawPal+** is a pet care planning assistant. It helps a pet owner plan care tasks
for their pet(s) based on constraints like time, priority, and preferences.

You will design and implement the scheduling logic and connect it to this Streamlit UI.
"""
    )

with st.expander("What you need to build", expanded=True):
    st.markdown(
        """
At minimum, your system should:
- Represent pet care tasks (what needs to happen, how long it takes, priority)
- Represent the pet and the owner (basic info and preferences)
- Build a plan/schedule for a day that chooses and orders tasks based on constraints
- Explain the plan (why each task was chosen and when it happens)
"""
    )

st.divider()

st.subheader("Owner & Pets")

if "owner" not in st.session_state:
    st.session_state.owner = Owner(name="Jordan")

st.session_state.owner.name = st.text_input("Owner name", value=st.session_state.owner.name)

pet_name = st.text_input("Pet name", value="Mochi")
species = st.selectbox("Species", ["dog", "cat", "other"])

if st.button("Add pet"):
    st.session_state.owner.add_pet(Pet(name=pet_name, species=species))

pets = st.session_state.owner.get_pets()
if pets:
    st.write("Current pets:")
    st.table([{"name": p.name, "species": p.species} for p in pets])
else:
    st.info("No pets yet. Add one above.")

st.markdown("### Tasks")
st.caption("Add a few tasks for a pet.")

if pets:
    pet_names = [p.name for p in pets]
    selected_pet_name = st.selectbox("Pet", pet_names)
    selected_pet = next(p for p in pets if p.name == selected_pet_name)

    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        task_title = st.text_input("Task title", value="Morning walk")
    with col2:
        category = st.text_input("Category", value="care")
    with col3:
        duration = st.number_input("Duration (minutes)", min_value=1, max_value=240, value=20)
    with col4:
        priority = st.selectbox("Priority", ["low", "medium", "high"], index=2)
    with col5:
        frequency = st.selectbox("Frequency", ["one-time", "daily", "weekly"])

    has_fixed_time = st.checkbox("Fixed appointment time (e.g., vet visit)?")
    fixed_time = None
    if has_fixed_time:
        fixed_time = st.time_input("Time").strftime("%H:%M")

    if st.button("Add task"):
        selected_pet.add_task(
            Task(
                description=task_title,
                category=category,
                time=int(duration),
                priority=priority,
                frequency=frequency,
                fixed_time=fixed_time,
            )
        )

    all_tasks = st.session_state.owner.get_all_tasks()
    if all_tasks:
        st.write("Current tasks:")
        st.table(
            [
                {
                    "pet": t.pet_name,
                    "title": t.description,
                    "duration_minutes": t.time,
                    "priority": t.priority,
                    "frequency": t.frequency,
                    "fixed_time": t.fixed_time or "-",
                }
                for t in all_tasks
            ]
        )
    else:
        st.info("No tasks yet. Add one above.")
else:
    st.info("Add a pet first before adding tasks.")

st.divider()

st.subheader("Build Schedule")
st.caption("Sorts tasks by priority/duration and fits them into your available time.")

available_minutes = st.number_input("Available minutes today", min_value=0, max_value=1440, value=120)
start_time = st.text_input("Start time (HH:MM)", value="08:00")

if st.button("Generate schedule"):
    scheduler = Scheduler(available_minutes=int(available_minutes), start_time=start_time)
    all_tasks = st.session_state.owner.get_all_tasks()

    conflict_warnings = scheduler.check_conflicts(all_tasks)
    if conflict_warnings:
        st.warning(conflict_warnings)

    plan = scheduler.generate_plan(all_tasks)
    st.markdown("#### Plan")
    st.text(scheduler.explain_plan(plan) or "No tasks scheduled.")
