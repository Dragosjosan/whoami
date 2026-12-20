import type { NameLookupResponse } from "../types/lookup";

export class LookupApiError extends Error {
  readonly status: number;
  readonly isInputError: boolean;

  constructor(message: string, status: number) {
    super(message);
    this.name = "LookupApiError";
    this.status = status;
    this.isInputError = status === 422;
  }
}

export async function fetchNameLookup(
  name: string,
  signal?: AbortSignal,
): Promise<NameLookupResponse> {
  const apiBase = import.meta.env.VITE_API_BASE_URL ?? "";
  let response: Response;

  try {
    response = await fetch(`${apiBase}/api/lookup`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name }),
      signal,
    });
  } catch (error) {
    if (error instanceof DOMException && error.name === "AbortError") {
      throw error;
    }
    throw new LookupApiError(
      "Could not reach the server. Check your connection and try again.",
      0,
    );
  }

  if (!response.ok) {
    let detail = "Something went wrong while looking up this name.";
    try {
      const body = (await response.json()) as { detail?: unknown };
      if (typeof body.detail === "string" && body.detail.trim()) {
        detail = body.detail;
      }
    } catch {
      detail = response.statusText || detail;
    }
    throw new LookupApiError(detail, response.status);
  }

  return (await response.json()) as NameLookupResponse;
}
