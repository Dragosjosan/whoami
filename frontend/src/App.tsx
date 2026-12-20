import { ErrorCard } from "./components/ErrorCard";
import { GreetingCard } from "./components/GreetingCard";
import { InsightsPanel } from "./components/InsightsPanel";
import { OriginSection } from "./components/OriginSection";
import { SearchBar } from "./components/SearchBar";
import { TopBar } from "./components/TopBar";
import { ExampleChips } from "./components/ui/ExampleChips";
import { useNameLookup } from "./hooks/useNameLookup";
import { useTheme } from "./hooks/useTheme";

const EXAMPLE_NAMES = ["Dragos Josan"] as const;

export function App() {
  const { theme, toggleTheme } = useTheme();
  const {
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
  } = useNameLookup();

  return (
    <>
      <TopBar theme={theme} onToggleTheme={toggleTheme} />
      <SearchBar
        value={query}
        isLoading={isLoading}
        isInvalid={isInvalid}
        onChange={updateQuery}
        onSubmit={(value) => void runLookup(value)}
        onClear={clearQuery}
      />

      <main className="main">
        <div className="container">
          {showExamples && (
            <ExampleChips
              label="Try a name"
              examples={EXAMPLE_NAMES}
              onSelect={selectExample}
            />
          )}

          {error && <ErrorCard title={error.title} message={error.message} />}

          {result && !result.is_name && (
            <ErrorCard
              title="We couldn't identify this name"
              message={
                result.reason ??
                `"${result.display_name}" does not appear to be a personal name.`
              }
            />
          )}

          {result && result.is_name && (
            <div className={isStale ? "stack results-stack is-stale" : "stack results-stack"}>
              <GreetingCard result={result} />
              {result.origins.length > 0 && (
                <OriginSection
                  origins={result.origins}
                  activeOrigin={activeOrigin}
                  onSelectOrigin={setActiveOrigin}
                />
              )}
              <InsightsPanel result={result} />
              <footer className="disclaimer-brand">
                Powered by{" "}
                <a href="https://josan.ai" target="_blank" rel="noopener noreferrer">
                  josan.ai
                </a>
              </footer>
            </div>
          )}
        </div>
      </main>
    </>
  );
}
