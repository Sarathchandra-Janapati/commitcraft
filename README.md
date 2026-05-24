# commitcraft ✦

> AI-powered git commit message generator — free, local, no API key needed.

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Powered by Ollama](https://img.shields.io/badge/powered%20by-Ollama-black.svg)](https://ollama.ai)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

`commitcraft` analyzes your staged git changes and uses a **local AI model via Ollama** to generate a meaningful, conventional commit message — completely free, runs on your machine, no internet required.

## Demo

```
$ commitcraft

╭─────────────────────────────────────────────────╮
│  commitcraft ✦ AI-powered commit messages       │
│  Powered by Ollama — free & local               │
╰─────────────────────────────────────────────────╯

Using model: llama3.2
Analyzing staged changes...
Found changes in 2 file(s):
  • src/api/client.py
  • tests/test_client.py

╭─── ✨ Suggested Commit Message ──────────────────╮
│                                                  │
│  feat: add retry logic to API client             │
│                                                  │
│  - Added max_retries parameter to APIClient      │
│  - Implemented exponential backoff in requests   │
│  - Added unit tests for retry behavior           │
│                                                  │
╰──────────────────────────────────────────────────╯

  y = use this  |  e = edit  |  r = regenerate  |  q = quit
What would you like to do? [y]:
```

## Requirements

- Python 3.11+
- Git
- [Ollama](https://ollama.ai) installed and running

## Setup

### 1. Install Ollama

Download from [ollama.ai](https://ollama.ai) and install it.

### 2. Pull a model

```bash
ollama pull llama3.2       # recommended — fast and smart
# or
ollama pull mistral        # great alternative
# or
ollama pull codellama      # code-focused model
```

### 3. Install commitcraft

```bash
pip install commitcraft
```

Or from source:

```bash
git clone https://github.com/yourusername/commitcraft
cd commitcraft
pip install -e .
```

## Usage

Stage your changes as usual, then run `commitcraft`:

```bash
git add .
commitcraft
```

### Options

| Option | Description |
|--------|-------------|
| `--model TEXT` | Ollama model to use (default: `llama3.2`) |
| `--dry-run` | Show message without committing |
| `--list-models` | List all available Ollama models |
| `--version` | Show version |
| `--help` | Show help |

### Examples

```bash
# Use default model (llama3.2)
commitcraft

# Use a different model
commitcraft --model mistral
commitcraft --model codellama

# Preview without committing
commitcraft --dry-run

# See what models you have
commitcraft --list-models
```

### Interactive Choices

After generating a message you can:

- **`y`** — Use the message and commit immediately
- **`e`** — Open your editor to tweak the message
- **`r`** — Regenerate a different message
- **`q`** — Quit without committing

## Commit Message Format

`commitcraft` follows the [Conventional Commits](https://www.conventionalcommits.org/) specification:

```
<type>: <short summary>

- <detail about change>
- <detail about change>
```

Types: `feat`, `fix`, `docs`, `style`, `refactor`, `test`, `chore`

## Why Ollama?

- ✅ **Completely free** — no API costs ever
- ✅ **Private** — your code never leaves your machine
- ✅ **Works offline** — no internet needed after setup
- ✅ **Multiple models** — pick the one that works best for you

## License

MIT — see [LICENSE](LICENSE)

## Contributing

Pull requests are welcome! Please open an issue first to discuss what you'd like to change.
