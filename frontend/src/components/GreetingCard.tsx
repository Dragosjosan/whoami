import { useEffect, useRef, useState } from "react";

import type { NameLookupResponse } from "../types/lookup";
import { buildGreetingSuggestion } from "../utils/greeting";
import { CopyIcon } from "./ui/Icons";
import { ProbabilityBar } from "./ui/ProbabilityBar";

interface GreetingCardProps {
  result: NameLookupResponse;
}

export function GreetingCard({ result }: GreetingCardProps) {
  const [copied, setCopied] = useState(false);
  const [copyFallbackHelp, setCopyFallbackHelp] = useState("");
  const greetingRef = useRef<HTMLHeadingElement>(null);
  const timerRef = useRef<number | null>(null);

  const { greeting, note, uncertain } = buildGreetingSuggestion(result);

  useEffect(() => {
    setCopied(false);
    setCopyFallbackHelp("");
    if (timerRef.current !== null) {
      window.clearTimeout(timerRef.current);
      timerRef.current = null;
    }
  }, [result]);

  useEffect(() => {
    return () => {
      if (timerRef.current !== null) {
        window.clearTimeout(timerRef.current);
      }
    };
  }, []);

  async function copyGreeting() {
    setCopyFallbackHelp("");
    try {
      await navigator.clipboard.writeText(greeting);
      setCopied(true);
      timerRef.current = window.setTimeout(() => setCopied(false), 2000);
    } catch {
      if (greetingRef.current) {
        window.getSelection()?.selectAllChildren(greetingRef.current);
      }
      setCopyFallbackHelp("Use your device's Copy command to copy the selected greeting.");
    }
  }

  return (
    <section className="card subject-card" aria-label="Suggested greeting and name breakdown">
      <div className="subject-top">
        <div>
          <p className="eyebrow">Suggested greeting</p>
          <h2 className="subject-name" ref={greetingRef} aria-live="polite">
            {greeting}
          </h2>
        </div>
        <button
          type="button"
          className="copy-btn"
          onClick={copyGreeting}
          aria-label="Copy greeting"
        >
          <CopyIcon />
          <span role="status">{copied ? "Copied" : "Copy"}</span>
        </button>
      </div>

      {copyFallbackHelp && (
        <div className="copy-help" role="status">
          {copyFallbackHelp}
        </div>
      )}

      <p className={uncertain ? "prediction-note uncertain" : "prediction-note"}>{note}</p>

      <ul className="parts-list">
        {result.parts.map((part, index) => {
          const isMuted = result.single_token && index > 0;
          if (result.single_token) {
            return (
              <li className="part-row single-mode" key={part.role}>
                <span className="part-role">{part.role}</span>
                <ProbabilityBar percent={part.probability} muted={isMuted} />
                <span className="part-pct">{part.probability}%</span>
              </li>
            );
          }

          return (
            <li className="part-row" key={part.role}>
              <span className="part-role">{part.role}</span>
              <span className="part-value" dir="auto">
                {part.value}
              </span>
              <span className="part-prob">
                <ProbabilityBar percent={part.probability} className="part-bar-compact" />
                <span className="part-pct">{part.probability}%</span>
              </span>
            </li>
          );
        })}
      </ul>
    </section>
  );
}
