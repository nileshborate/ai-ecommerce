import { useId } from 'react';

interface ChoiceFilterProps {
  options: { value: number; label: string }[];
  value?: number;
  onChange: (value: number | undefined) => void;
}

// Episode 045: "4★ & up" or "25% or more" — only ONE can be true, so radio buttons.
// A radio cannot be unticked by clicking it again, so the first option is "Any".
export function ChoiceFilter({ options, value, onChange }: ChoiceFilterProps) {
  const name = useId(); // radios with the same name form one group (arrow keys move inside it)

  return (
    <div className="flex flex-col gap-1">
      {[{ value: undefined, label: 'Any' }, ...options].map((o) => (
        <label
          key={o.label}
          className="flex min-h-9 cursor-pointer items-center gap-2.5 rounded-md px-1 text-body hover:bg-page"
        >
          <input
            type="radio"
            name={name}
            checked={value === o.value}
            onChange={() => onChange(o.value)}
            className="size-4 accent-brand-600"
          />
          {o.label}
        </label>
      ))}
    </div>
  );
}
