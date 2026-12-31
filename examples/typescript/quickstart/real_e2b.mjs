// Real E2B quickstart — needs E2B_API_KEY (creates real sandboxes; small cost).
//
//   cd sdks/typescript && npm install && npm run build && cd ../..
//   node examples/typescript/quickstart/real_e2b.mjs
//
// C05 is skipped here because it needs two controlled HTTPS echo endpoints.
import { UEF } from "../../../sdks/typescript/dist/index.js";

if (!process.env.E2B_API_KEY) {
  console.error("E2B_API_KEY is not set — this example needs a real key.");
  process.exit(1);
}

const uef = new UEF({ apiKey: process.env.E2B_API_KEY });
const report = await uef.run({ contracts: ["C01", "C02", "C03", "C04", "C06"] });

console.log("overall:", report.verdict);
for (const result of report.results) {
  console.log(`  ${result.contract_id} ${result.verdict} ${result.title}`);
}
