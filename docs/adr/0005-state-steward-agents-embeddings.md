# ADR 0005 — Per-state steward agents + embeddings search

Status: accepted, Phase 1 shipped 2026-12-25. Detail: docs/enterprise/STATE-AGENTS.md.

Decision: one steward agent per jurisdiction (52 + federal) as registry data
(`data/registry/agents/`), executed by a rotation loop in GitHub Actions;
semantic search via per-state index shards (TF-IDF baseline, MiniLM embeddings
path), client-side cosine. Cloudflare Durable Objects/Agents SDK/Vectorize
researched and deferred: free-tier walls (5 crons/account, 10 ms CPU,
50 subrequests, 3k Workflow steps/day) make Actions the honest zero-dollar
runtime today; Workers AI embeddings (10k Neurons/day) and Vectorize
(5M stored dims) fit a later phase with ≤512d vectors, one index,
52 namespaces.

Consequences: timestamps/evidence/review queues per state; auto-fix limited
to evidenced safe canonical redirect proposals; human authority final;
eligibility/deadline facts never auto-changed.
