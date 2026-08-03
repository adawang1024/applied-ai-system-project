"""Tests for the agentic recommendation engine."""

import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.agent import generate_recommendations, rule_based_checks, validate_recommendations, run_agentic_recommendation
from pawpal_system import Pet, Task, Owner


# --- Local retrieval tests ---


def test_rule_based_checks_detects_duplicate_task():
    """Rule-based checker should flag duplicate tasks."""
    existing_tasks = [
        Task(description="Morning walk", category="walk", time=30, priority="high")
    ]

    recommendations = [
        {"task": "Morning walk", "category": "walk", "frequency": "daily", "priority": "high", "reasoning": "Exercise"}
    ]

    pet = Pet(name="Mochi", species="dog", breed="Golden Retriever")
    result = rule_based_checks(recommendations, existing_tasks, pet)

    assert len(result) == 1
    assert "duplicate" in result[0].get("issues", [])


def test_rule_based_checks_no_issues_for_new_task():
    """Rule-based checker should not flag new, non-conflicting tasks."""
    existing_tasks = [
        Task(description="Morning walk", category="walk", time=30, priority="high")
    ]

    recommendations = [
        {"task": "Evening walk", "category": "walk", "frequency": "daily", "priority": "high", "reasoning": "Evening exercise"}
    ]

    pet = Pet(name="Mochi", species="dog", breed="Golden Retriever")
    result = rule_based_checks(recommendations, existing_tasks, pet)

    assert len(result) == 1
    assert result[0].get("issues", []) == []


def test_rule_based_checks_detects_time_conflicts():
    """Rule-based checker should detect fixed-time conflicts."""
    existing_tasks = [
        Task(
            description="Vet appointment",
            category="health",
            time=45,
            priority="high",
            fixed_time="14:00"
        )
    ]

    recommendations = [
        {
            "task": "Grooming",
            "category": "grooming",
            "frequency": "weekly",
            "priority": "medium",
            "reasoning": "Maintain coat",
            "fixed_time": "14:00"  # Same time as vet appointment
        }
    ]

    pet = Pet(name="Whiskers", species="cat", breed="Persian")
    result = rule_based_checks(recommendations, existing_tasks, pet)

    assert len(result) == 1
    assert any("time-conflict" in issue for issue in result[0].get("issues", []))


# --- Validation tests ---


@patch("src.agent.Anthropic")
def test_validate_recommendations_assigns_confidence(mock_anthropic):
    """Validation should assign confidence scores to each recommendation."""
    mock_client = MagicMock()
    mock_anthropic.return_value = mock_client

    # Mock Haiku response with confidence scores
    mock_response = MagicMock()
    mock_response.content = [
        MagicMock(text='{"recommendations": [{"task": "Morning walk", "confidence": 95, "issues": []}]}')
    ]
    mock_client.messages.create.return_value = mock_response

    recommendations = [
        {"task": "Morning walk", "category": "walk", "frequency": "daily", "priority": "high", "reasoning": "Exercise"}
    ]

    pet_context = "Pet: Golden Retriever, 3 years old"
    result = validate_recommendations(recommendations, pet_context, refine_attempt=0)

    assert len(result) == 1
    assert result[0].get("confidence") == 95
    assert mock_client.messages.create.called


@patch("src.agent.Anthropic")
def test_validate_recommendations_handles_parse_error(mock_anthropic):
    """Validation should handle malformed JSON response gracefully."""
    mock_client = MagicMock()
    mock_anthropic.return_value = mock_client

    # Mock response with invalid JSON
    mock_response = MagicMock()
    mock_response.content = [MagicMock(text="not valid json")]
    mock_client.messages.create.return_value = mock_response

    recommendations = [
        {"task": "Morning walk", "category": "walk", "frequency": "daily", "priority": "high", "reasoning": "Exercise"}
    ]

    pet_context = "Pet: Golden Retriever"
    result = validate_recommendations(recommendations, pet_context)

    assert len(result) == 1
    assert result[0].get("confidence") == 50  # Default fallback


# --- Orchestration tests ---


@patch.dict("os.environ", {"ANTHROPIC_API_KEY": "test-key"})
@patch("src.agent.generate_recommendations")
@patch("src.agent.validate_recommendations")
def test_orchestrator_separates_approved_and_flagged(mock_validate, mock_generate):
    """Orchestrator should separate high-confidence from low-confidence recommendations."""
    # Mock generation
    mock_generate.return_value = [
        {"task": "Morning walk", "category": "walk", "frequency": "daily", "priority": "high", "reasoning": "Exercise"},
        {"task": "Teeth brushing", "category": "grooming", "frequency": "daily", "priority": "high", "reasoning": "Dental"}
    ]

    # Mock validation: first call returns mixed confidence, second call is refine
    def validate_side_effect(recs, ctx, refine_attempt=0):
        if refine_attempt == 0:
            recs[0]["confidence"] = 95  # High
            recs[1]["confidence"] = 65  # Low
        else:
            recs[0]["confidence"] = 85  # Improved
        for r in recs:
            r["validation_issues"] = []
        return recs

    mock_validate.side_effect = validate_side_effect

    pet = Pet(name="Mochi", species="dog", breed="Golden Retriever")
    existing_tasks = []

    result = run_agentic_recommendation(pet, existing_tasks)

    assert len(result["approved"]) >= 1
    assert "approved" in result
    assert "flagged" in result
    assert "errors" in result


@patch.dict("os.environ", {}, clear=True)
def test_orchestrator_returns_error_without_api_key():
    """Orchestrator should return error if API key not set."""
    pet = Pet(name="Mochi", species="dog")
    existing_tasks = []

    result = run_agentic_recommendation(pet, existing_tasks)

    assert len(result["errors"]) > 0
    assert "ANTHROPIC_API_KEY" in result["errors"][0]
    assert result["approved"] == []
    assert result["flagged"] == []


# --- Integration test ---


@patch.dict("os.environ", {"ANTHROPIC_API_KEY": "test-key"})
@patch("src.agent.Anthropic")
def test_full_agentic_loop_end_to_end(mock_anthropic_class):
    """End-to-end: generate → check → validate → refine if needed."""
    mock_client = MagicMock()
    mock_anthropic_class.return_value = mock_client

    # Mock generation response
    gen_response = MagicMock()
    gen_response.content = [
        MagicMock(text="""[
            {"task": "Morning walk", "category": "walk", "frequency": "daily", "priority": "high", "reasoning": "Exercise needed"},
            {"task": "Feeding", "category": "feeding", "frequency": "daily", "priority": "high", "reasoning": "Nutrition"}
        ]""")
    ]

    # Mock validation response (both passes and low confidence)
    val_response = MagicMock()
    val_response.content = [
        MagicMock(text="""{"recommendations": [
            {"task": "Morning walk", "confidence": 95, "issues": []},
            {"task": "Feeding", "confidence": 70, "issues": ["already-exists-similar"]}
        ]}""")
    ]

    # First call is generation, rest are validation/refine
    mock_client.messages.create.side_effect = [gen_response, val_response, val_response]

    pet = Pet(name="Mochi", species="dog", breed="Golden Retriever")
    existing_tasks = [
        Task(description="Breakfast", category="feeding", time=10, priority="high")
    ]

    result = run_agentic_recommendation(pet, existing_tasks)

    # Should have called Claude at least twice (generate + validate)
    assert mock_client.messages.create.call_count >= 2
    assert "approved" in result
    assert "flagged" in result


if __name__ == "__main__":
    import pytest
    pytest.main([__file__, "-v"])
