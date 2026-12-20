export function countryCodeToFlag(code: string): string {
  const upper = code.toUpperCase();
  if (upper.length !== 2) return "";
  const first = 0x1f1e6 + upper.charCodeAt(0) - 65;
  const second = 0x1f1e6 + upper.charCodeAt(1) - 65;
  return String.fromCodePoint(first, second);
}
