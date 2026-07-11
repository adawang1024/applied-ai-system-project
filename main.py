from pawpal_system import Owner, Pet, Task, Scheduler

owner = Owner(name="Ada")

mochi = Pet(name="Mochi", species="dog")
whiskers = Pet(name="Whiskers", species="cat")

owner.add_pet(mochi)
owner.add_pet(whiskers)

mochi.add_task(
    Task(description="Morning walk", category="walk", time=30, priority="high")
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
whiskers.add_task(
    Task(description="Litter box cleaning", category="grooming", time=15, priority="medium")
)
whiskers.add_task(
    Task(description="Playtime", category="enrichment", time=20, priority="low")
)

tasks = owner.get_all_tasks()

scheduler = Scheduler(available_minutes=60, start_time="07:30")
plan = scheduler.generate_plan(tasks)

print("Today's Schedule")
print("=" * 40)
print(scheduler.explain_plan(plan))
