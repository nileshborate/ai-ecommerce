import { useEffect, useRef, type ReactNode } from 'react';
import { CloseIcon } from '@/components/ui/icons';

interface FilterDrawerProps {
  open: boolean;
  onClose: () => void;
  footer: ReactNode;
  children: ReactNode;
}

// Episode 045: on phones the filters slide in from the left, over the page.
// We use the browser's own <dialog> with showModal(). It gives us for free:
//   • Escape closes it      • focus moves inside and stays inside (focus trap)
//   • the page behind cannot be clicked, and screen readers ignore it
// We add two things: a click on the dark backdrop closes it, and the page behind does not scroll.
export function FilterDrawer({
  open,
  onClose,
  footer,
  children,
}: FilterDrawerProps) {
  const ref = useRef<HTMLDialogElement>(null);

  useEffect(() => {
    const dialog = ref.current;
    if (!dialog) return;
    if (open && !dialog.open) dialog.showModal();
    if (!open && dialog.open) dialog.close();
  }, [open]);

  useEffect(() => {
    if (!open) return;
    const html = document.documentElement;
    const before = html.style.overflow;
    html.style.overflow = 'hidden'; // scroll lock while the drawer is open
    return () => {
      html.style.overflow = before;
    };
  }, [open]);

  return (
    <dialog
      ref={ref}
      onClose={onClose} // Escape closes the dialog itself: tell React about it
      onClick={(e) => {
        if (e.target === e.currentTarget) onClose(); // the click hit the backdrop, not the panel
      }}
      aria-labelledby="filter-drawer-title"
      className="m-0 h-dvh max-h-none w-[min(22rem,88vw)] max-w-none bg-surface p-0 backdrop:bg-ink/50 open:flex open:flex-col"
    >
      <div className="flex items-center justify-between border-b border-line px-4 py-3">
        <h2 id="filter-drawer-title" className="text-body font-bold">
          Filters
        </h2>
        <button
          type="button"
          onClick={onClose}
          aria-label="Close filters"
          className="grid size-10 place-items-center rounded-lg hover:bg-page"
        >
          <CloseIcon />
        </button>
      </div>
      <div className="flex-1 overflow-y-auto px-4">{children}</div>
      <div className="border-t border-line p-4">{footer}</div>
    </dialog>
  );
}
