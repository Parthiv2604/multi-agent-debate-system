# Delibera AI — Multi-Agent Debate System

**Delibera AI** is a Streamlit decision-support app where three specialized agents
(Pro, Con, Judge) deliberate a user question through a fixed seven-stage debate.

Academic project title: *Multi-Agent Debate System for Decision Support*.

> **Repository:** https://github.com/UjjwalThakur1825/multi-agent-debate-system  
> **Live app:** Deploy at [share.streamlit.io](https://share.streamlit.io/) using subdomain `delibera-ai`  
> (expected URL after deploy: https://delibera-ai.streamlit.app)

## Features
- Premium dark UI with Pro / Con / Judge visual identities
- Live SVG debate arena driven by real stage lifecycle events
- Progressive argument rendering (no fake token streaming)
- Arena View and Transcript View over the same results
- Decision Intelligence Report with Markdown + HTML download
- Session history (browser session only)
- Free-model-only OpenRouter usage with fallback
- Public-deployment session cooldown and per-session debate limits

## Architecture
| Agent | Role |
| --- | --- |
| **Pro** | Builds the case for the proposal |
| **Con** | Challenges risks and weak assumptions |
| **Judge** | Reads the full transcript and returns Pro, Con, or Close |

### Seven-stage workflow
1. Pro opening  
2. Con opening *(independent of Pro)*  
3. Con rebuttal *(sees Pro opening)*  
4. Pro rebuttal *(sees Con opening)*  
5. Pro closing  
6. Con closing  
7. Judge verdict *(full transcript)*

## Tech stack
- Python 3.9+
- Streamlit
- OpenRouter (`:free` models only)
- pytest

## Local setup
```bash
cd multi-agent-debate-system
python -m venv .venv

# Windows
.venv\Scripts\activate

# Linux / macOS
source .venv/bin/activate

pip install -r requirements.txt
copy .env.example .env   # or: cp .env.example .env
```

Edit `.env` and set:

```env
OPENROUTER_API_KEY=sk-or-v1-your-key-here
```

Run tests and the app:

```bash
python -m pytest -q
streamlit run app.py
```

Open http://localhost:8501

## Streamlit Community Cloud
1. Fork or use this public repository.
2. At https://share.streamlit.io/ → **New app**
3. Select owner **UjjwalThakur1825**, repo **multi-agent-debate-system**, branch **main**, main file **app.py**
4. Under **Advanced settings → Secrets**, add:

```toml
OPENROUTER_API_KEY = "sk-or-v1-your-key-here"
```

5. Deploy. Prefer a dedicated OpenRouter key with a low spending / usage limit.

See `.streamlit/secrets.toml.example`.

## Public usage notes
- Only OpenRouter free models are allowed by configuration.
- Input length is capped at 2,000 characters.
- Each browser session allows a limited number of deliberations with a short cooldown.
- Debate state is isolated per Streamlit session (not shared across users).
- OpenRouter daily free quotas still apply globally to the configured API key.

## AI-generated decision limitations
Outputs are produced by language models. They may contain errors, omit important
facts, or reflect incomplete context. This tool is **not** a substitute for
professional, legal, medical or financial advice. Verify critical claims yourself.

## Updating the deployed app
Push to `main` on this repository. Streamlit Community Cloud redeploys from GitHub
automatically (or use **Reboot** / **Rerun** in the Cloud dashboard if needed).

## Project layout
```
app.py              Streamlit UI
controller.py       Debate orchestration + lifecycle events
agents.py / prompts.py
llm_client.py       OpenRouter client + fallback
formatter.py        Verdict parsing + reports
config.py           Env + Streamlit secrets
usage_guard.py      Session usage limits
ui/                 Theme, arena SVG, components
tests/              Functional tests (mocked LLM)
```

No open-source license has been assigned yet.
