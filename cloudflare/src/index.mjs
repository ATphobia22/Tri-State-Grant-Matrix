// Cloudflare Workers + D1 entry point — Tri-State Grant Matrix API v2.
// The static GitHub Pages catalog is the authoritative curated seed;
// this Worker serves a seeded D1 copy plus published audit/discovery
// snapshots. No private drafts, no eligibility determinations.
import catalog from "../../site/data/catalog.json" with { type: "json" };
import archive from "../../site/data/public-record-sources.json" with { type: "json" };
import { createHandler } from "./handler.mjs";

const handler = createHandler({ catalog, archive });

export default {
  fetch(request, env, ctx) {
    return handler.fetch(request, env, ctx);
  },
  scheduled(controller, env, ctx) {
    return handler.scheduled(controller, env, ctx);
  },
};
