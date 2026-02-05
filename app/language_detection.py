from typing import Optional


SUPPORTED_LANGUAGES = {
    "en": "english",
    "english": "english",
    "ta": "tamil",
    "tamil": "tamil",
    "hi": "hindi",
    "hindi": "hindi",
    "te": "telugu",
    "telugu": "telugu",
    "ml": "malayalam",
    "malayalam": "malayalam",
}


def normalize_language_code(language: Optional[str]) -> str:
    """
    Normalize user-provided language input to a canonical form.

    If the language is not recognized, returns "unknown" but never None.
    """
    if not language:
        return "unknown"

    lang = language.strip().lower()
    if not lang:
        return "unknown"

    return SUPPORTED_LANGUAGES.get(lang, "unknown")

