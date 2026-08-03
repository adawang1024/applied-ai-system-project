"""
Evaluation script for PawPal+ agentic system.
Runs predefined test cases and prints a summary of recommendation quality.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from src.agent import run_agentic_recommendation
from pawpal_system import Pet, Task


def run_evaluation():
    """Run evaluation on 5 test cases and print summary."""

    print("=" * 70)
    print("PawPal+ Agentic Recommendation System — Evaluation")
    print("=" * 70)

    test_cases = [
        {
            "name": "Golden Retriever (high-energy)",
            "pet": Pet(name="Mochi", species="dog", breed="Golden Retriever", age=3),
            "tasks": [Task(description="Morning walk", category="walk", time=30, priority="high", frequency="daily")],
            "expected_themes": ["evening", "exercise", "mental", "dental"],
        },
        {
            "name": "Persian Cat (grooming-intensive)",
            "pet": Pet(name="Whiskers", species="cat", breed="Persian", age=5),
            "tasks": [Task(description="Feeding", category="feeding", time=10, priority="high", frequency="daily")],
            "expected_themes": ["groom", "brush", "litter", "eye"],
        },
        {
            "name": "Chihuahua (small breed)",
            "pet": Pet(name="Tiny", species="dog", breed="Chihuahua", age=2),
            "tasks": [Task(description="Indoor play", category="enrichment", time=15, priority="medium", frequency="daily")],
            "expected_themes": ["dental", "temperature", "exercise", "socialization"],
        },
        {
            "name": "Siamese Cat (social breed)",
            "pet": Pet(name="Luna", species="cat", breed="Siamese", age=4),
            "tasks": [],
            "expected_themes": ["interact", "play", "litter", "water"],
        },
        {
            "name": "Mixed Breed (unknown, new pet)",
            "pet": Pet(name="Max", species="dog", breed=None, age=None),
            "tasks": [],
            "expected_themes": ["vet", "wellness", "feeding", "exercise"],
        },
    ]

    results = []

    for i, test_case in enumerate(test_cases, 1):
        print(f"\n[Test {i}/5] {test_case['name']}")
        print("-" * 70)

        pet = test_case["pet"]
        existing_tasks = test_case["tasks"]
        expected_themes = test_case["expected_themes"]

        # Run the agentic workflow
        result = run_agentic_recommendation(pet, existing_tasks)

        if result.get("errors"):
            print(f"❌ FAILED: {result['errors']}")
            results.append({"name": test_case["name"], "passed": False, "reason": "Error during generation"})
            continue

        approved = result.get("approved", [])
        flagged = result.get("flagged", [])
        total_recs = len(approved) + len(flagged)

        # Calculate metrics
        avg_confidence = (
            sum(r.get("confidence", 50) for r in approved + flagged) / total_recs if total_recs > 0 else 0
        )
        approval_rate = len(approved) / total_recs if total_recs > 0 else 0

        # Check if expected themes appear in recommendations
        all_recs = approved + flagged
        all_text = " ".join([r.get("task", "").lower() + " " + r.get("reasoning", "").lower() for r in all_recs])
        matched_themes = sum(1 for theme in expected_themes if theme.lower() in all_text)
        theme_coverage = matched_themes / len(expected_themes) if expected_themes else 0

        # Pass/fail criteria
        passed = (
            len(approved) > 0  # At least one recommendation approved
            and avg_confidence >= 0.75  # Average confidence >= 75%
            and theme_coverage >= 0.5  # At least 50% of expected themes covered
        )

        results.append(
            {
                "name": test_case["name"],
                "passed": passed,
                "approved": len(approved),
                "flagged": len(flagged),
                "avg_confidence": avg_confidence,
                "theme_coverage": theme_coverage,
            }
        )

        # Print results for this test
        print(f"Recommendations: {len(approved)} approved, {len(flagged)} flagged")
        print(f"Average confidence: {avg_confidence:.0%}")
        print(f"Expected themes covered: {matched_themes}/{len(expected_themes)} ({theme_coverage:.0%})")
        print(f"Status: {'✅ PASS' if passed else '❌ FAIL'}")

        # Show sample recommendations
        if approved:
            print(f"\nApproved recommendations (sample):")
            for rec in approved[:2]:
                print(f"  • {rec.get('task', 'N/A')} ({rec.get('confidence', 0):.0%} confidence)")

    # Print summary
    print("\n" + "=" * 70)
    print("EVALUATION SUMMARY")
    print("=" * 70)

    passed_count = sum(1 for r in results if r["passed"])
    total_count = len(results)

    print(f"\nTests passed: {passed_count}/{total_count}")
    print(f"Success rate: {passed_count/total_count:.0%}")

    avg_confidence_all = sum(r.get("avg_confidence", 0.5) for r in results) / len(results)
    print(f"Average confidence across all tests: {avg_confidence_all:.0%}")

    print(f"\nDetailed Results:")
    for r in results:
        status = "✅" if r["passed"] else "❌"
        print(
            f"  {status} {r['name']:<35} "
            f"(Approved: {r.get('approved', 0)}, Flagged: {r.get('flagged', 0)}, "
            f"Confidence: {r.get('avg_confidence', 0):.0%})"
        )

    print("\n" + "=" * 70)
    print(f"OVERALL: {passed_count} of {total_count} tests passed")
    print("=" * 70)

    return passed_count == total_count


if __name__ == "__main__":
    success = run_evaluation()
    sys.exit(0 if success else 1)
