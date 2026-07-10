# KristaAI

A personal AI companion project exploring agentic tool-use, local inference, and language model training from scratch.

The project is split into three independent subsystems that can run together or on their own.

## 🧩 Subsystems

### 1. `agent-runtime` (TypeScript) — CLI agent
A REPL-based agent runtime, similar in spirit to modern agentic coding tools. The agent maintains a session, builds context on every turn (persona, working directory, git status, project files), and can call tools to act on the file system or shell.

- **Native + fallback tool calling** — uses OpenAI-style function calling when the model supports it, with a regex-based `<tool_call>` fallback for models that don't
- **Built-in tools:** bash execution, file read/write/edit, glob search, grep search
- **Permission system** — potentially destructive tools (bash, file write/edit) require explicit user confirmation before running
- **Mode detection** — automatically switches persona/tone based on keywords in the user's message (e.g. a focused "coding partner" mode vs. a casual conversational mode)
- **Session persistence** — conversations are saved to disk as JSON and can be resumed

### 2. `inference-server` (Python/FastAPI) — OpenAI-compatible inference server
A standalone HTTP server exposing `/v1/chat/completions`, decoupled from the agent runtime. Supports two backends:
- **HuggingFace backend** — runs any HF causal LM (defaults to a 1.5B Qwen2.5 variant)
- **MiniGPT backend** — a custom transformer built from scratch (see below), loaded from local checkpoints

### 3. `training` (Python) — training a language model from scratch
- **MiniGPT** — a small GPT-style transformer (causal self-attention + MLP, weight tying) implemented from scratch and pretrained on a Russian-language text corpus, with a custom-trained BPE tokenizer
- Cosine learning rate schedule with warmup, gradient accumulation, checkpointing every 100 steps
- An SFT (supervised fine-tuning) pipeline is scaffolded but not yet completed

## 🛠️ Tech stack

**TypeScript runtime:** OpenAI SDK, execa, fast-glob, tsx
**Python (inference + training):** PyTorch, Transformers, FastAPI, Pydantic, tokenizers/sentencepiece, HuggingFace Accelerate
**Model serving:** Ollama (local models)

## 🚀 Quick start

```bash
# agent-runtime (requires Ollama running locally)
cd agent-runtime
npm install
npm run dev

# inference-server
cd inference-server
pip install -r ../requirements.txt
uvicorn app.main:app --reload

# training
cd training/pretrain
python train.py
```

## 📌 Current status

This is an active, evolving personal project. Known limitations:
- The current small local model (3B) sometimes produces incoherent Russian output — a larger model is recommended for better results
- The SFT fine-tuning pipeline is scaffolded but not yet trained
- `inference-server` and `agent-runtime` are not yet connected — the agent currently talks to Ollama directly

## 💡 Why this project

Built to explore how agentic systems like modern AI coding assistants work under the hood — context building, tool-calling protocols, permission handling — and to get hands-on experience with the full ML stack, from training a tokenizer and a transformer from scratch to serving it behind an OpenAI-compatible API.