# PawPal+ Project Reflection

## 1. System Design

**Core user actions**

Based on the scenario in the README, PawPal+ needs to support three core actions for a busy pet owner:

1. **Add and manage pet care tasks** — the user can add a new task for their pet (e.g., a walk, feeding, medication, grooming, or enrichment activity) and specify details like duration and priority, and can edit or remove tasks later as their pet's routine changes.
2. **Set constraints and preferences** — the user can tell the app how much time they have available and any scheduling preferences, so the plan it generates reflects real-world limits rather than assuming unlimited time.
3. **Generate and view today's plan** — the user can ask PawPal+ to build a daily schedule from their task list and constraints, and see the resulting plan clearly laid out (with times and priorities) along with an explanation of why tasks were included, excluded, or ordered the way they were.

**a. Initial design**

My initial UML design settled on four classes, each with a single clear responsibility:

- **Owner** holds the pet owner's basic info (`name`, `preferences`) and the list of `Pet` objects they're responsible for. Its job is just to group pets under an owner and expose them via `add_pet()` / `get_pets()` — it doesn't know anything about tasks or scheduling.
- **Pet** holds the pet's identity (`name`, `species`, `age`, `notes`) and owns its own list of `Task` objects. It's responsible for managing that task list (`add_task()`, `edit_task()`, `remove_task()`, `get_tasks()`), but it doesn't decide *when* those tasks happen — that's not its job.
- **Task** represents a single unit of pet care (a walk, feeding, meds, grooming, enrichment). It holds the details needed to schedule it — `duration_minutes`, `priority`, `recurrence`, an optional `fixed_time` for tasks anchored to a specific clock time, and a `completed` flag. Its only behaviors are about itself: `mark_complete()` and `conflicts_with(other_task)` (checking for a time overlap with another task).
- **Scheduler** is the one class with real logic and no persistent data of its own beyond the day's constraints (`available_minutes`, `start_time`). It takes a pet's tasks plus those constraints and is responsible for producing the day's plan: `sort_tasks()` (by priority/duration), `filter_by_time()` (drop what doesn't fit), `generate_plan()` (build the ordered schedule), and `explain_plan()` (produce the reasoning for why the plan looks the way it does).

I deliberately kept the daily plan itself as the *output* of `Scheduler.generate_plan()` rather than a fifth class, to keep the design to four objects instead of introducing a separate `DailyPlan`/`ScheduledTask` class before I knew whether I'd actually need one.

**b. Design changes**

- Did your design change during implementation?
- If yes, describe at least one change and why you made it.

---

## 2. Scheduling Logic and Tradeoffs

**a. Constraints and priorities**

- What constraints does your scheduler consider (for example: time, priority, preferences)?
- How did you decide which constraints mattered most?

**b. Tradeoffs**

- Describe one tradeoff your scheduler makes.
- Why is that tradeoff reasonable for this scenario?

---

## 3. AI Collaboration

**a. How you used AI**

- How did you use AI tools during this project (for example: design brainstorming, debugging, refactoring)?
- What kinds of prompts or questions were most helpful?

**b. Judgment and verification**

- Describe one moment where you did not accept an AI suggestion as-is.
- How did you evaluate or verify what the AI suggested?

---

## 4. Testing and Verification

**a. What you tested**

- What behaviors did you test?
- Why were these tests important?

**b. Confidence**

- How confident are you that your scheduler works correctly?
- What edge cases would you test next if you had more time?

---

## 5. Reflection

**a. What went well**

- What part of this project are you most satisfied with?

**b. What you would improve**

- If you had another iteration, what would you improve or redesign?

**c. Key takeaway**

- What is one important thing you learned about designing systems or working with AI on this project?
