import { useState } from 'react';
import type { ProductSpec } from '@/api/types';

const FIRST_ROWS = 6; // the rest behind "Show all"

// Episode 047: the specifications table. A real <table>: a screen reader reads
// "Battery, Up to 40 hours" row by row (th scope="row" = the name of the row).
export function Specifications({ specs }: { specs: ProductSpec[] }) {
  const [showAll, setShowAll] = useState(false);
  if (specs.length === 0) return null;

  const rows = showAll ? specs : specs.slice(0, FIRST_ROWS);
  const hidden = specs.length - FIRST_ROWS;

  return (
    <section aria-labelledby="specs-title" className="flex flex-col gap-3">
      <h2 id="specs-title" className="text-heading font-bold">
        Specifications
      </h2>
      <table className="w-full text-body">
        <tbody>
          {rows.map((spec) => (
            <tr
              key={spec.name}
              className="border-b border-line last:border-b-0"
            >
              <th
                scope="row"
                className="w-2/5 py-2.5 pr-4 text-left align-top font-normal text-muted"
              >
                {spec.name}
              </th>
              <td className="py-2.5 align-top">{spec.value}</td>
            </tr>
          ))}
        </tbody>
      </table>
      {hidden > 0 && (
        <button
          type="button"
          onClick={() => setShowAll((v) => !v)}
          aria-expanded={showAll}
          className="self-start text-body font-semibold text-brand-600 hover:underline"
        >
          {showAll ? 'Show less' : `Show all ${specs.length} specifications`}
        </button>
      )}
    </section>
  );
}
