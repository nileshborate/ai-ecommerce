import {
  useEffect,
  useId,
  useRef,
  useState,
  type FocusEvent,
  type FormEvent,
  type KeyboardEvent,
} from 'react';
import { useNavigate, useSearchParams } from 'react-router';
import { useSearchSuggestions } from '@/api/queries';
import { SearchIcon } from '@/components/ui/icons';
import {
  GROUP_TITLES,
  toOptions,
  type SuggestionKind,
  type SuggestionOption,
} from '@/features/search/suggestionOptions';
import { useDebouncedValue } from '@/hooks/useDebouncedValue';
import { useDismiss } from '@/hooks/useDismiss';
import { cn } from '@/lib/cn';

// Episode 041: a REAL form. Enter works, the phone keyboard shows "Search",
// screen readers announce a search landmark, and the result is a URL you can share.
// Episode 048: + suggestions while typing. This is the ARIA "combobox" pattern:
//   the input  = role="combobox": it owns a popup list (aria-controls, aria-expanded)
//   the list   = role="listbox", every row role="option"
//   ↑ ↓ move a "virtual" focus: the REAL focus stays in the input (you can keep typing),
//   aria-activedescendant tells screen readers which option is the active one.
export function SearchBar({ className }: { className?: string }) {
  const [params] = useSearchParams();
  const navigate = useNavigate();
  const urlQ = params.get('q') ?? '';
  const [text, setText] = useState(urlQ);
  const [open, setOpen] = useState(false);
  const [active, setActive] = useState(-1); // -1 = no option chosen with the keys
  const boxRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);
  const listId = useId();

  // Browser Back from /search?q=mouse to /search?q=yoga: the box must show "yoga" again.
  // (React's "adjust state when a prop changes" pattern: no effect, no extra render pass.)
  const [lastUrlQ, setLastUrlQ] = useState(urlQ);
  if (urlQ !== lastUrlQ) {
    setLastUrlQ(urlQ);
    setText(urlQ);
  }

  const debounced = useDebouncedValue(text, 250); // ask the server only after a short pause
  const suggestions = useSearchSuggestions(open ? debounced : '');
  const options = toOptions(text, suggestions.data);
  const showList = open && text.trim().length >= 2;
  const matches = options.length - 1; // the last row is always "Search for …"

  const close = () => {
    setOpen(false);
    setActive(-1);
  };
  useDismiss(boxRef, showList, close); // click/tap outside or Escape

  // The active row is always visible (long lists, small phone screens).
  const activeId = active >= 0 ? options[active]?.id : undefined;
  useEffect(() => {
    if (activeId)
      document.getElementById(activeId)?.scrollIntoView({ block: 'nearest' });
  }, [activeId]);

  function go(option: SuggestionOption) {
    close();
    setText(option.kind === 'search' ? text.trim() : '');
    inputRef.current?.blur(); // phone: hide the keyboard
    navigate(option.href);
  }

  function onSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault(); // no full page reload: the router changes the URL
    const q = text.trim();
    if (q.length < 2) return; // the backend needs at least 2 characters
    close();
    inputRef.current?.blur();
    navigate(`/search?q=${encodeURIComponent(q)}`);
  }

  function onKeyDown(event: KeyboardEvent<HTMLInputElement>) {
    switch (event.key) {
      case 'ArrowDown':
        event.preventDefault(); // do not move the text cursor
        setOpen(true);
        // after the last row, back to the first (wrap around)
        setActive((i) => (options.length ? (i + 1) % options.length : -1));
        break;
      case 'ArrowUp':
        event.preventDefault();
        setActive((i) => (i <= 0 ? options.length - 1 : i - 1));
        break;
      case 'Enter':
        if (showList && active >= 0 && options[active]) {
          event.preventDefault(); // open the chosen row instead of submitting the form
          go(options[active]);
        } // else: the form submits = the normal search
        break;
      case 'Escape':
        if (showList) {
          event.preventDefault(); // Chrome clears a type="search" box on Escape: only close the list
          close();
        } else setText(''); // second Escape clears the box (like most search boxes)
        break;
    }
  }

  // Tab away from the search box → the list closes (it must not stay open over the page).
  function onBlur(event: FocusEvent<HTMLDivElement>) {
    if (!event.currentTarget.contains(event.relatedTarget as Node | null))
      close();
  }

  return (
    <div ref={boxRef} onBlur={onBlur} className={cn('relative', className)}>
      <form role="search" onSubmit={onSubmit} className="flex h-11 w-full">
        <label htmlFor="site-search" className="sr-only">
          Search products
        </label>
        <input
          ref={inputRef}
          id="site-search"
          type="search"
          name="q"
          role="combobox"
          aria-expanded={showList}
          aria-controls={listId}
          aria-autocomplete="list"
          aria-activedescendant={showList ? activeId : undefined}
          value={text}
          onChange={(event) => {
            setText(event.target.value);
            setOpen(true);
            setActive(-1); // new text = new list: nothing is chosen yet
          }}
          onFocus={() => setOpen(true)}
          onKeyDown={onKeyDown}
          placeholder="Search for products, brands and more"
          enterKeyHint="search"
          autoComplete="off" // our list, not the browser's old entries
          maxLength={50}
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

      {/* always in the page, so screen readers hear the count when it changes */}
      <p className="sr-only" aria-live="polite">
        {showList && suggestions.data
          ? `${matches} suggestions. Use up and down arrows to choose.`
          : ''}
      </p>

      <div
        id={listId}
        role="listbox"
        aria-label="Search suggestions"
        hidden={!showList}
        className="absolute inset-x-0 top-full z-50 mt-1 max-h-[70dvh] overflow-y-auto rounded-lg bg-surface py-2 text-ink shadow-lg ring-1 ring-black/10"
      >
        {suggestions.isPending && suggestions.fetchStatus === 'fetching' && (
          <p className="px-4 py-2 text-caption text-muted">Searching…</p>
        )}
        {suggestions.data && matches === 0 && (
          <p className="px-4 py-2 text-caption text-muted">
            No quick matches. Press Enter to search everything.
          </p>
        )}
        {(['product', 'category', 'brand', 'search'] as SuggestionKind[]).map(
          (kind) => {
            const rows = options.filter((o) => o.kind === kind);
            if (rows.length === 0) return null;
            const headingId = `${listId}-${kind}`;
            return (
              <div key={kind} role="group" aria-labelledby={headingId}>
                <p
                  id={headingId}
                  className={cn(
                    'px-4 pt-2 pb-1 text-caption font-semibold text-muted uppercase',
                    kind === 'search' && 'sr-only',
                  )}
                >
                  {GROUP_TITLES[kind]}
                </p>
                {rows.map((option) => {
                  const isActive = option.id === activeId;
                  return (
                    <div
                      key={option.id}
                      id={option.id}
                      role="option"
                      aria-selected={isActive}
                      // mousedown would move the focus away from the input first: keep it
                      onMouseDown={(event) => event.preventDefault()}
                      onClick={() => go(option)}
                      onMouseEnter={() => setActive(options.indexOf(option))}
                      className={cn(
                        'flex cursor-pointer items-center gap-3 px-4 py-2 text-body',
                        isActive && 'bg-brand-50',
                        kind === 'search' &&
                          'mt-1 border-t border-line font-medium text-brand-600',
                      )}
                    >
                      {kind === 'product' && (
                        <span className="grid size-9 shrink-0 place-items-center overflow-hidden rounded bg-page">
                          {option.imageUrl ? (
                            <img
                              src={option.imageUrl}
                              alt=""
                              className="size-full object-contain"
                              onError={(event) =>
                                (event.currentTarget.hidden = true)
                              } // broken link: just the grey box
                            />
                          ) : (
                            <span className="text-muted [&_svg]:size-4">
                              <SearchIcon />
                            </span>
                          )}
                        </span>
                      )}
                      {kind === 'search' && (
                        <span className="[&_svg]:size-4">
                          <SearchIcon />
                        </span>
                      )}
                      <span className="min-w-0 flex-1 truncate">
                        {option.label}
                      </span>
                      {option.detail && (
                        <span className="shrink-0 text-caption text-muted">
                          {option.detail}
                        </span>
                      )}
                    </div>
                  );
                })}
              </div>
            );
          },
        )}
      </div>
    </div>
  );
}
