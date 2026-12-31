/** Shared types. These mirror schemas/contracts.json, schemas/verdicts.json and docs/report-schema.json. */

export type Verdict = "ENFORCED" | "WEAKER" | "UNSUPPORTED" | "INCONCLUSIVE";

export type ContractId = "C01" | "C02" | "C03" | "C04" | "C05" | "C06";

export const CONTRACT_IDS: readonly ContractId[] = ["C01", "C02", "C03", "C04", "C05", "C06"];

export type FakeBehaviour =
  | "enforced"
  | "misconfigured"
  | "control_fail"
  | "restricted_timeout"
  | "rate_limited"
  | "server_error"
  | "secret_leak"
  | "credential_leak"
  | "credential_leak_no_header"
  | "ambiguous_response"
  | "unsupported_secrets";

export interface Observation {
  name: string;
  channel: string;
  expected: string;
  observed: string;
  classification?: string;
  elapsed_ms?: number;
  detail?: string;
}

export interface Control {
  status: "PASS" | "FAIL" | "NOT_APPLICABLE";
  detail: string;
}

export interface ContractResult {
  contract_id: ContractId | string;
  contract_version: string;
  title: string;
  claim: string;
  verdict: Verdict;
  verdict_reason: string;
  scope: string;
  control: Control;
  observations: Observation[];
  evidence: Record<string, unknown>;
  confounds: string[];
}

export interface ReportRun {
  run_id: string;
  started_at: string;
  finished_at: string;
  provider: string;
  sdk_version: string;
  contract_set_version: string;
  config_digest: string;
  region: string | null;
  notes: string;
}

export interface UEFReport {
  schema_version: string;
  tool: { name: string; version: string };
  run: ReportRun;
  environment: Record<string, string>;
  sandboxes: Array<{ id: string; role: string; killed: boolean }>;
  results: ContractResult[];
  summary: Record<Verdict, number>;
  /** Overall verdict, computed with the rule in schemas/verdicts.json. */
  verdict: Verdict;
}

export interface RunOptions {
  /** Contract ids to run. Default: all six. */
  contracts?: readonly ContractId[] | readonly string[];
  echoHostA?: string;
  echoHostB?: string;
}

export interface UEFOptions {
  /** E2B API key. Falls back to the E2B_API_KEY environment variable. */
  apiKey?: string;
  /** Offline mode: use the in-memory fake provider with this behaviour. */
  fake?: FakeBehaviour;
  echoHostA?: string;
  echoHostB?: string;
  probeTimeout?: number;
  sandboxTimeout?: number;
  /** Python executable used to run the UEF engine (default "python"). */
  python?: string;
  /** Extra environment variables for the child process. */
  env?: Record<string, string>;
}
