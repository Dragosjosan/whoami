interface ExampleChipsProps {
  label: string;
  examples: readonly string[];
  onSelect: (example: string) => void;
}

export function ExampleChips({ label, examples, onSelect }: ExampleChipsProps) {
  return (
    <div className="examples">
      <span>{label}</span>
      {examples.map((example) => (
        <button
          key={example}
          type="button"
          className="example-chip"
          onClick={() => onSelect(example)}
        >
          {example}
        </button>
      ))}
    </div>
  );
}
