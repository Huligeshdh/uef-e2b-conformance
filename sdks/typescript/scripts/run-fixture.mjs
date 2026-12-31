// Run one shared fixture through the TypeScript SDK and print the report JSON.
// Usage: node scripts/run-fixture.mjs <fixture.json>
import { readFileSync } from "node:fs";
import { UEF } from "../dist/index.js";

const fixture = JSON.parse(readFileSync(process.argv[2], "utf-8"));
const input = fixture.input;
const uef = new UEF({
  fake: input.fake,
  echoHostA: input.echo_host_a,
  echoHostB: input.echo_host_b,
  python: process.env.UEF_PYTHON ?? "python3",
});
const report = await uef.run({ contracts: input.contracts });
process.stdout.write(JSON.stringify(report));
