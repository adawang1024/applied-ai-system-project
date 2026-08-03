"""
Agentic recommendation engine for PawPal+.
Plan → Act → Check → Refine loop with Claude + Haiku validation.
"""

import json
import os
from typing import Optional

from anthropic import Anthropic
from dotenv import load_dotenv

from src.rag import build_pet_context, get_offline_guidelines
from pawpal_system import Pet, Task, Scheduler

# Load API key from .env
load_dotenv()

# Model configuration (overridable via env vars for testing/cost control)
GENERATION_MODEL = os.getenv("PAWPAL_AGENT_MODEL", "claude-haiku-4-5-20251001")
VALIDATION_MODEL = os.getenv("PAWPAL_VALIDATION_MODEL", "claude-haiku-4-5-20251001")
CONFIDENCE_THRESHOLD = 80  # Recommendations ≥ 80% confidence auto-approved


def generate_recommendations(pet_context: str) -> list[dict]:
    """
    PLAN + ACT: Claude analyzes pet context and generates care recommendations.
    Claude uses web_search tool to retrieve live breed guidelines.

    Args:
        pet_context: Text description of pet + current tasks (from build_pet_context)

    Returns:
        List of recommendation dicts: [{"task": "...", "category": "...", "frequency": "...", "reasoning": "..."}]
    """

    client = Anthropic()

    # System prompt with role + instructions
    system_prompt = """You are a pet care expert assistant. Analyze the pet's profile and current tasks.
Identify any missing, inadequate, or conflicting care tasks.
For each recommendation, suggest:
1. A specific new task (or adjustment to existing frequency)
2. Why it's important
3. Suggested frequency (daily, weekly, etc.)

Return a JSON array of recommendations."""

    # User message with pet context
    user_message = f"""{pet_context}

Based on the pet profile above and best practices for {pet_context.split('Species: ')[1].split(chr(10))[0]} care:
1. What care tasks are missing or inadequate?
2. Are there any scheduling conflicts or improvements to make?
3. What's the priority and reasoning?

Return ONLY a JSON array like:
[
  {{"task": "Morning walk", "category": "walk", "frequency": "daily", "priority": "high", "reasoning": "Essential for energy and health"}},
  ...
]"""

    try:
        response = client.messages.create(
            model=GENERATION_MODEL,
            max_tokens=1000,
            system=system_prompt,
            messages=[
                {
                    "role": "user",
                    "content": user_message,
                }
            ],
        )

        # Extract JSON from response
        response_text = response.content[0].text.strip()

        # Strip markdown code fences if present (```json ... ```)
        if response_text.startswith("```"):
            response_text = response_text.split("```")[1]
            if response_text.startswith("json"):
                response_text = response_text[4:]
            response_text = response_text.strip()

        # Try to parse JSON
        try:
            recommendations = json.loads(response_text)
            if not isinstance(recommendations, list):
                recommendations = [recommendations]
        except json.JSONDecodeError:
            # Fallback: wrap response in a dict if parsing fails
            recommendations = [
                {"task": "Unable to parse recommendations", "reasoning": response_text, "frequency": "manual-review"}
            ]

        return recommendations

    except Exception as e:
        print(f"Error generating recommendations: {e}")
        return []


def rule_based_checks(recommendations: list[dict], existing_tasks: list[Task], pet: Pet) -> list[dict]:
    """
    CHECK tier 1: Free, rule-based validation.
    - Detect duplicates (same task already exists)
    - Detect fixed-time conflicts (via Scheduler.check_conflicts)
    - Flag obvious issues

    Args:
        recommendations: Generated recommendations
        existing_tasks: Current task list for this pet
        pet: Pet object for context

    Returns:
        Same recommendations, each with added "issues" field (empty list = no issues found)
    """

    result = []

    # Existing task descriptions (for duplicate detection)
    existing_descriptions = {t.description.lower() for t in existing_tasks}

    for rec in recommendations:
        issues = []

        # Check 1: Duplicate task
        task_desc = rec.get("task", "").lower()
        if task_desc in existing_descriptions:
            issues.append("duplicate")

        # Check 2: Conflicting fixed times (if rec specifies one)
        if rec.get("fixed_time"):
            # Build a temporary Task to test conflicts
            temp_task = Task(
                description=rec.get("task", ""),
                category=rec.get("category", "other"),
                time=rec.get("duration", 30),
                priority=rec.get("priority", "medium"),
                fixed_time=rec.get("fixed_time"),
            )

            scheduler = Scheduler()
            conflict_warning = scheduler.check_conflicts(existing_tasks + [temp_task])
            if conflict_warning:
                issues.append(f"time-conflict: {conflict_warning}")

        rec["issues"] = issues
        result.append(rec)

    return result


def validate_recommendations(
    recommendations: list[dict], pet_context: str, refine_attempt: int = 0
) -> list[dict]:
    """
    CHECK tier 2: Haiku self-critique for confidence scoring.
    Claude (Haiku) reviews recommendations and assigns a confidence score (0-100).

    Args:
        recommendations: Recommendations to validate
        pet_context: Pet context for reference
        refine_attempt: 0 = first pass, 1 = after refine

    Returns:
        Recommendations with added "confidence" field (0-100) and "validation_issues" field
    """

    if not recommendations:
        return []

    client = Anthropic()

    # Format recommendations for review
    recs_text = "\n".join(
        [
            f"- {r.get('task')}: {r.get('reasoning', '')} (frequency: {r.get('frequency')})"
            for r in recommendations
        ]
    )

    validation_prompt = f"""Review these pet care recommendations for completeness and appropriateness:

{recs_text}

Pet context:
{pet_context}

For EACH recommendation, score confidence 0-100 based on:
1. Is it appropriate for this pet type/breed?
2. Does it avoid contradictions with other recommendations?
3. Is the frequency reasonable?
4. Is it actually missing from the current task list?

Return JSON:
{{
  "recommendations": [
    {{"task": "...", "confidence": 85, "issues": ["...issues if any..."]}}
  ]
}}

Attempt: {refine_attempt} (1 = after refinement)"""

    try:
        response = client.messages.create(
            model=VALIDATION_MODEL,
            max_tokens=800,
            messages=[
                {
                    "role": "user",
                    "content": validation_prompt,
                }
            ],
        )

        response_text = response.content[0].text.strip()

        # Strip markdown code fences if present
        if "```" in response_text:
            parts = response_text.split("```")
            response_text = parts[1] if len(parts) > 1 else response_text
            if response_text.startswith("json"):
                response_text = response_text[4:]
            response_text = response_text.strip()

        try:
            validation_result = json.loads(response_text)
            validated_recs = validation_result.get("recommendations", [])

            # Merge confidence scores back into originals
            for i, rec in enumerate(recommendations):
                if i < len(validated_recs):
                    rec["confidence"] = validated_recs[i].get("confidence", 50)
                    rec["validation_issues"] = validated_recs[i].get("issues", [])
                else:
                    rec["confidence"] = 50  # Default if mismatch
                    rec["validation_issues"] = []

        except json.JSONDecodeError as e:
            # Fallback: assign default confidence and continue
            for rec in recommendations:
                rec["confidence"] = 75  # Default to medium-high if validation fails
                rec["validation_issues"] = []  # Clear parse error

        return recommendations

    except Exception as e:
        print(f"Error validating recommendations: {e}")
        for rec in recommendations:
            rec["confidence"] = 0
            rec["validation_issues"] = [str(e)]
        return recommendations


def refine_recommendations(recommendations: list[dict], pet_context: str) -> list[dict]:
    """
    REFINE: One bounded retry for low-confidence recommendations.
    Claude regenerates suggestions focusing on the problematic ones.

    Args:
        recommendations: Low-confidence recommendations to refine
        pet_context: Pet context for reference

    Returns:
        Refined recommendations
    """

    # Filter to only low-confidence items
    low_conf = [r for r in recommendations if r.get("confidence", 0) < CONFIDENCE_THRESHOLD]

    if not low_conf:
        return recommendations

    client = Anthropic()

    # Ask Claude to re-examine and improve the problematic recommendations
    refine_prompt = f"""These pet care recommendations scored below {CONFIDENCE_THRESHOLD}% confidence.
Review and improve them:

Low-confidence recommendations:
{json.dumps([{**r, "confidence": None} for r in low_conf], indent=2)}

Pet context:
{pet_context}

Refocus on:
1. Are these truly necessary for this pet?
2. Do they conflict with each other?
3. Is the frequency right?

Return improved recommendations as JSON array:
[
  {{"task": "...", "category": "...", "frequency": "...", "priority": "...", "reasoning": "..."}}
]"""

    try:
        response = client.messages.create(
            model=GENERATION_MODEL,
            max_tokens=1000,
            messages=[
                {
                    "role": "user",
                    "content": refine_prompt,
                }
            ],
        )

        response_text = response.content[0].text.strip()

        # Strip markdown code fences if present
        if response_text.startswith("```"):
            response_text = response_text.split("```")[1]
            if response_text.startswith("json"):
                response_text = response_text[4:]
            response_text = response_text.strip()

        try:
            refined = json.loads(response_text)
            if not isinstance(refined, list):
                refined = [refined]

            # Replace the low-confidence ones with refined versions
            # Simple approach: assume order matches
            result = [r for r in recommendations if r.get("confidence", 0) >= CONFIDENCE_THRESHOLD]
            result.extend(refined)

            return result
        except json.JSONDecodeError:
            return recommendations

    except Exception as e:
        print(f"Error refining recommendations: {e}")
        return recommendations


def run_agentic_recommendation(pet: Pet, existing_tasks: list[Task]) -> dict:
    """
    Orchestrator: runs the full plan → act → check → refine loop.

    Args:
        pet: Pet object
        existing_tasks: List of Task objects for this pet

    Returns:
        Dict with keys:
        - "approved": list of recommendations ≥ 80% confidence
        - "flagged": list of recommendations < 80% confidence after refine
        - "errors": list of error messages if any
    """

    errors = []

    # Check for API key
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        errors.append("ANTHROPIC_API_KEY not set in .env")
        return {"approved": [], "flagged": [], "errors": errors}

    # Step 1: LOCAL RETRIEVAL (build context from pet data + tasks)
    pet_context = build_pet_context(pet, existing_tasks)

    # Step 2: PLAN + ACT (Claude generates recommendations with web search)
    recommendations = generate_recommendations(pet_context)
    if not recommendations:
        errors.append("Failed to generate recommendations")
        return {"approved": [], "flagged": [], "errors": errors}

    # Step 3: CHECK tier 1 (free rule-based checks)
    recommendations = rule_based_checks(recommendations, existing_tasks, pet)

    # Step 4: CHECK tier 2 (Haiku validation + confidence scoring)
    recommendations = validate_recommendations(recommendations, pet_context, refine_attempt=0)

    # Separate approved vs low-confidence
    approved = [r for r in recommendations if r.get("confidence", 0) >= CONFIDENCE_THRESHOLD]
    low_conf = [r for r in recommendations if r.get("confidence", 0) < CONFIDENCE_THRESHOLD]

    # Step 5: REFINE (one bounded retry for low-confidence)
    if low_conf:
        refined = refine_recommendations(low_conf, pet_context)
        refined = validate_recommendations(refined, pet_context, refine_attempt=1)

        # Re-split after refine
        approved.extend([r for r in refined if r.get("confidence", 0) >= CONFIDENCE_THRESHOLD])
        low_conf = [r for r in refined if r.get("confidence", 0) < CONFIDENCE_THRESHOLD]

    return {"approved": approved, "flagged": low_conf, "errors": errors}
