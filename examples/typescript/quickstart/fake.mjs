// Fake-mode quickstart — no E2B API key, no network, no cost.
//
// Run (from the repository root, after building the SDK):
//   cd sdks/typescript && npm install && npm run build && cd ../..
//   node examples/typescript/quickstart/fake.mjs
//
// In your own project the import is:  import { UEF } from "@uef/sdk";
import { UEF } from "../../../sdks/typescript/dist/index.js";

const uef = new UEF({ fake: "enforced" });
const report = await uef.run({ contracts: ["C01", "C03"] });

console.log("overall:", report.verdict);
for (const result of report.results) {
  console.log(`  ${result.contract_id} ${result.verdict} ${result.title}`);
}
