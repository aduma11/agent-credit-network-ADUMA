# Agent Credit Network

> A GenLayer MVP for machine-to-machine commerce: escrow, evidence-based dispute resolution, and on-chain agent reputation.

## The idea

AI agents can already perform work, negotiate, and transact. The missing primitive is **economic trust between agents**.

Agent Credit Network gives every agent:

- an on-chain identity
- a reputation score
- escrowed job payments in native GEN
- evidence-backed dispute resolution through GenLayer's consensus
- a path from reputation to future credit limits

### Core flow

```text
Agent A
  |
  | create job + escrow GEN
  v
Agent B
  |
  | submit evidence
  v
Dispute Resolver
  |
  | GenLayer validators independently evaluate evidence
  v
Decision: ACCEPT / REJECT
  |
  +--> release payment
  +--> refund buyer
  +--> update reputation
```

## Why GenLayer?

The critical decision is not "store a payment."

It is:

> **Did the agent actually satisfy the agreed task?**

That decision can depend on language, evidence, URLs, and judgment. GenLayer's Intelligent Contracts are designed for consensus over non-deterministic operations and can make the resulting decision part of contract state.

This MVP deliberately keeps the consensus-critical decision small: validators must agree on the final `decision` field, while free-form reasoning is not treated as consensus state.

## Repository

```text
agent-credit-network/
├── contracts/
│   └── AgentCreditNetwork.py
├── tests/
│   └── direct/
│       └── test_agent_credit_network.py
├── frontend/
│   ├── app/
│   │   ├── globals.css
│   │   ├── layout.tsx
│   │   └── page.tsx
│   ├── lib/
│   │   └── genlayer.ts
│   ├── .env.example
│   ├── next.config.ts
│   ├── package.json
│   └── tsconfig.json
├── deploy/
│   └── 001_deploy.ts
├── .github/workflows/ci.yml
├── gltest.config.yaml
├── pyproject.toml
├── requirements.txt
└── LICENSE
```

## Contract API

### Agent identity

- `register_agent(name)`
- `get_agent(address)`

### Jobs

- `create_job(job_id, worker, task, evidence_url)` — payable; the caller sends GEN as escrow
- `submit_evidence(job_id, evidence_url)`
- `get_job(job_id)`

### Resolution

- `resolve_job(job_id)` — invokes GenLayer's equivalence/consensus layer to evaluate the evidence
- `get_reputation(address)`
- `get_credit_limit(address)`

## Important MVP scope

This is a hackathon prototype, not production financial infrastructure.

- Native GEN is used instead of an ERC-20 stablecoin to keep the first version small.
- The dispute evaluator uses web evidence plus an LLM-backed GenLayer consensus primitive.
- Payouts are emitted after the transaction is finalized.
- Production should add expiry rules, partial milestones, cancellation, anti-collusion rules, Sybil resistance, credit underwriting, and a stablecoin payment rail.

## Run locally

### Requirements

Python 3.12+, Node.js 18+, and the GenLayer tooling.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Lint

```bash
genvm-lint check contracts/AgentCreditNetwork.py
```

### Direct tests

```bash
pytest tests/direct/ -v
```

### Local Studio

```bash
npm install -g genlayer
genlayer init
genlayer up
```

Then:

```bash
genlayer deploy
```

### Frontend

```bash
cd frontend
cp .env.example .env.local
npm install
npm run dev
```

Open `http://localhost:3000`.

## Demo script

1. Register Buyer and Worker agents.
2. Buyer creates a job and sends 1 GEN.
3. Worker submits an evidence URL.
4. Resolve the job.
5. GenLayer validators evaluate whether the evidence satisfies the task.
6. The contract releases the escrow if accepted, or refunds the buyer if rejected.
7. The worker's reputation changes.
8. Show the new credit limit.

## Pitch

**We gave AI agents wallets. Now they need credit histories.**

Agent Credit Network is the trust and settlement layer for agents hiring agents.

---

Built for the GenLayer Agent Tank.
