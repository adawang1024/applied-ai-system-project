"""Tests for the RAG (Retrieval-Augmented Generation) module."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.rag import build_pet_context, get_offline_guidelines
from pawpal_system import Pet, Task


# --- Local context retrieval ---


def test_build_pet_context_includes_pet_profile():
    """Pet context should include breed, age, species."""
    pet = Pet(name="Mochi", species="dog", breed="Golden Retriever", age=3)
    tasks = []

    context = build_pet_context(pet, tasks)

    assert "Mochi" in context
    assert "Golden Retriever" in context
    assert "dog" in context
    assert "3 years" in context


def test_build_pet_context_includes_current_tasks():
    """Pet context should list existing tasks."""
    pet = Pet(name="Mochi", species="dog")
    tasks = [
        Task(description="Morning walk", category="walk", time=30, priority="high", frequency="daily"),
        Task(description="Feeding", category="feeding", time=10, priority="high", frequency="daily")
    ]

    context = build_pet_context(pet, tasks)

    assert "Morning walk" in context
    assert "Feeding" in context
    assert "daily" in context


def test_build_pet_context_handles_no_tasks():
    """Pet context should handle pets with no tasks gracefully."""
    pet = Pet(name="Mochi", species="dog", breed="Golden Retriever")
    tasks = []

    context = build_pet_context(pet, tasks)

    assert "Mochi" in context
    assert "No tasks" in context.lower() or "tasks" in context.lower()


def test_build_pet_context_handles_missing_breed():
    """Pet context should handle missing breed gracefully."""
    pet = Pet(name="Whiskers", species="cat")  # breed is None
    tasks = []

    context = build_pet_context(pet, tasks)

    assert "Whiskers" in context
    assert "cat" in context
    assert "Not specified" in context or "none" in context.lower()


# --- Offline guidelines fallback ---


def test_get_offline_guidelines_golden_retriever():
    """Should return Golden Retriever-specific guidelines."""
    guidelines = get_offline_guidelines("dog", "Golden Retriever")

    assert "Golden Retriever" in guidelines or "exercise" in guidelines.lower()
    assert "hour" in guidelines.lower()  # Should mention hours of exercise


def test_get_offline_guidelines_siamese_cat():
    """Should return Siamese cat-specific guidelines."""
    guidelines = get_offline_guidelines("cat", "Siamese")

    assert "Siamese" in guidelines or "social" in guidelines.lower()


def test_get_offline_guidelines_unknown_breed_uses_general():
    """Should fall back to general guidelines for unknown breeds."""
    guidelines = get_offline_guidelines("dog", "Unknown Breed XYZ")

    # Should contain general dog care info, not fail
    assert guidelines
    assert len(guidelines) > 100
    assert "dog" in guidelines.lower() or "exercise" in guidelines.lower()


def test_get_offline_guidelines_no_breed_uses_general():
    """Should return general guidelines when breed is None."""
    guidelines = get_offline_guidelines("dog", None)

    assert guidelines
    assert "dog" in guidelines.lower()


def test_offline_guidelines_different_breeds_differ():
    """Different breeds should get different guidelines."""
    golden = get_offline_guidelines("dog", "Golden Retriever")
    chihuahua = get_offline_guidelines("dog", "Chihuahua")

    # Should be different guidelines
    assert golden != chihuahua
    # Golden Retriever should mention more exercise
    assert "hour" in golden.lower() or "2" in golden
    assert "minute" in chihuahua.lower() or "30" in chihuahua


def test_offline_guidelines_cat_vs_dog():
    """Cat and dog guidelines should differ."""
    dog_guide = get_offline_guidelines("dog", None)
    cat_guide = get_offline_guidelines("cat", None)

    assert dog_guide != cat_guide
    assert "dog" in dog_guide.lower()
    assert "cat" in cat_guide.lower()


if __name__ == "__main__":
    import pytest
    pytest.main([__file__, "-v"])
