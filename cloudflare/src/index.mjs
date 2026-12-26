// Cloudflare Workers + D1 entry point — i-CARE GODFirst Edition API v2.4.0.
// The static GitHub Pages catalog is the authoritative curated seed;
// this Worker serves a seeded D1 copy plus published audit/discovery
// snapshots. No private drafts, no eligibility determinations.
import catalog from "../../site/data/catalog.json" with { type: "json" };
import jurisdictions from "../../site/data/jurisdictions.json" with { type: "json" };
import archive from "../../site/data/public-record-sources.json" with { type: "json" };
import { createHandler, importPublishedAudits } from "./handler.mjs";

const handler = createHandler({ catalog, archive, jurisdictions });

// Back-compat exports for the existing test suite (tests/api.test.mjs),
// which imports { handle, importPublishedAudits } from this module.
export const handle = (request, env, ctx) => handler.fetch(request, env, ctx);
export { importPublishedAudits };

export default {
  fetch(request, env, ctx) {
    return handler.fetch(request, env, ctx);
  },
  scheduled(controller, env, ctx) {
    return handler.scheduled(controller, env, ctx);
  },
};
