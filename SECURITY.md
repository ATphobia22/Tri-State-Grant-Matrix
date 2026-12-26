# Security Policy

Tri-State Grant Matrix is a public, read-only research tool. It holds no
user accounts and stores no private drafts server-side; pipeline records
stay in the visitor's browser.

## Reporting

If you find a security issue (for example a way to inject content into
the public page, or a credential accidentally committed to this repo),
please open a GitHub issue describing it without including any secret
value, or contact the repository owner through GitHub.

Never paste tokens, keys, or passwords into issues, pull requests, or
commits. If a credential is ever exposed here, it will be revoked and
rotated, not just deleted.

## Scope notes

- A funding-pathway listing is not an eligibility determination.
- Link reachability checks do not verify deadlines or eligibility.
- The awarding agency's notice controls.

## Worker credentials: federated bindings only

The Cloudflare Worker (`tri-state-grants-api`) currently holds zero
external credentials: it reads public snapshot files and uses only its
D1 binding. Keep it that way.

Standing rule for any future integration with an external provider
(AWS, GCP, Anthropic, OpenAI, or similar): use Cloudflare federated
credential bindings (beta, announced 2026-12-16:
https://developers.cloudflare.com/changelog/post/2026-12-16-federated-credential-bindings/).
Call the provider through the binding — `env.<BINDING>.fetch()` — so
no extractable token or API key ever exists in Worker code, Worker
secrets, or this repository. For providers without a native binding,
use the `oidc_tokens` gateway Worker pattern from the same
announcement (dedicated gateway Worker with `workers_dev = false`,
reached over a Service binding) rather than storing a long-lived key.

No GitHub token, Cloudflare API token, or provider API key belongs in
the Worker. If a proposed change needs one, it needs a redesign, not
a secret.

## Connector secrets: names only, never values

The registry-driven connector system (see `docs/enterprise/CONNECTORS.md`
and ADR 0004) connects to federal and state funding sources. Its secret
rules are structural, not advisory:

- **Manifests carry names only.** A source manifest under `data/registry/`
  may declare `env_key_name` — the *name* of an environment
  variable such as `FED_SAM_GOV_API_KEY` or `STATE_GA_DCA_API_KEY`. A secret
  *value* in a manifest, snapshot, evidence row, log, issue, or commit is a
  credential exposure: revoke and rotate it, do not just delete it.
- **`.env.example` is names with empty values.** Local `.env` files are
  gitignored and never committed. Production values live only in GitHub
  Actions secrets (Python connectors), Worker secrets (sync token only,
  below), or the owner's vault.
- **Never in browser JS.** No key, token, or credential ships to the
  browser in any form — not bundled, not fetched at runtime, not
  obfuscated. The browser reads public snapshots and public read-only
  routes only. A key that needs to be in the browser is a design error;
  move that connector to Actions Python.
- **Unset means unavailable, honestly.** A connector whose secret is unset
  (SAM.gov today) reports `UNAVAILABLE` / `not_connected`. There is no
  default key, shared key, or mock fallback.
- **Redact in evidence and logs.** Upstream URLs that carry keys as query
  parameters (SAM.gov's `api_key=` style) must never be logged or stored
  with the key present; evidence records status and error text with secrets
  stripped.

## Sync endpoint protection

`POST /api/sync/{source_id}` is the Worker's only write route. It triggers
a single source refresh and is admin-only:

- It requires the `SYNC_ADMIN_TOKEN` Worker secret, sent as
  `Authorization: Bearer <token>` and compared in constant time.
- **If the secret is unset, the route returns 503 `UNAVAILABLE`** — closed
  by default, with no fallback token. Setting it is the owner's step
  (`wrangler secret put SYNC_ADMIN_TOKEN`); rotating is the same command
  with a new value; deleting the secret disables sync entirely.
- The token never appears in this repository, in manifests, or in browser
  JS. Failed attempts return 401 without revealing whether the named
  source exists.
- All other connector routes (`/v1/usa/{state}/overview|opportunities|sources`
  and the `/api/...` alias) are public and read-only.

## Federated bindings and keyed connectors

The federated-bindings rule above applies unchanged to connectors: the
Worker calls external providers only through Cloudflare federated
credential bindings (or the `oidc_tokens` gateway pattern), never with a
stored provider API key. In practice this means:

- Worker JS connectors are limited to documented **no-auth** public APIs
  (Grants.gov search, OpenFEMA, USASpending, Census).
- **Keyed** source APIs (SAM.gov and any `STATE_<XX>_*` source) run as
  Python connectors in GitHub Actions, where their keys live as Actions
  secrets — outside the Worker, outside the browser, outside this repo.
- If a future source can only be reached with a key *and* only from the
  Worker, it needs a federated binding or a redesign — not a Worker secret
  holding a provider key. `SYNC_ADMIN_TOKEN` is the sole Worker secret in
  this design, and it authenticates the owner to this Worker; it is not a
  credential for any external provider.
