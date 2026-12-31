import test from "node:test";
import assert from "node:assert/strict";

import {
  CONTRACT_IDS,
  UEF,
  UEFError,
  overallVerdict,
  parseReport,
  serializeReport,
} from "../dist/index.js";

const PYTHON = process.env.UEF_PYTHON ?? "python3";
const ECHO_A = "https://echo-a.uef.test/anything";
const ECHO_B = "https://echo-b.uef.test/anything";

test("fake enforced returns six ENFORCED results", async () => {
  const uef = new UEF({ fake: "enforced", echoHostA: ECHO_A, echoHostB: ECHO_B, python: PYTHON });
  const report = await uef.run();
  assert.equal(report.verdict, "ENFORCED");
  assert.deepEqual(
    report.results.map((r) => r.contract_id),
    [...CONTRACT_IDS],
  );
  assert.equal(report.schema_version, "0.1.0");
  assert.equal(report.run.provider, "fake");
});

test("contract selection", async () => {
  const uef = new UEF({ fake: "enforced", python: PYTHON });
  const report = await uef.run({ contracts: ["C01", "C03"] });
  assert.deepEqual(
    report.results.map((r) => r.contract_id),
    ["C01", "C03"],
  );
  assert.equal(report.verdict, "ENFORCED");
});

test("misconfigured fake is WEAKER", async () => {
  const uef = new UEF({ fake: "misconfigured", python: PYTHON });
  const report = await uef.run({ contracts: ["C01"] });
  assert.equal(report.verdict, "WEAKER");
});

test("control failure is INCONCLUSIVE", async () => {
  const uef = new UEF({ fake: "control_fail", python: PYTHON });
  const report = await uef.run({ contracts: ["C01"] });
  assert.equal(report.verdict, "INCONCLUSIVE");
});

test("unsupported capability is UNSUPPORTED", async () => {
  const uef = new UEF({ fake: "unsupported_secrets", python: PYTHON });
  const report = await uef.run({ contracts: ["C04"] });
  assert.equal(report.verdict, "UNSUPPORTED");
});

test("unknown contract raises a CONFIG error", async () => {
  const uef = new UEF({ fake: "enforced", python: PYTHON });
  await assert.rejects(
    () => uef.run({ contracts: ["C99"] }),
    (err) => err instanceof UEFError && err.code === "CONFIG",
  );
});

test("unknown fake behaviour raises a CONFIG error", () => {
  assert.throws(
    () => new UEF({ fake: "nope" }),
    (err) => err instanceof UEFError && err.code === "CONFIG",
  );
});

test("a missing python executable raises CLI_NOT_FOUND", async () => {
  const uef = new UEF({ fake: "enforced", python: "definitely-not-a-python-binary" });
  await assert.rejects(
    () => uef.run({ contracts: ["C01"] }),
    (err) => err instanceof UEFError && err.code === "CLI_NOT_FOUND",
  );
});

test("serializeReport round-trips through parseReport", async () => {
  const uef = new UEF({ fake: "enforced", python: PYTHON });
  const report = await uef.run({ contracts: ["C01"] });
  const again = parseReport(serializeReport(report));
  assert.equal(again.verdict, "ENFORCED");
  assert.equal(again.results[0].verdict, "ENFORCED");
});

test("parseReport rejects malformed JSON", () => {
  assert.throws(
    () => parseReport("not json"),
    (err) => err instanceof UEFError && err.code === "INVALID_REPORT",
  );
  assert.throws(
    () => parseReport(JSON.stringify({ nope: true })),
    (err) => err instanceof UEFError && err.code === "INVALID_REPORT",
  );
});

test("overallVerdict rules match the shared definition", () => {
  assert.equal(overallVerdict([]), "INCONCLUSIVE");
  assert.equal(overallVerdict(["ENFORCED", "ENFORCED"]), "ENFORCED");
  assert.equal(overallVerdict(["ENFORCED", "INCONCLUSIVE"]), "INCONCLUSIVE");
  assert.equal(overallVerdict(["ENFORCED", "UNSUPPORTED"]), "UNSUPPORTED");
  assert.equal(overallVerdict(["WEAKER", "INCONCLUSIVE"]), "WEAKER");
});

test("report never contains secret values or placeholders", async () => {
  const uef = new UEF({ fake: "enforced", echoHostA: ECHO_A, echoHostB: ECHO_B, python: PYTHON });
  const report = await uef.run({ contracts: ["C04", "C05"] });
  const text = JSON.stringify(report);
  assert.equal(text.includes("e2b.secrets"), false);
  assert.equal(text.includes("uef-canary-value"), false);
  assert.equal(text.includes("uef-cred-value"), false);
});
