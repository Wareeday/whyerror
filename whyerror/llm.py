"""
llm.py — Ollama or groq call for error explanation. Send error to LLMand get structured explanation back.
Returns dict with keys: what_happened, most_likely_cause, fix, confidence
"""

import json
import os
from typing import Optional
from .config import get_config


def build_prompt(error_type: str, error_message: str, traceback: str, source_context: str) -> str:
    return f"""You are an expert Python debugger. Analyze this Python error and respond ONLY with a JSON object.

ERROR TYPE: {error_type}
ERROR MESSAGE: {error_message}

FULL TRACEBACK:
{traceback}

SOURCE CODE CONTEXT:
{source_context}

Respond with ONLY this JSON (no markdown, no extra text):
{{
  "what_happened": "1-2 sentences explaining what went wrong in simple terms",
  "most_likely_cause": "the specific reason this error occurred based on the code",
  "fix": "exact code change or step to fix this",
  "confidence": 85
}}

confidence is a number 0-100 based on how certain you are about the diagnosis.
Keep all explanations under 2 sentences each. Be specific, not generic."""


def explain_error(error_type: str, error_message: str, traceback: str, source_context: str) -> dict:
    """
    Send error to LLM and get structured explanation back.
    Returns dict with keys: what_happened, most_likely_cause, fix, confidence
    """
    config = get_config()
    prompt = build_prompt(error_type, error_message, traceback, source_context)

    if config["backend"] == "groq":
        return _call_groq(prompt, config)
    else:
        return _call_ollama(prompt, config)


def _call_ollama(prompt: str, config: dict) -> dict:
    try:
        import urllib.request
        import urllib.error

        payload = json.dumps({
            "model": config.get("ollama_model", "llama3.2"),
            "prompt": prompt,
            "stream": False,
        }).encode("utf-8")

        req = urllib.request.Request(
            f"{config.get('ollama_host', 'http://localhost:11434')}/api/generate",
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        with urllib.request.urlopen(req, timeout=60) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            raw_text = data.get("response", "")
            return _parse_llm_response(raw_text)

    except urllib.error.URLError:
        return _fallback_response("Ollama not running. Install from https://ollama.ai and run: ollama pull llama3.2")
    except Exception as e:
        return _fallback_response(f"Ollama error: {str(e)}")


def _call_groq(prompt: str, config: dict) -> dict:
    try:
        import urllib.request
        import urllib.error

        api_key = config.get("groq_api_key") or os.environ.get("GROQ_API_KEY", "")
        if not api_key:
            return _fallback_response(
                "GROQ_API_KEY not set. Get free key from https://console.groq.com "
                "then: export GROQ_API_KEY=your_key"
            )

        payload = json.dumps({
            "model": "llama-3.2-3b-preview",
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": 400,
            "temperature": 0.1,
        }).encode("utf-8")

        req = urllib.request.Request(
            "https://api.groq.com/openai/v1/chat/completions",
            data=payload,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {api_key}",
            },
            method="POST",
        )

        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            raw_text = data["choices"][0]["message"]["content"]
            return _parse_llm_response(raw_text)

    except urllib.error.HTTPError as e:
        return _fallback_response(f"Groq API error {e.code}: check your API key")
    except Exception as e:
        return _fallback_response(f"Groq error: {str(e)}")


def _parse_llm_response(raw_text: str) -> dict:
    """Parse LLM response and extract structured information."""
    text = raw_text.strip()

    # Remove markdown code blocks if present
    if "```json" in text:
        text = text.split("```json")[1].split("```")[0].strip()
    elif "```" in text:
        text = text.split("```")[1].split("```")[0].strip()

    # First { se last } tak extract karo
    start = text.find("{")
    end = text.rfind("}") + 1
    if start != -1 and end > start:
        text = text[start:end]

    try:
        data = json.loads(text)
        return {
            "what_happened": data.get("what_happened", "Could not determine."),
            "most_likely_cause": data.get("most_likely_cause", "Could not determine."),
            "fix": data.get("fix", "Could not determine."),
            "confidence": int(data.get("confidence", 50)),
        }
    except (json.JSONDecodeError, ValueError):
        return _fallback_response(f"Could not parse LLM response: {raw_text[:100]}")


def _fallback_response(reason: str) -> dict:
    return {
        "what_happened": reason,
        "most_likely_cause": "N/A",
        "fix": "N/A",
        "confidence": 0,
    }