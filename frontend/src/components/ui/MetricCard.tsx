import type { ReactNode } from "react";

interface MetricCardProps {
  title: string;
  ariaLabel: string;
  note?: string;
  className?: string;
  legend?: [string, string];
  children: ReactNode;
}

export function MetricCard({
  title,
  ariaLabel,
  note,
  className,
  legend,
  children,
}: MetricCardProps) {
  const cardClasses = className ? `card metric-card ${className}` : "card metric-card";

  return (
    <section className={cardClasses} aria-label={ariaLabel}>
      <div className="metric-card-head">
        <p className="eyebrow">{title}</p>
        {note && <span className="eyebrow-note">{note}</span>}
      </div>
      <div className="metric-card-body">
        {children}
        {legend && (
          <div className="metric-legend">
            <span>{legend[0]}</span>
            <span>{legend[1]}</span>
          </div>
        )}
      </div>
    </section>
  );
}
