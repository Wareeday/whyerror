# whyerror ⚡

> AI-powered Python error explainer. Pipe your error, get an instant fix.

```bash
python app.py 2>&1 | whyerror
```

No more copy-pasting errors into ChatGPT. No more Stack Overflow tab-switching. Just instant, context-aware explanations right in your terminal.

---

## Output Example

```
  ERROR   KeyError: 'user_id'
  → app.py line 47

What happened
  You're accessing a dict key 'user_id' that doesn't exist in the dict.

Most likely cause
  The dict only has key 'id' — the API response structure changed or
  the key was renamed from 'user_id' to 'id' on line 12.

How to fix
  Change dict['user_id'] to dict['id']
  Or use dict.get('user_id') for safe access.

  Confidence: 92%
```

---

## Install

```bash
pip install whyerror
```

**Then install a local LLM (free, runs offline):**

```bash
# Install Ollama: https://ollama.ai
ollama pull llama3.2
```

**Or use Groq (free tier, faster, needs API key):**

```bash
# Get free key: https://console.groq.com
export GROQ_API_KEY=your_key_here
```

---

## Usage

### Pipe mode (recommended)
```bash
python app.py 2>&1 | whyerror
```

### Direct file mode
```bash
whyerror --file app.py
```

### Choose backend
```bash
whyerror --backend groq --file app.py
whyerror config --backend ollama
```

### See current config
```bash
whyerror config --show
```

---

## Works with any Python error

- `KeyError`, `TypeError`, `ValueError`
- `AttributeError`, `NameError`, `IndexError`
- `ImportError`, `ModuleNotFoundError`
- `FileNotFoundError`, `RuntimeError`
- Django, FastAPI, Flask tracebacks
- Pytest failures

---

## Zero cost, runs locally

- **Ollama** (default): completely offline, free forever
- **Groq free tier**: faster, 14,400 requests/day free

---

## Contributing

All contributions welcome. See [CONTRIBUTING.md](CONTRIBUTING.md).

```
whyerror/
├── whyerror/
│   ├── cli.py        # Entry point
│   ├── parser.py     # Traceback parser
│   ├── context.py    # Source code reader
│   ├── llm.py        # LLM integration
│   ├── formatter.py  # Terminal output
│   └── config.py     # Settings
└── tests/
```

---

## License

MIT