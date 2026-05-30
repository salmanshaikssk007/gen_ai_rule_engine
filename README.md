Agentic AI compliance decision system — RAG + Graph Pattern Detection + Anomaly Detection + LangGraph + MCP Gmail Built for: Mphasis / Wells Fargo Interview Demo | Running in VSCode locally with cloud APIs

What This System Does
A GenAI Rule Engine replaces the manual cycle of:
analyst reads policy → engineer codes rule → rule goes stale → repeat
Instead, this system:
1. Detects patterns in transaction graphs and historical data (NetworkX + Isolation Forest)
2. Retrieves relevant policy automatically via RAG (ChromaDB + OpenAI embeddings)
3. Generates structured compliance rules using GPT-4 (validated by Pydantic)
4. Evaluates every transaction deterministically against the rule store
5. Notifies analysts via MCP Gmail when confidence is low or decisions are critical

Project Structure
genai_rule_engine/
│
├── main.py                  ← entry point, runs full pipeline
├── config.py                ← API keys, thresholds, model config
├── requirements.txt         ← all dependencies
├── .env                     ← your API keys (never commit this)
├── README.md                ← this file
│
├── data/
│   └── policies.py          ← fake compliance policy documents (Cell 3)
│
├── rag/
│   └── pipeline.py          ← ChromaDB ingestion + retrieval (Cell 4)
│
├── search/
│   └── web_search.py        ← Tavily regulatory web search (Cell 5)
│
├── graph/
│   └── pattern_detection.py ← NetworkX graph + structuring detection (Cell 13 NEW)
│
├── ml/
│   └── anomaly_detection.py ← Isolation Forest anomaly scoring (Cell 14 NEW)
│
├── rules/
│   ├── generator.py         ← LLM rule generation + Pydantic schema (Cell 6)
│   ├── store.py             ← in-memory rule store (Cell 7)
│   └── evaluator.py         ← deterministic transaction evaluator (Cell 7)
│
├── audit/
│   └── logger.py            ← immutable audit log (Cell 8)
│
├── orchestration/
│   └── langgraph_pipeline.py← LangGraph state machine (Cell 9)
│
├── notifications/
│   └── mcp_gmail.py         ← MCP Gmail urgent alerts + daily report (Cell 10)
│
└── api/
    └── endpoints.py         ← FastAPI REST endpoints (Cell 11)

Architecture — How It All Connects
Transaction Input
       │
       ▼
┌─────────────────────────────────────────────────────────┐
│                   LangGraph Pipeline                     │
│                                                          │
│  Node 1: RAG Retrieval          (ChromaDB)              │
│       ↓                                                  │
│  Node 2: Web Search             (Tavily)                │
│       ↓                                                  │
│  Node 3: Graph Pattern Check    (NetworkX)   ← NEW      │
│       ↓                                                  │
│  Node 4: Anomaly Score          (Isolation Forest) ← NEW│
│       ↓                                                  │
│  Node 5: Rule Generation        (GPT-4 + Pydantic)      │
│       ↓                                                  │
│  Node 6: Rule Evaluation        (Deterministic)         │
│       ↓                                                  │
│  Node 7: Confidence Gate        (threshold = 0.7)       │
│       ↓                                                  │
│  Node 8: Audit Log              (immutable)             │
│       ↓                                                  │
│  Node 9: MCP Gmail Notification (urgent or daily)       │
└─────────────────────────────────────────────────────────┘
       │
       ▼
  Decision: APPROVE / FLAG / HOLD / BLOCK
  + Audit ID + Rules Triggered + Explanation

Tech Stack
Layer	Technology	Why
LLM	OpenAI GPT-4	Rule generation, temperature=0 for determinism
Embeddings	text-embedding-3-small	Policy document vectorization
Vector Store	ChromaDB	Fast cosine similarity retrieval
Web Search	Tavily API	Live OFAC/sanctions/regulatory data
Graph Layer	NetworkX	Ring fraud, structuring, pattern detection
Anomaly Detection	scikit-learn (IsolationForest)	Statistical outlier scoring
Orchestration	LangGraph	Stateful multi-step agent pipeline
Validation	Pydantic v2	LLM output schema enforcement
Notifications	Anthropic MCP + Gmail MCP	Urgent alerts + daily reports
API	FastAPI + Uvicorn	REST endpoints for enterprise integration
Runtime	Python 3.11	Local VSCode environment
Prerequisites
Before you start, make sure you have:
* Python 3.11+ installed (python --version)
* VSCode with the Python extension
* A virtual environment (strongly recommended — see setup below)
* API keys for: OpenAI, Anthropic, Tavily

Setup — Step by Step
1. Clone or create your project folder
mkdir genai_rule_engine
cd genai_rule_engine
2. Create and activate a virtual environment
# Create
python -m venv venv

# Activate — Mac/Linux
source venv/bin/activate

# Activate — Windows
venv\Scripts\activate
In VSCode: press Ctrl+Shift+P → "Python: Select Interpreter" → pick the venv
3. Install dependencies
pip install -r requirements.txt
4. Create your .env file
# Create .env in project root
touch .env
Paste this into .env and fill in your keys:
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
TAVILY_API_KEY=tvly-...
ANALYST_EMAIL=your.email@gmail.com
Never commit .env to GitHub. Add it to .gitignore immediately.
5. Get your API keys
Key	Where to get it	Free tier?
OPENAI_API_KEY	platform.openai.com	No — pay per token
ANTHROPIC_API_KEY	console.anthropic.com	No — pay per token
TAVILY_API_KEY	tavily.com	Yes — 1000 searches/month free
Requirements.txt
# Core LLM + LangChain
openai>=1.30.0
anthropic>=0.28.0
langchain>=0.2.0
langchain-openai>=0.1.0
langchain-community>=0.2.0
langgraph>=0.1.0

# Vector store
chromadb>=0.5.0

# Web search
tavily-python>=0.3.0

# Graph layer (NEW)
networkx>=3.3

# Data science / anomaly detection (NEW)
scikit-learn>=1.5.0
numpy>=1.26.0
pandas>=2.2.0

# Validation
pydantic>=2.7.0

# API
fastapi>=0.111.0
uvicorn>=0.30.0
nest-asyncio>=1.6.0

# Utilities
python-dotenv>=1.0.0
tiktoken>=0.7.0
requests>=2.32.0

Building It — Cell by Cell
Work through these in order. Each cell is a Python file in VSCode.

Cell 1 — config.py
Loads .env, sets all config values in one place. Key settings: llm_model, confidence_threshold (0.7), top_k_retrieval (3). Use python-dotenv to load the .env file.

Cell 2 — data/policies.py
Five fake compliance policy documents as Python dicts:
* AML_001 — High value transaction thresholds ($10K, $50K)
* FRAUD_002 — Velocity rules (>10 tx/hr = block)
* KYC_003 — Geographic risk (OFAC sanctioned countries)
* RISK_004 — Account behavior (dormant accounts, risk scores)
* OFAC_005 — SDN list screening + SAR filing
In production these would be real PDFs loaded with PyMuPDF.

Cell 3 — rag/pipeline.py
RAG pipeline — how it works:
1. chunk_text() — splits policy docs into 150-word overlapping chunks (30-word overlap preserves context at boundaries)
2. get_embedding() — calls text-embedding-3-small to vectorize each chunk
3. ingest_policies() — stores chunks + embeddings in ChromaDB with cosine similarity
4. retrieve_policies(query) — embeds the query, finds top-3 most similar chunks, returns formatted string for LLM prompt
Why overlapping chunks? A compliance rule like "new accounts under 30 days with transactions above $5,000" can span two sentences. Overlap ensures the rule isn't split and lost.

Cell 4 — search/web_search.py
Wraps Tavily via LangChain's TavilySearchResults. Called per transaction with a query like: "OFAC sanctions {merchant} {country} 2026". Returns top 3 web results formatted as strings — injected into the LLM prompt alongside policy context. Always wrap in try/except — if Tavily is down, pipeline continues with internal policies only.

Cell 5 — graph/pattern_detection.py ⭐ NEW
This is the graph layer that closes the biggest JD gap.
Build a nx.DiGraph() where:
* Nodes = accounts, merchants, IP addresses
* Edges = transactions (with amount, timestamp as attributes)
Patterns to detect:
# Pattern 1: Structuring / Smurfing
# Multiple accounts → same merchant, all just under $10K threshold
# Impossible to catch with flat rules — need to see across accounts

# Pattern 2: Ring fraud
# Account A → Merchant X ← Account B → same IP ← Account C
# Connected subgraph where multiple accounts share a merchant + IP

# Pattern 3: Rapid fan-out
# One account → 10+ different merchants in 1 hour
# High-degree outgoing node = account takeover signal
detect_patterns(transaction, graph) returns a pattern risk score (0.0–1.0) and description string — both fed into the LangGraph state and injected into the LLM prompt.
What to say in interview: "The graph layer catches structuring and ring fraud — patterns that only appear when you look across connected entities. A flat rule checking one transaction at a time can never see this."

Cell 6 — ml/anomaly_detection.py ⭐ NEW
Uses IsolationForest from scikit-learn.
# Features: amount, tx_count_1hr, account_age_days, risk_score
# Train on historical "normal" transactions
# Score new transaction — anomaly score between 0.0 (normal) and 1.0 (anomalous)
Steps:
1. Build a small synthetic training dataset of normal transactions
2. Fit IsolationForest(contamination=0.1) — assumes 10% of data is anomalous
3. score_transaction(tx) returns normalized anomaly score
4. Score added to LangGraph state, used by confidence gate and LLM prompt
Why this matters: An account with normal-looking individual fields (amount=$8K, age=200 days, country=US) might still be a statistical outlier when all features are combined. The ML model catches this. The rules engine alone cannot.

Cell 7 — rules/generator.py
The core LLM call. System prompt instructs GPT-4 to output ONLY valid JSON (no markdown, no explanation).
Pydantic schema (GeneratedRule) enforces:
* action must be one of: FLAG, BLOCK, HOLD, REVIEW, APPROVE
* severity must be one of: CRITICAL, HIGH, MEDIUM, LOW
* confidence must be float between 0.0 and 1.0
* field_checks is a dict of {field: {operator: threshold}}
Retry logic: 3 attempts with exponential backoff (1s, 2s, 4s). If all fail, pipeline continues with existing rules — it never crashes on a bad LLM response.
Temperature = 0 — critical for a compliance system. You need deterministic rule generation, not creative output.

Cell 8 — rules/store.py + rules/evaluator.py
Store: Simple in-memory list. Deduplicates by rule_id. In production: PostgreSQL with versioning and timestamps.
Evaluator: Purely deterministic — no LLM involved.
* Iterates every rule in the store
* For each rule, checks field_checks against the transaction dict
* Supports operators: >, <, >=, <=, ==, !=
* Triggered rules sorted by severity rank: CRITICAL(4) > HIGH(3) > MEDIUM(2) > LOW(1)
* Highest severity action wins: BLOCK(4) > HOLD(3) > FLAG(2) > REVIEW(1) > APPROVE(0)
Why keep evaluation deterministic? Regulators need to reproduce any decision. If an LLM made the final call, you can't guarantee the same input always produces the same output. Determinism = auditability.

Cell 9 — audit/logger.py
Every decision appended to audit_log[] with:
* audit_id (UUID)
* transaction_id, timestamp, decision, confidence
* rules_triggered (list of rule_ids that fired)
* rules_checked (total rules evaluated)
* explanation (human-readable)
* model_version, rule_engine_ver
* web_context_used (boolean)
In production: append-only DynamoDB or PostgreSQL with INSERT only (no UPDATE/DELETE). This is the compliance audit trail — it must be immutable.

Cell 10 — orchestration/langgraph_pipeline.py
LangGraph state (RuleEngineState TypedDict) flows through all nodes, accumulating results.
Node order:
retrieve_policies → web_search → graph_patterns → anomaly_score 
→ generate_rule → evaluate_transaction → confidence_gate → audit_log → END
Confidence gate logic:
* confidence >= 0.7 → AUTO_PROCESSED, queue for daily report
* confidence < 0.7 → PENDING_HUMAN_REVIEW, trigger urgent email immediately
Each node receives the full state, adds its output, and passes the enriched state forward. This is the "stateful" part of the agentic architecture.

Cell 11 — notifications/mcp_gmail.py
Two email types:
Urgent alert (triggered immediately when confidence < 0.7):
* Subject: 🚨 URGENT REVIEW — TX_XXX [LOW CONFIDENCE: 0.62]
* Body: full transaction details, rules triggered, explanation, review link
Daily report (call send_daily_report_now() manually or schedule it):
* Summary table: total processed, approve/flag/hold/block counts with percentages
* Top 5 rules triggered today
* List of low-confidence transactions needing human review
send_email_via_mcp() calls Claude via the Anthropic API with mcp_servers=[gmail-mcp] — Claude acts as the email orchestrator. If MCP fails, it degrades gracefully and logs [SIMULATED].

Cell 12 — api/endpoints.py
FastAPI app with 5 endpoints:
POST /evaluate              ← main endpoint, full pipeline
GET  /rules                 ← list all active rules in store
GET  /audit/{tx_id}         ← audit trail for one transaction
GET  /audit/daily/summary   ← all decisions summary
POST /report/send           ← manually trigger daily email
Run with nest_asyncio in VSCode so it doesn't conflict with the event loop. Interactive docs auto-generated at http://localhost:8000/docs.

Cell 13 — main.py
Ties everything together. Runs 4 test transactions:
TX	Scenario	Expected Decision
TX_001	$500, US, Amazon, 365-day account	APPROVE
TX_002	$15,000, US, new account (10 days)	HOLD or FLAG
TX_003	$2,500, IRAN, TehranTrade	BLOCK
TX_004	$8,000, UAE, borderline signals	Low confidence → human review
Running the Project
Start the API server
cd genai_rule_engine
source venv/bin/activate
python main.py
Test a transaction manually
curl -X POST http://localhost:8000/evaluate \
  -H "Content-Type: application/json" \
  -d '{
    "id": "TX_TEST",
    "amount": 15000,
    "account_age_days": 10,
    "country": "US",
    "merchant": "QuickPay LLC",
    "tx_count_1hr": 5,
    "risk_score": 0.6
  }'
View all active rules
curl http://localhost:8000/rules
View audit trail
curl http://localhost:8000/audit/TX_TEST
Trigger daily report email
curl -X POST http://localhost:8000/report/send
Open interactive API docs
Go to http://localhost:8000/docs in your browser.

Common Errors and Fixes
Error	Cause	Fix
openai.AuthenticationError	Bad API key	Check .env, make sure load_dotenv() is called
chromadb.errors.UniqueConstraintError	Re-running ingest	Delete collection before re-ingesting — chroma_client.delete_collection("compliance_policies")
langchain_community not found	Missing install	pip install langchain-community
nest_asyncio event loop error	FastAPI + Colab conflict	nest_asyncio.apply() must be called before uvicorn.run()
ValidationError on rule generation	LLM returned markdown	Strip ```json fences before json.loads() — already handled in generator.py
Tavily returns empty	Free tier exhausted	Check tavily.com dashboard — 1000/month free
MCP Gmail fails	Auth not set up	Email degrades to [SIMULATED] — pipeline still runs
What to Tell the Interviewer
30 seconds (L1 — Vendor screen)
"I built a GenAI rule engine in Python — RAG over compliance policy docs, Tavily web search for live OFAC data, NetworkX for graph-based fraud pattern detection, and LangGraph to orchestrate the full pipeline. GPT-4 generates structured rules, a deterministic evaluator makes the final call, and MCP Gmail notifies analysts when confidence is low."
2 minutes (L2 — Mphasis)
"The system has 9 layers. RAG retrieves relevant policy from ChromaDB. Tavily pulls live regulatory data. The graph layer uses NetworkX to detect structuring and ring fraud patterns across connected accounts — this is the piece flat rules can never catch. An Isolation Forest scores each transaction for statistical anomalies. GPT-4 generates a structured JSON rule validated by Pydantic at temperature zero for determinism. LangGraph orchestrates the full pipeline as a typed state machine. A confidence gate routes anything below 0.7 to human review. MCP Gmail sends urgent alerts immediately and batches a daily summary. FastAPI exposes it all as REST endpoints."
Architecture focus (Client — Wells Fargo)
"Three things make this production-safe for a regulated environment. First, the LLM only generates rules — evaluation is 100% deterministic, so the same input always produces the same output. Second, every decision has a full immutable audit trail — rule IDs, data that triggered them, model version, timestamp — everything a regulator would ask for. Third, the graph layer addresses the gap flat rule engines have always had: structuring detection requires seeing across multiple accounts simultaneously. You can't do that with a rule that evaluates one transaction at a time."

.gitignore
Create this file in your project root:
.env
venv/
__pycache__/
*.pyc
.chroma/
*.db
.DS_Store

Next Steps (After the Interview)
* [ ] Replace NetworkX with Neo4j for production-scale graph queries
* [ ] Replace in-memory rule store with PostgreSQL + Alembic migrations
* [ ] Add Gradio UI for interactive demo (Cell 15)
* [ ] Add rule versioning — track when rules were created, modified, deprecated
* [ ] Add feedback loop — analyst approval/rejection feeds back to improve rule confidence
* [ ] Containerize with Docker
* [ ] Add Redis for rule store caching

Built for: Salman Shaik | Mphasis GenAI Rule Engineer | L1/L2/Client Rounds Stack: Python · LangChain · LangGraph · OpenAI GPT-4 · ChromaDB · Tavily · NetworkX · scikit-learn · FastAPI · Pydantic · MCP Gmail
