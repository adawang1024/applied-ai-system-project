from pawpal_system import Owner, Pet, Task, Scheduler

owner = Owner(name="Ada")

mochi = Pet(name="Mochi", species="dog")
whiskers = Pet(name="Whiskers", species="cat")

owner.add_pet(mochi)
owner.add_pet(whiskers)

mochi.add_task(
    Task(description="Morning walk", category="walk", time=30, priority="high")
)
# Fixed-time tasks below are added out of chronological order (14:00, then 08:00,
# then 18:30) to demonstrate Scheduler.sort_by_time().
mochi.add_task(
    Task(
        description="Vet appointment",
        category="health",
        time=45,
        priority="high",
        fixed_time="14:00",
    )
)
mochi.add_task(
    Task(
        description="Feeding",
        category="feeding",
        time=10,
        priority="high",
        fixed_time="08:00",
    )
)
mochi.add_task(
    Task(
        description="Evening walk",
        category="walk",
        time=20,
        priority="medium",
        fixed_time="18:30",
    )
)
whiskers.add_task(
    Task(description="Litter box cleaning", category="grooming", time=15, priority="medium")
)
whiskers.add_task(
    Task(
        description="Grooming appointment",
        category="grooming",
        time=30,
        priority="medium",
        fixed_time="10:00",
    )
)
whiskers.add_task(
    Task(description="Playtime", category="enrichment", time=20, priority="low")
)

# Mark a couple of tasks complete so filter_tasks() has something to distinguish.
mochi.get_tasks()[0].mark_complete()  # Morning walk
whiskers.get_tasks()[0].mark_complete()  # Litter box cleaning

tasks = owner.get_all_tasks()

scheduler = Scheduler(available_minutes=60, start_time="07:30")
plan = scheduler.generate_plan(tasks)

print("Today's Schedule")
print("=" * 40)
print(scheduler.explain_plan(plan))

print()
print("Fixed-Time Tasks, Sorted Chronologically")
print("=" * 40)
fixed_time_tasks = [t for t in tasks if t.fixed_time is not None]
for task in scheduler.sort_by_time(fixed_time_tasks):
    print(f"{task.fixed_time} - {task.description} ({task.pet_name})")

print()
print("Incomplete Tasks")
print("=" * 40)
for task in owner.filter_tasks(completion_status=False):
    print(f"- {task.description} ({task.pet_name})")

print()
print("Mochi's Tasks")
print("=" * 40)
for task in owner.filter_tasks(pet_name="Mochi"):
    status = "done" if task.completion_status else "pending"
    print(f"- {task.description} [{status}]")
