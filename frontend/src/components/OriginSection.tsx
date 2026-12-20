import type { CountryOriginPrediction } from "../types/lookup";
import { countryCodeToFlag } from "../utils/countryFlag";
import { OriginGlobe } from "./OriginGlobe";
import { ProbabilityBar } from "./ui/ProbabilityBar";

interface OriginSectionProps {
  origins: CountryOriginPrediction[];
  activeOrigin: CountryOriginPrediction | null;
  onSelectOrigin: (origin: CountryOriginPrediction) => void;
}

export function OriginSection({
  origins,
  activeOrigin,
  onSelectOrigin,
}: OriginSectionProps) {
  return (
    <section className="card origin-grid" aria-labelledby="originTitle">
      <div className="origin-card">
        <h2 id="originTitle">Likely name origin</h2>
        <ul className="origin-list">
          {origins.map((origin, index) => {
            const isSelected = activeOrigin?.code === origin.code;
            return (
              <li className="origin-item" key={origin.code}>
                <button
                  type="button"
                  className="origin-btn"
                  aria-current={isSelected ? "true" : "false"}
                  onClick={() => onSelectOrigin(origin)}
                >
                  <span className="flag-box" aria-hidden="true">
                    {countryCodeToFlag(origin.code)}
                  </span>
                  <span className="origin-country">{origin.name}</span>
                  <span className="origin-pct">{origin.probability}%</span>
                  <ProbabilityBar
                    percent={origin.probability}
                    className={index > 0 ? "origin-meter secondary" : "origin-meter"}
                  />
                </button>
              </li>
            );
          })}
        </ul>
      </div>
      <OriginGlobe origins={origins} activeOrigin={activeOrigin} />
    </section>
  );
}
