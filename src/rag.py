"""
Retrieval-Augmented Generation (RAG) for PawPal+.
Builds pet context from local data (task list, pet metadata) for Claude to use.
Cached breed guidelines available as offline fallback when API key not configured.
"""

from typing import Optional


def build_pet_context(pet, existing_tasks: list) -> str:
    """
    Build a text summary of the pet and its current tasks for Claude to analyze.

    Args:
        pet: Pet dataclass instance
        existing_tasks: List of Task instances for this pet

    Returns:
        Formatted context string describing the pet and tasks
    """
    context = f"""
## Pet Profile
- Name: {pet.name}
- Species: {pet.species}
- Breed: {pet.breed or "Not specified"}
- Age: {pet.age or "Unknown"} years
- Notes: {pet.notes or "None"}

## Current Care Tasks
"""

    if not existing_tasks:
        context += "No tasks currently assigned.\n"
    else:
        for task in existing_tasks:
            context += f"- {task.description} ({task.category})\n"
            context += f"  Priority: {task.priority} | Frequency: {task.frequency} | Duration: {task.time}min\n"
            if task.fixed_time:
                context += f"  Fixed time: {task.fixed_time}\n"

    return context


def get_offline_guidelines(pet_type: str, breed: Optional[str]) -> str:
    """
    Return cached breed guidelines for offline use (when API key not available).
    Used as fallback; not the primary RAG source in the new design.

    Args:
        pet_type: "dog", "cat", etc.
        breed: specific breed name, or None to use general guidelines

    Returns:
        Guidelines text
    """

    if breed:
        guidelines = _get_cached_guidelines(pet_type, breed)
        if guidelines:
            return guidelines

    return _get_general_guidelines(pet_type)


def _get_cached_guidelines(pet_type: str, breed: str) -> Optional[str]:
    """Return cached guidelines for known breeds."""

    guidelines_db = {
        ("dog", "Golden Retriever"): """
        Golden Retriever Care Guidelines:
        - Exercise: 1-2 hours daily (high energy breed)
        - Feeding: 2-3 cups high-quality food daily, split into 2 meals
        - Grooming: Brush 3-4 times weekly; professional grooming every 6-8 weeks
        - Health: Check ears weekly (prone to ear infections); monitor hip/elbow health
        - Socialization: High need for social interaction and family time
        - Training: Highly trainable; need mental stimulation daily
        - Water: Fresh water available at all times
        """,

        ("dog", "Chihuahua"): """
        Chihuahua Care Guidelines:
        - Exercise: 20-30 minutes daily (low energy breed)
        - Feeding: 1/4 to 1/2 cup food daily, split into 2-3 meals
        - Grooming: Brush 2-3 times weekly; minimal professional grooming needed
        - Health: Prone to dental issues; regular teeth cleaning recommended
        - Socialization: Can be territorial; early socialization important
        - Training: May have stubborn tendencies; positive reinforcement works best
        - Temperature: Sensitive to cold; may need sweater in winter
        """,

        ("cat", "Siamese"): """
        Siamese Cat Care Guidelines:
        - Exercise: 20-30 minutes interactive play daily
        - Feeding: 200-250 calories daily, split into 2 meals; high-protein diet
        - Grooming: Brush 2-3 times weekly to prevent matting
        - Health: Prone to respiratory issues; monitor breathing
        - Social: Very social; need regular interaction and companionship
        - Litter box: 1 box per cat + 1 extra; clean daily
        - Environmental enrichment: Cat trees, toys, window perches essential
        - Dental: Teeth cleaning important; watch for plaque buildup
        """,

        ("cat", "Persian"): """
        Persian Cat Care Guidelines:
        - Exercise: 15-20 minutes daily (lower energy, prefer calm environment)
        - Feeding: 200-250 calories daily, split into 2 meals
        - Grooming: Daily brushing essential to prevent matting and tangles
        - Health: Prone to eye discharge; clean eyes daily with soft cloth
        - Breathing: May have respiratory issues; keep away from extreme temperatures
        - Litter box: 1 box per cat + 1 extra; preferably larger for long hair
        - Environment: Prefer calm, predictable routines; avoid loud noises
        - Dental: Regular teeth checks; prone to gingivitis
        """,
    }

    key = (pet_type.lower(), breed)
    return guidelines_db.get(key)


def _get_general_guidelines(pet_type: str) -> str:
    """Return general guidelines for a pet type."""

    general = {
        "dog": """
        General Dog Care Guidelines:
        - Exercise: Most dogs need 30 minutes to 2+ hours daily (varies by breed/age)
        - Feeding: 1-2 meals daily depending on age; quality dog food essential
        - Grooming: Brush weekly; professional grooming every 4-12 weeks depending on coat
        - Health: Annual vet checkups; keep vaccinations current
        - Dental: Brush teeth 3-5 times weekly; professional cleaning as recommended
        - Social: Dogs are pack animals; need regular interaction and training
        - Water: Fresh water available 24/7
        - Rest: Adult dogs need 12-14 hours sleep daily
        """,

        "cat": """
        General Cat Care Guidelines:
        - Exercise: 15-20 minutes interactive play daily; more for younger cats
        - Feeding: 1-2 meals daily; high-protein diet important
        - Grooming: Brush 2-3 times weekly; more for long-haired breeds
        - Litter box: 1 box per cat + 1 extra; clean daily
        - Health: Annual vet checkups; keep vaccinations current
        - Dental: Teeth cleaning important; watch for tartar buildup
        - Enrichment: Cat trees, toys, window perches, hiding spots
        - Water: Fresh water available; some cats prefer running water
        - Rest: Cats need 12-16 hours sleep daily
        """,

        "other": """
        General Pet Care Guidelines:
        - Regular veterinary checkups (at least annually)
        - Fresh water available at all times
        - Appropriate diet for species and age
        - Regular grooming and hygiene
        - Exercise/enrichment tailored to species
        - Clean living environment
        - Preventative health care (vaccinations, parasite control)
        - Behavioral training and socialization where appropriate
        """,
    }

    return general.get(pet_type.lower(), general["other"])
