/** Errors raised by the UEF TypeScript SDK. */

export type UEFErrorCode =
  | "CONFIG"
  | "CLI_NOT_FOUND"
  | "CLI_FAILED"
  | "INVALID_REPORT";

export class UEFError extends Error {
  readonly code: UEFErrorCode;
  readonly detail?: string;

  constructor(code: UEFErrorCode, message: string, detail?: string) {
    super(message);
    this.name = "UEFError";
    this.code = code;
    this.detail = detail;
  }
}
