# TLS & Licensing — Enterprise/Home-Tier Guidance

Research consolidated 2026-12-25. Bottom line: **no paid TLS certificates
are needed** for this platform at any tier, and no component requires a
proprietary license. The application is GPL-3.0; see
[THIRD_PARTY.md](../../THIRD_PARTY.md) for the full attribution record.

## Public tier (live today): Cloudflare Pages + Workers

- **TLS is free and automatic.** Cloudflare Universal SSL issues and
  renews certificates for proxied hostnames, including the
  `*.pages.dev` / `*.workers.dev` addresses in use today. There is no
  certificate to buy, install, or renew by hand.
- **Custom domain:** when a custom domain is attached, keep the zone on
  Cloudflare DNS, enable **Always Use HTTPS**, set the SSL/TLS encryption
  mode to **Full (Strict)** once the origin presents a valid certificate,
  and turn on **HSTS** (start with a short max-age, then raise it;
  `includeSubDomains`/`preload` only after every subdomain is confirmed
  HTTPS-ready — preload is effectively irreversible).
- Security response headers for the static site live in `site/_headers`
  (CSP, frame protection, referrer/permissions policy, cache rules).
  HSTS is a zone setting on Cloudflare rather than a `_headers` entry, so
  it applies uniformly, including to redirects.

## Home/self-hosted tier: Caddy + Let's Encrypt

- **Caddy** (Apache-2.0) obtains and renews Let's Encrypt certificates
  automatically (ACME) and redirects HTTP→HTTPS by default. It is the
  recommended home-tier reverse proxy in front of the FastAPI/PostGIS
  stack; no certificate purchase or manual renewal step exists.
- **Shortening certificate lifetimes make automation mandatory, not
  optional.** CA/Browser Forum schedule: maximum TLS certificate validity
  drops to **64 days in February 2027** and **45 days in February 2028**
  (from 398 days). Any manual or calendar-based renewal process will
  fail under those lifetimes; ACME auto-renewal (Caddy, certbot timers,
  or Cloudflare) is a hard requirement for every tier.
- Requirements for home-tier ACME: a public DNS name pointing at the host
  (or DNS-01 challenge via the DNS provider's API), ports 80/443
  reachable for HTTP-01/TLS-ALPN-01, and monitoring that alerts if a
  renewal has not succeeded well before expiry.
- Keep the origin reachable only through the proxy where possible; if
  Cloudflare fronts a home origin, use Full (Strict) with a Cloudflare
  Origin CA certificate (free, long-lived, trusted only by Cloudflare)
  or a publicly trusted ACME certificate on the origin.

## Certificate-authority notes (2026-12-25 research)

- **Let's Encrypt** — free, automated, wildcard-capable (DNS-01). Default
  choice for the home tier via Caddy.
- **ZeroSSL — correction to earlier assumptions:** the free tier is
  capped at **3 certificates** and **does not include wildcards**
  (wildcard/multi-domain are paid features; free-plan terms tighten
  further in **January 2027**). Do not design around ZeroSSL free as an
  unlimited or wildcard source.
- **Google Trust Services** — free ACME issuance (public CA) is a viable
  fallback/second CA if Let's Encrypt rate limits or an outage ever
  block renewal; Caddy can be configured with a fallback CA.
- **No paid certificates needed.** DV (domain-validated) certificates
  from free ACME CAs provide the same browser-trusted encryption as paid
  DV; OV/EV paid certificates add organization vetting, not stronger
  TLS, and are not required for this public-information platform.

## Licensing posture (summary)

- **Application: GPL-3.0.** Anyone may run, study, share, and modify it;
  distributed derivatives must remain GPL-3.0 with source available.
- **Permissive components** (FastAPI MIT, Starlette/Uvicorn/MapLibre
  BSD-3, Caddy Apache-2.0, PostgreSQL License) keep their notices; they
  impose no fee and no lock-in.
- **Copyleft components** (PostGIS GPL-2.0-or-later, psycopg
  LGPL-3.0-or-later) are used unmodified as separate server/library
  components; their terms are honored by keeping them replaceable and
  shipping their license texts — see THIRD_PARTY.md.
- **Data:** federal sources (Grants.gov, Census, FEMA) are public
  domain with citation duties; OpenStreetMap data, if the map tier
  ships, is ODbL — visible "© OpenStreetMap contributors" attribution
  and share-alike for derived databases.
- **Zero lock-in rule:** every tier must be rebuildable from this repo
  plus free/open components. A proposed dependency that needs a paid
  license, a paid certificate, or a proprietary service to function
  needs an explicit owner decision recorded in THIRD_PARTY.md before it
  lands.
