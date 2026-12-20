interface ProbabilityBarProps {
  percent: number;
  muted?: boolean;
  className?: string;
}

export function ProbabilityBar({ percent, muted = false, className }: ProbabilityBarProps) {
  const trackClasses = className ? `prob-bar ${className}` : "prob-bar";
  const fillClasses = muted ? "prob-bar-fill muted" : "prob-bar-fill";

  return (
    <span className={trackClasses}>
      <span className={fillClasses} style={{ width: `${percent}%` }} />
    </span>
  );
}
