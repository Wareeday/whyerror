"""
config.py — LLM backend aur settings manage karta hai
"""

import os
import json
from pathlib import Path

CONFIG_FILE = Path.home() / ".whyerror" / "config.json"

DEFAULTS = {
    "backend": "ollama",
    "ollama_host": "http://localhost:11434",
    "ollama_model": "llama3.2",
    "groq_api_key": "",
}


def get_config() -> dict:
    config = DEFAULTS.copy()

    if CONFIG_FILE.exists():
        try:
            with open(CONFIG_FILE) as f:
                saved = json.load(f)
                config.update(saved)
        except (json.JSONDecodeError, IOError):
            pass

    if os.environ.get("WHYERROR_BACKEND"):
        config["backend"] = os.environ["WHYERROR_BACKEND"]
    if os.environ.get("GROQ_API_KEY"):
        config["groq_api_key"] = os.environ["GROQ_API_KEY"]
        config["backend"] = "groq"
    if os.environ.get("OLLAMA_MODEL"):
        config["ollama_model"] = os.environ["OLLAMA_MODEL"]

    return config


def save_config(updates: dict):
    CONFIG_FILE.parent.mkdir(parents=True, exist_ok=True)
    current = get_config()
    current.update(updates)
    with open(CONFIG_FILE, "w") as f:
        json.dump(current, f, indent=2)
