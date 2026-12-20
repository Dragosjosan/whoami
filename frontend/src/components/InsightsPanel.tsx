import type { NameLookupResponse } from "../types/lookup";
import { ChevronDownIcon } from "./ui/Icons";
import { MetricCard } from "./ui/MetricCard";

const COMMONALITY_TIERS = 4;

interface InsightsPanelProps {
  result: NameLookupResponse;
}

function shortenDecadeLabel(decade: string): string {
  return decade.length === 5 ? decade.slice(2) : decade;
}

export function InsightsPanel({ result }: InsightsPanelProps) {
  const hasSex = Boolean(result.sex && result.sex.applicable);
  const hasDecades = result.decades.length > 0;
  const commonality = result.commonality ?? 1;
  const commonalityLabel = result.commonality_label ?? "Uncommon";

  const maxDecadeValue = hasDecades
    ? Math.max(...result.decades.map((item) => item.probability), 1)
    : 1;
  const peakDecade = hasDecades
    ? result.decades.reduce((best, item) =>
        item.probability > best.probability ? item : best,
      ).decade
    : "";

  return (
    <details className="card insights" key={result.display_name}>
      <summary>
        More about this name
        <ChevronDownIcon />
      </summary>
      <div className="secondary-grid">
        {hasSex && result.sex && (
          <MetricCard
            title="Sex probability"
            ariaLabel="Sex probability"
            legend={[`Male ${result.sex.male ?? 0}%`, `Female ${result.sex.female ?? 0}%`]}
          >
            <div className="metric-val">{result.sex.label}</div>
            <div className="sex-strip">
              <div className="sex-m" style={{ width: `${result.sex.male ?? 0}%` }} />
              <div className="sex-f" style={{ width: `${result.sex.female ?? 0}%` }} />
            </div>
          </MetricCard>
        )}

        <MetricCard
          title="Commonality"
          ariaLabel="Name commonality"
          note={`${commonality} / ${COMMONALITY_TIERS}`}
          className={!hasSex && !hasDecades ? "commonality-only" : undefined}
          legend={["Rare", "Very common"]}
        >
          <div className="metric-val">{commonalityLabel}</div>
          <div className="commonality-strip" aria-hidden="true">
            {Array.from({ length: COMMONALITY_TIERS }, (_, index) => (
              <span key={index} className={index < commonality ? "filled" : undefined} />
            ))}
          </div>
        </MetricCard>

        {hasDecades && (
          <MetricCard
            title="Popularity over time"
            ariaLabel="Popularity by decade"
            note={`Peak ${peakDecade}`}
          >
            <div className="spark">
              {result.decades.map((item) => {
                const scaledHeight = Math.max(
                  4,
                  Math.round((item.probability / maxDecadeValue) * 56),
                );
                const isPeak = item.probability === maxDecadeValue;
                return (
                  <div
                    key={item.decade}
                    className={isPeak ? "spark-col is-peak" : "spark-col"}
                    title={`${item.decade}: ${item.probability}%`}
                  >
                    <span className="spark-val">{item.probability}%</span>
                    <div className="spark-bar" style={{ height: `${scaledHeight}px` }} />
                    <span className="spark-lbl">{shortenDecadeLabel(item.decade)}</span>
                  </div>
                );
              })}
            </div>
          </MetricCard>
        )}
      </div>
    </details>
  );
}
