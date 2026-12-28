import { useEffect, useRef } from 'react';

// Episode 046: the phone filter drawer (Episode 045) and the full-screen image viewer both
// open a native <dialog> with showModal() and lock the page scroll. Same code twice →
// one hook. Give it "open" and put the returned ref on the <dialog>.
export function useModalDialog(open: boolean) {
  const ref = useRef<HTMLDialogElement>(null);

  useEffect(() => {
    const dialog = ref.current;
    if (!dialog) return;
    if (open && !dialog.open) dialog.showModal(); // Escape, focus trap, inert page: for free
    if (!open && dialog.open) dialog.close();
  }, [open]);

  useEffect(() => {
    if (!open) return;
    const html = document.documentElement;
    const before = html.style.overflow;
    html.style.overflow = 'hidden'; // the page behind does not scroll
    return () => {
      html.style.overflow = before;
    };
  }, [open]);

  return ref;
}
