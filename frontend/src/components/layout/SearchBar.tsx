import { useState, type FormEvent } from 'react';
import { useNavigate, useSearchParams } from 'react-router';
import { SearchIcon } from '@/components/ui/icons';
import { cn } from '@/lib/cn';

// Episode 041: a REAL form. Enter works, the phone keyboard shows "Search",
// screen readers announce a search landmark, and the result is a URL you can share.
export function SearchBar({ className }: { className?: string }) {
  const [params] = useSearchParams();
  const navigate = useNavigate();
  const [text, setText] = useState(params.get('q') ?? '');

  function onSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault(); // no full page reload: the router changes the URL
    const q = text.trim();
    if (q.length < 2) return; // the backend needs at least 2 characters
    navigate(`/search?q=${encodeURIComponent(q)}`);
  }

  return (
    <form
      role="search"
      onSubmit={onSubmit}
      className={cn('flex h-11 w-full', className)}
    >
      <label htmlFor="site-search" className="sr-only">
        Search products
      </label>
      <input
        id="site-search"
        type="search"
        name="q"
        value={text}
        onChange={(event) => setText(event.target.value)}
        placeholder="Search for products, brands and more"
        enterKeyHint="search"
        autoComplete="off"
        className="min-w-0 flex-1 rounded-l-lg border-0 bg-surface px-4 text-body text-ink placeholder:text-muted focus:ring-2 focus:ring-accent-400 focus:outline-none"
      />
      <button
        type="submit"
        aria-label="Search"
        className="rounded-r-lg bg-accent-500 px-4 text-ink hover:bg-accent-600"
      >
        <SearchIcon />
      </button>
    </form>
  );
}
