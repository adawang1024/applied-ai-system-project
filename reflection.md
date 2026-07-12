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

**a. Which AI coding assistant features were most effective for building your scheduler?**

The tight edit-then-verify loop was the most valuable feature by far. Every time Claude Code changed `pawpal_system.py` or the test file, it immediately ran `pytest` and showed me the pass/fail output before claiming anything was done, so I never had to take "I fixed it" on faith. That loop is what let me work through the three real bugs I found (recurrence-date drift, string-based time sorting, and silently-shifted fixed-time conflicts): for each one, the assistant first wrote a test that pinned down the *current* behavior, I confirmed whether it was actually a bug worth fixing, and only then did we change the implementation and watch that same test flip from failing to passing.

The second most useful feature was using `pytest.mark.xfail` as a running "known issues" list instead of scattering comments through the code. It gave me a literal, executable checklist of exactly which behaviors were wrong and why, plus a signal (`XPASS`) that would fire automatically the moment a fix landed — more reliable than a comment that could silently go stale.

Third, having the assistant pause and ask before taking an action outside the codebase itself — e.g., before running `npx` to download `mermaid-cli` just to export a UML PNG — meant I stayed the one deciding what external side effects happened, rather than discovering afterward that something had been installed.

**b. Give one example of an AI suggestion you rejected or modified to keep your system design clean.**

When we first wrote a test for the "two fixed-time tasks overlap" scenario, the assumption baked into that test was that the *second* (overlapping) task should still show up in the schedule at its own original `fixed_time` — i.e., the eventual fix would just need to stop "shifting" it. Once I worked through a concrete example (a Walk fixed at 08:00–08:30 and a Groom fixed at 08:15), it became clear that expectation didn't actually make sense: you can't honor two literally overlapping fixed times in one schedule, so "keep its original time" wasn't a coherent fix at all. I rejected that framing, and we changed the design instead — a fixed task that conflicts with an earlier one now gets moved to the `skipped` list, and the test was rewritten to assert that outcome. That kept the scheduler's contract honest (a time slot is only ever promised to one task) instead of papering over the conflict with a display trick.

**c. How did using separate chat sessions for different phases help you stay organized?**

The initial class skeletons and UML draft came out of an earlier session focused purely on design, before any test-writing or bug-fixing conversation existed. Keeping that phase in its own session meant the core architecture (four classes, one responsibility each) got decided without the noise of implementation detail creeping in. Later, in a separate session focused on building out logic, writing tests, and fixing bugs, I could treat that original design as a stable reference rather than something actively being renegotiated mid-debug. And when it was time to sync the UML diagram back to the final implementation, I could hand the assistant just the diagram and the finished code and ask "what's out of date," instead of that comparison being buried somewhere inside a long implementation thread. Splitting phases this way kept each conversation's context matched to one job — design, or implementation, or reconciliation — instead of one giant thread where earlier assumptions and later corrections blur together.

**d. Summarize what you learned about being the "lead architect" when collaborating with powerful AI tools.**

The biggest thing I learned is that the assistant is extremely good at mechanically verifiable work — writing a test, running the suite, editing several files consistently, rendering a diagram — but it isn't the one who should decide what "correct" means. Every real judgment call in this project (is this actually a bug, should a conflicting task be skipped or shifted, should a warning be `st.warning` or `st.error`, is this test genuinely redundant or just superficially similar) stayed a question I had to answer, usually because the assistant explicitly asked rather than assuming. Being the lead architect meant staying the one who decided what the system *should* do, and using the AI to make each of those decisions cheap to verify and implement — not to make the decisions for me.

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
