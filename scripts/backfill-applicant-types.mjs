// Backfill applicant_types / applicant_notes / applicant_types_reviewed
// into site/data/catalog.json from scripts/applicant-types-reviewed.json.
//
// Why a script instead of a rewritten catalog: the catalog is edited by
// other refreshes (deadlines), so this change must merge cleanly on top
// of whatever catalog is current at landing time. Idempotent: running
// it twice produces no further diff.
//
// Honesty rules enforced here:
//   * Only programs with a reviewed assignment get applicant_types.
//   * Every other program gets applicant_types: null ("not yet
//     reviewed") — types are never inferred from name/sector/scope.
//   * A reviewed assignment for a program id that is not in the catalog
//     is a hard error (typo / renamed program), never silently dropped.
//   * Values outside the controlled vocabulary are a hard error.
//
// Usage:
//   node scripts/backfill-applicant-types.mjs           # dry run + report
//   node scripts/backfill-applicant-types.mjs --write   # rewrite catalog.json
//   node scripts/backfill-applicant-types.mjs --check   # exit 1 if catalog
//                                                       # is not backfilled
import { readFileSync, writeFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { resolve, dirname } from "node:path";

export const APPLICANT_TYPES = [
  "county", "city", "town", "village", "township",
  "special_district", "nonprofit", "tribal", "state_agency",
  "individual", "business",
];

// Pure transform: returns { catalog, report } without touching disk.
// Throws on unknown program ids or out-of-vocabulary types.
export function backfillApplicantTypes(catalog, reviewedDoc) {
  const reviewed = reviewedDoc.reviewed || {};
  const ids = new Set(catalog.programs.map((p) => p.id));
  for (const [id, entry] of Object.entries(reviewed)) {
    if (!ids.has(id)) throw Error("Reviewed applicant types for unknown program: " + id);
    if (!Array.isArray(entry.applicant_types) || !entry.applicant_types.length) {
      throw Error(id + ": applicant_types must be a non-empty array");
    }
    for (const t of entry.applicant_types) {
      if (!APPLICANT_TYPES.includes(t)) throw Error(id + ": applicant type outside vocabulary: " + t);
    }
    if (!entry.applicant_types_reviewed) throw Error(id + ": missing applicant_types_reviewed date");
  }
  const report = { reviewed: 0, unreviewed: 0, deadlineReviewed: 0, deadlineUnreviewed: [] };
  const programs = catalog.programs.map((p) => {
    const entry = reviewed[p.id];
    // Rebuild in a stable key order so re-runs are byte-identical:
    // existing keys keep their order, the three new keys go last.
    const { applicant_types, applicant_notes, applicant_types_reviewed, ...rest } = p;
    if (entry) {
      report.reviewed++;
      if (p.deadline) report.deadlineReviewed++;
      return {
        ...rest,
        applicant_types: [...entry.applicant_types],
        applicant_notes: entry.applicant_notes || null,
        applicant_types_reviewed: entry.applicant_types_reviewed,
      };
    }
    report.unreviewed++;
    if (p.deadline) report.deadlineUnreviewed.push(p.id);
    return {
      ...rest,
      applicant_types: null,
      applicant_notes: null,
      applicant_types_reviewed: null,
    };
  });
  return { catalog: { ...catalog, programs }, report };
}

function main(argv) {
  const root = resolve(dirname(fileURLToPath(import.meta.url)), "..");
  const catalogPath = resolve(root, "site/data/catalog.json");
  const catalog = JSON.parse(readFileSync(catalogPath, "utf8"));
  const reviewedDoc = JSON.parse(
    readFileSync(resolve(root, "scripts/applicant-types-reviewed.json"), "utf8"));
  const { catalog: next, report } = backfillApplicantTypes(catalog, reviewedDoc);
  const before = JSON.stringify(catalog, null, 2) + "\n";
  const after = JSON.stringify(next, null, 2) + "\n";
  console.log(
    `Applicant types: ${report.reviewed} reviewed, ${report.unreviewed} not yet reviewed (null). ` +
    `Deadline-bearing reviewed: ${report.deadlineReviewed}; ` +
    `deadline-bearing still unreviewed: ${report.deadlineUnreviewed.join(", ") || "none"}.`);
  if (argv.includes("--check")) {
    if (before !== after) {
      console.error("catalog.json is not backfilled; run with --write");
      process.exit(1);
    }
    console.log("catalog.json applicant_types backfill is current.");
    return;
  }
  if (!argv.includes("--write")) {
    console.log(before === after
      ? "Dry run: catalog.json already backfilled, no change."
      : "Dry run: catalog.json would change. Re-run with --write to apply.");
    return;
  }
  if (before !== after) writeFileSync(catalogPath, after, "utf8");
  console.log(before === after ? "No change needed." : "Wrote " + catalogPath);
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  main(process.argv.slice(2));
}
