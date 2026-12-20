import type { NameLookupResponse } from "../types/lookup";

const MINIMUM_CONFIDENCE = 80;

export interface GreetingSuggestion {
  greeting: string;
  note: string;
  uncertain: boolean;
}

export function buildGreetingSuggestion(result: NameLookupResponse): GreetingSuggestion {
  const givenPart = result.parts.find((part) => part.role === "Given name");
  const givenProbability = givenPart?.probability ?? 0;
  const uncertain = givenProbability < MINIMUM_CONFIDENCE;

  if (result.single_token && uncertain) {
    return {
      greeting: "Hello,",
      note: `${result.display_name} is likely a family name. A neutral greeting is safer. ${result.disclaimer}`,
      uncertain: true,
    };
  }

  if (uncertain) {
    return {
      greeting: `Hi ${result.display_name},`,
      note: `Either name could be the given name. Using the full name is safer. ${result.disclaimer}`,
      uncertain: true,
    };
  }

  const targetName = givenPart?.value || result.display_name;
  return {
    greeting: `Hi ${targetName},`,
    note: result.disclaimer,
    uncertain: false,
  };
}
