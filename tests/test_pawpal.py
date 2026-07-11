from pawpal_system import Pet, Task


def test_add_task_adds_it_to_pet():
    pet = Pet(name="Mochi", species="dog")
    task = Task(description="Morning walk", category="walk", time=30, priority="high")

    pet.add_task(task)

    assert task in pet.get_tasks()


def test_mark_complete_sets_completion_status_true():
    task = Task(description="Feeding", category="feeding", time=10, priority="high")

    task.mark_complete()

    assert task.completion_status is True
