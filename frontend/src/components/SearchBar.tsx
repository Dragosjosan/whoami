import { useRef, type FormEvent } from "react";

import { CloseIcon } from "./ui/Icons";

interface SearchBarProps {
  value: string;
  isLoading: boolean;
  isInvalid: boolean;
  onChange: (nextValue: string) => void;
  onSubmit: (query: string) => void;
  onClear: () => void;
}

export function SearchBar({
  value,
  isLoading,
  isInvalid,
  onChange,
  onSubmit,
  onClear,
}: SearchBarProps) {
  const inputRef = useRef<HTMLInputElement>(null);

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    onSubmit(value);
  }

  function handleClear() {
    onClear();
    inputRef.current?.focus();
  }

  return (
    <section className="search-section">
      <div className="container">
        <form className="search-form" onSubmit={handleSubmit}>
          <div className="input-wrap">
            <input
              ref={inputRef}
              className="input search-input"
              type="text"
              value={value}
              onChange={(event) => onChange(event.target.value)}
              placeholder="Enter a name…"
              autoComplete="off"
              spellCheck={false}
              aria-label="Person name"
              aria-invalid={isInvalid ? "true" : undefined}
            />
            {value.length > 0 && (
              <button
                className="clear-btn"
                type="button"
                onClick={handleClear}
                aria-label="Clear input"
              >
                <CloseIcon />
              </button>
            )}
          </div>
          <button
            className="btn btn-primary search-submit"
            type="submit"
            disabled={isLoading || value.trim().length === 0}
          >
            {isLoading ? "Looking up…" : "Look up"}
          </button>
        </form>
      </div>
    </section>
  );
}
