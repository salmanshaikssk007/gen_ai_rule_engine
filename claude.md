# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

This project uses `uv` for dependency management.

```bash
uv sync                        # install all dependencies
uv run python main.py          # run the pipeline
uv run uvicorn api.endpoints:app --reload  # start FastAPI server (http://localhost:8000)
uv run pytest                  # run all tests
uv run pytest tests/test_foo.py::test_bar  # run a single test
uv run ruff check .            # lint
uv run ruff format .           # format
```

## Architecture

The system is a multi-stage compliance decision pipeline. Each stage enriches a shared LangGraph state dict (`RuleEngineState`) and passes it to the next node.

**Pipeline node order** (`orchestration/langgraph_pipeline.py`):
1. `retrieve_policies` — ChromaDB vector search over ingested compliance policy chunks (`rag/pipeline.py`)
2. `web_search` — Tavily search for live OFAC/sanctions data (`search/web_search.py`)
3. `graph_patterns` — NetworkX DiGraph detects structuring, ring fraud, and fan-out across connected accounts/merchants/IPs (`graph/pattern_detection.py`)
4. `anomaly_score` — scikit-learn IsolationForest scores the transaction against a baseline of normal transactions (`ml/anomaly_detection.py`)
5. `generate_rule` — Claude at temperature=0 generates a Pydantic-validated `GeneratedRule` JSON object (`rules/generator.py`)
6. `evaluate_transaction` — deterministic evaluation: iterates every rule in the in-memory store, applies `field_checks` operators, highest-severity action wins (`rules/evaluator.py`)
7. `confidence_gate` — routes `confidence >= 0.7` to auto-process; below 0.7 triggers an immediate MCP Gmail urgent alert
8. `audit_log` — appends an immutable record with UUID, rules triggered, model version, and explanation (`audit/logger.py`)
9. MCP Gmail notification — urgent alert or batched daily report (`notifications/mcp_gmail.py`)

**Key design constraint**: The LLM only _generates_ rules; the final APPROVE/FLAG/HOLD/BLOCK decision is always made by the deterministic evaluator. This ensures regulators can reproduce any decision.

## Configuration (`config.py`)

`ModelRegistry.get_model(task, env)` returns a LangChain `ChatAnthropic` instance. Task types are `"extraction"` (Haiku, temperature 0.2) and `"reasoning"` (Sonnet, temperature 0.7). The registry reads `ANTHROPIC_API_KEY` from `.env`.

> Note: the README describes OpenAI GPT-4 as the LLM, but `config.py` is wired to Anthropic Claude models. Treat the code as authoritative.

## Required `.env` keys

```
ANTHROPIC_API_KEY=...
TAVI_API_KEY=...       
ANALYST_EMAIL=...       # recipient for MCP Gmail alerts
```

## Current state

Most module directories (`rag/`, `rules/`, `graph/`, `ml/`, `audit/`, `orchestration/`, `notifications/`, `api/`, `data/`) do not exist yet — `main.py` is a stub. The README is the canonical spec for what each module should do.
