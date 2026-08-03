"""
Example usage of the RAG module in PawPal+.
Shows how to retrieve pet guidelines and format them for Claude.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.rag import search_pet_guidelines, format_guidelines_for_prompt


def example_usage():
    """Demonstrate RAG retrieval workflow."""

    # Step 1: Retrieve guidelines for a specific pet
    print("🐾 Step 1: Retrieving pet guidelines...\n")

    guidelines = search_pet_guidelines(
        pet_type="bird",
        breed="parrot",
        debug=True  # Show web search results
    )
    print(f"Guidelines retrieved:\n{guidelines}\n")

    # Step 2: Format for Claude prompt
    print("📋 Step 2: Formatting for AI prompt...\n")

    formatted = format_guidelines_for_prompt(guidelines)
    print(f"Formatted context:\n{formatted}\n")

    # Step 3: Use in Claude API call (pseudocode for Phase 2)
    print("⚙️ Step 3: Integration point for Claude API:\n")
    print("""
    # This will be used in Phase 2:
    response = client.messages.create(
        model="claude-opus-5",
        messages=[
            {
                "role": "user",
                "content": f"{formatted}\\n\\nCurrent tasks: {task_list}\\n\\nSuggest missing care tasks."
            }
        ]
    )
    """)


if __name__ == "__main__":
    example_usage()
