import { spawn } from "node:child_process";
import { mkdtempSync, readFileSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";

import { UEFError } from "./errors.js";
import { CONTRACT_IDS } from "./types.js";
import type { FakeBehaviour, RunOptions, UEFOptions, UEFReport, Verdict } from "./types.js";

const FAKE_BEHAVIOURS: readonly FakeBehaviour[] = [
  "enforced",
  "misconfigured",
  "control_fail",
  "restricted_timeout",
  "rate_limited",
  "server_error",
  "secret_leak",
  "credential_leak",
  "credential_leak_no_header",
  "ambiguous_response",
  "unsupported_secrets",
];

/** Aggregate rule shared with the Python SDK and the CLI (schemas/verdicts.json). */
export function overallVerdict(verdicts: readonly string[]): Verdict {
  if (verdicts.length === 0) return "INCONCLUSIVE";
  if (verdicts.includes("WEAKER")) return "WEAKER";
  if (verdicts.includes("INCONCLUSIVE")) return "INCONCLUSIVE";
  if (verdicts.includes("UNSUPPORTED")) return "UNSUPPORTED";
  if (verdicts.every((v) => v === "ENFORCED")) return "ENFORCED";
  return "INCONCLUSIVE";
}

/** Parse a UEF JSON report and attach the overall `verdict` field. */
export function parseReport(json: string): UEFReport {
  let data: unknown;
  try {
    data = JSON.parse(json);
  } catch (err) {
    throw new UEFError("INVALID_REPORT", "report is not valid JSON", String(err));
  }
  if (typeof data !== "object" || data === null || !Array.isArray((data as UEFReport).results)) {
    throw new UEFError("INVALID_REPORT", "report is missing a results array");
  }
  const report = data as UEFReport;
  report.verdict = overallVerdict(report.results.map((r) => r.verdict));
  return report;
}

/** Serialise a report back to JSON (stable, 2-space indent). */
export function serializeReport(report: UEFReport): string {
  const { verdict: _verdict, ...rest } = report;
  return JSON.stringify(rest, null, 2);
}

function runCli(
  python: string,
  args: string[],
  env: NodeJS.ProcessEnv,
): Promise<{ code: number | null; stdout: string; stderr: string }> {
  return new Promise((resolve, reject) => {
    const child = spawn(python, args, { env, stdio: ["ignore", "pipe", "pipe"] });
    let stdout = "";
    let stderr = "";
    child.stdout.on("data", (chunk) => (stdout += chunk));
    child.stderr.on("data", (chunk) => (stderr += chunk));
    child.on("error", (err: NodeJS.ErrnoException) => {
      if (err.code === "ENOENT") {
        reject(
          new UEFError(
            "CLI_NOT_FOUND",
            `could not start "${python}". Install the UEF engine (pip install uef-conformance) or pass options.python.`,
            err.message,
          ),
        );
      } else {
        reject(new UEFError("CLI_FAILED", `failed to start the UEF CLI: ${err.message}`));
      }
    });
    child.on("close", (code) => resolve({ code, stdout, stderr }));
  });
}

/**
 * UEF conformance client.
 *
 * The TypeScript SDK is a typed client for the UEF engine: it runs the same
 * `uef_conformance` contract engine as the CLI (via `python -m uef_conformance.cli`)
 * and returns the JSON report. It contains no contract logic of its own, so the
 * verdict semantics cannot drift from the Python SDK.
 */
export class UEF {
  private readonly options: UEFOptions;

  constructor(options: UEFOptions = {}) {
    if (options.fake !== undefined && !FAKE_BEHAVIOURS.includes(options.fake)) {
      throw new UEFError(
        "CONFIG",
        `unknown fake behaviour "${options.fake}". Choose one of: ${FAKE_BEHAVIOURS.join(", ")}`,
      );
    }
    this.options = options;
  }

  async run(options: RunOptions = {}): Promise<UEFReport> {
    const contracts = options.contracts ?? CONTRACT_IDS;
    const echoHostA = options.echoHostA ?? this.options.echoHostA;
    const echoHostB = options.echoHostB ?? this.options.echoHostB;

    const dir = mkdtempSync(join(tmpdir(), "uef-sdk-"));
    const reportPath = join(dir, "report.json");
    try {
      const args = [
        "-m",
        "uef_conformance.cli",
        "run",
        "--contracts",
        Array.from(contracts).join(","),
        "--json",
        reportPath,
      ];
      if (this.options.fake) args.push("--fake", this.options.fake);
      if (echoHostA) args.push("--echo-host-a", echoHostA);
      if (echoHostB) args.push("--echo-host-b", echoHostB);
      if (this.options.probeTimeout !== undefined) {
        args.push("--probe-timeout", String(this.options.probeTimeout));
      }
      if (this.options.sandboxTimeout !== undefined) {
        args.push("--sandbox-timeout", String(this.options.sandboxTimeout));
      }

      const env: NodeJS.ProcessEnv = { ...process.env, ...(this.options.env ?? {}) };
      if (this.options.apiKey) env.E2B_API_KEY = this.options.apiKey;

      const python = this.options.python ?? process.env.UEF_PYTHON ?? "python";
      const { code, stderr } = await runCli(python, args, env);

      let text: string;
      try {
        text = readFileSync(reportPath, "utf-8");
      } catch {
        // exit code 4 is a usage/configuration error (for example an unknown contract id)
        const configError = code === 4;
        throw new UEFError(
          configError ? "CONFIG" : "CLI_FAILED",
          configError
            ? "the UEF CLI rejected the configuration"
            : `the UEF CLI exited with code ${code} and wrote no report`,
          stderr.trim(),
        );
      }
      return parseReport(text);
    } finally {
      rmSync(dir, { recursive: true, force: true });
    }
  }
}
