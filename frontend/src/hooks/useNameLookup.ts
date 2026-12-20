import { useEffect, useRef, useState } from "react";

import { fetchNameLookup, LookupApiError } from "../api/lookupClient";
import type { CountryOriginPrediction, NameLookupResponse } from "../types/lookup";

export interface LookupErrorState {
  title: string;
  message: string;
}

function normalizeQueryForComparison(raw: string): string {
  return raw.normalize("NFC").trim().replace(/\s+/g, " ").toLowerCase();
}

export function useNameLookup() {
  const [query, setQuery] = useState("");
  const [submittedQuery, setSubmittedQuery] = useState("");
  const [result, setResult] = useState<NameLookupResponse | null>(null);
  const [activeOrigin, setActiveOrigin] = useState<CountryOriginPrediction | null>(null);
  const [error, setError] = useState<LookupErrorState | null>(null);
  const [isLoading, setIsLoading] = useState(false);

  const abortControllerRef = useRef<AbortController | null>(null);

  useEffect(() => {
    return () => {
      abortControllerRef.current?.abort();
    };
  }, []);

  async function runLookup(rawName: string) {
    if (!rawName.trim()) return;

    abortControllerRef.current?.abort();
    const controller = new AbortController();
    abortControllerRef.current = controller;

    setIsLoading(true);
    setError(null);

    try {
      const response = await fetchNameLookup(rawName, controller.signal);
      setSubmittedQuery(normalizeQueryForComparison(rawName));
      setResult(response);
      setActiveOrigin(response.origins[0] ?? null);
    } catch (caught) {
      if (caught instanceof DOMException && caught.name === "AbortError") {
        return;
      }
      setResult(null);
      setActiveOrigin(null);
      if (caught instanceof LookupApiError) {
        setError({
          title: caught.isInputError
            ? "Check the spelling or format"
            : "Lookup could not be completed",
          message: caught.message,
        });
      } else {
        setError({
          title: "Lookup could not be completed",
          message: "Unexpected error. Please try again.",
        });
      }
    } finally {
      if (abortControllerRef.current === controller) {
        setIsLoading(false);
      }
    }
  }

  function updateQuery(nextValue: string) {
    setQuery(nextValue);
    setError(null);
    if (!nextValue.trim()) {
      abortControllerRef.current?.abort();
      setIsLoading(false);
      setResult(null);
      setActiveOrigin(null);
      setSubmittedQuery("");
    }
  }

  function clearQuery() {
    updateQuery("");
  }

  function selectExample(example: string) {
    setQuery(example);
    void runLookup(example);
  }

  const normalizedInput = normalizeQueryForComparison(query);
  const isStale =
    isLoading ||
    (result !== null &&
      result.is_name &&
      normalizedInput.length > 0 &&
      normalizedInput !== submittedQuery);
  const showExamples = !query.trim() && !result && !error && !isLoading;
  const isInvalid = Boolean(error) || (result !== null && !result.is_name);

  return {
    query,
    result,
    activeOrigin,
    error,
    isLoading,
    isStale,
    showExamples,
    isInvalid,
    runLookup,
    updateQuery,
    clearQuery,
    selectExample,
    setActiveOrigin,
  };
}
