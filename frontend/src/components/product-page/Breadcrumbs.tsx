import { Fragment } from 'react';
import { Link } from 'react-router';

export interface Crumb {
  label: string;
  to?: string; // no link = the page we are on
}

// Episode 046: Home › Electronics › Audio › Boat Airdopes 141 — where am I, and one click up.
// <nav aria-label="Breadcrumb"> + aria-current="page" on the last one: screen readers know it.
export function Breadcrumbs({ items }: { items: Crumb[] }) {
  return (
    <nav aria-label="Breadcrumb">
      <ol className="flex flex-wrap items-center gap-x-1.5 text-caption text-muted">
        {items.map((item, i) => (
          <Fragment key={`${item.label}-${i}`}>
            {i > 0 && (
              <li aria-hidden="true" className="text-line">
                ›
              </li>
            )}
            <li className="max-w-[16rem] truncate">
              {item.to ? (
                <Link to={item.to} className="hover:text-brand-600">
                  {item.label}
                </Link>
              ) : (
                <span aria-current="page" className="text-ink">
                  {item.label}
                </span>
              )}
            </li>
          </Fragment>
        ))}
      </ol>
    </nav>
  );
}
