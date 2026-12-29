import { useState } from 'react';

const SHORT = 300; // characters shown before "Read more"

// Episode 047: the description. The admin types plain text with empty lines between
// paragraphs; we split on those and render <p> elements. No HTML from the database
// (dangerouslySetInnerHTML) — so a description can never run a script in the shopper's browser.
export function Description({ text }: { text: string | null }) {
  const [open, setOpen] = useState(false);
  if (!text?.trim()) return null;

  const long = text.length > SHORT;
  const shown = open || !long ? text : `${text.slice(0, SHORT).trimEnd()}…`;
  const paragraphs = shown.split(/\n\s*\n/); // empty line = new paragraph

  return (
    <section
      aria-labelledby="description-title"
      className="flex flex-col gap-3"
    >
      <h2 id="description-title" className="text-heading font-bold">
        Description
      </h2>
      {paragraphs.map((p, i) => (
        <p key={i} className="text-body leading-relaxed whitespace-pre-line">
          {p}
        </p>
      ))}
      {long && (
        <button
          type="button"
          onClick={() => setOpen((v) => !v)}
          aria-expanded={open}
          className="self-start text-body font-semibold text-brand-600 hover:underline"
        >
          {open ? 'Read less' : 'Read more'}
        </button>
      )}
    </section>
  );
}
