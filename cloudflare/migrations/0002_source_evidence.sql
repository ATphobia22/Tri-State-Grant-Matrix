-- 0002_source_evidence.sql — Grant Matrix connector architecture (v2.3.0)
--
-- SourceEvidence rows written by the no-auth connectors
-- (Grants.gov search2, OpenFEMA) from POST /v1/sync/{source_id} and
-- the 6-hour cron refresh in cloudflare/src/connectors.mjs.
--
-- A row is an OBSERVATION that a source published something at
-- verified_at. It is never an eligibility determination:
-- eligibility_verified stays false in every API payload, and no
-- column here asserts eligibility, awards, or applicant fit.
--
-- Safe / idempotent: CREATE ... IF NOT EXISTS only. No DROP, no
-- ALTER, no data rewrite. Re-applying this migration is a no-op.
-- Evidence ids are deterministic (source + jurisdiction + day +
-- payload hash), and the Worker upserts with INSERT OR REPLACE, so
-- re-running a sync the same day updates rows instead of duplicating
-- them; a later day adds a fresh observation row.

CREATE TABLE IF NOT EXISTS source_evidence (
  id                TEXT PRIMARY KEY,
  source_id         TEXT NOT NULL,
  jurisdiction_code TEXT,
  source_url        TEXT,
  verified_at       TEXT NOT NULL,
  notes             TEXT,
  evidence_label    TEXT NOT NULL DEFAULT 'OBSERVED'
                    CHECK (evidence_label IN ('OBSERVED', 'DERIVED', 'SCENARIO', 'UNAVAILABLE')),
  payload_json      TEXT
);

-- Freshness / stampede-guard lookups: latest evidence per source,
-- and per jurisdiction for USA aggregation follow-ups.
CREATE INDEX IF NOT EXISTS idx_source_evidence_source_verified
  ON source_evidence (source_id, verified_at DESC);

CREATE INDEX IF NOT EXISTS idx_source_evidence_jurisdiction_verified
  ON source_evidence (jurisdiction_code, verified_at DESC);
