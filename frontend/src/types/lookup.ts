export interface NamePartPrediction {
  role: "Given name" | "Family name";
  value: string | null;
  probability: number;
}

export interface CountryOriginPrediction {
  code: string;
  name: string;
  probability: number;
  lat: number;
  lon: number;
}

export interface SexPrediction {
  label: "Male" | "Female";
  male: number | null;
  female: number | null;
  applicable: boolean;
}

export interface DecadePopularity {
  decade: string;
  probability: number;
}

export interface NameLookupResponse {
  display_name: string;
  is_name: boolean;
  single_token: boolean;
  parts: NamePartPrediction[];
  origins: CountryOriginPrediction[];
  sex: SexPrediction | null;
  commonality: number | null;
  commonality_label: string | null;
  decades: DecadePopularity[];
  reason: string | null;
  cached: boolean;
  model_used: string;
  disclaimer: string;
}

export type ThemeMode = "dark" | "light";
