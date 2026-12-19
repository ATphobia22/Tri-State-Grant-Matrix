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
