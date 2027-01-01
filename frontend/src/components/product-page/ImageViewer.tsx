import type { ReactNode } from 'react';
import {
  ChevronLeftIcon,
  ChevronRightIcon,
  CloseIcon,
} from '@/components/ui/icons';
import { useModalDialog } from '@/hooks/useModalDialog';
import { useSwipe } from '@/hooks/useSwipe';

// Episode 050: anything with a url can be shown (product images AND review photos).
export interface ViewerImage {
  url: string;
  alt_text?: string | null;
}

interface ImageViewerProps {
  open: boolean;
  onClose: () => void;
  images: ViewerImage[];
  index: number;
  onNext: () => void;
  onPrevious: () => void;
  name: string;
}

// Episode 046: the picture over the whole screen. A native <dialog> again (like the filter
// drawer): Escape closes it and the Tab key stays inside. ← → keys and swipes change the
// picture; on a phone, touch-action: pinch-zoom lets the browser zoom with two fingers.
export function ImageViewer({
  open,
  onClose,
  images,
  index,
  onNext,
  onPrevious,
  name,
}: ImageViewerProps) {
  const ref = useModalDialog(open);
  const swipe = useSwipe(onNext, onPrevious);
  const current = images[index];
  const many = images.length > 1;

  return (
    <dialog
      ref={ref}
      onClose={onClose}
      onKeyDown={(e) => {
        if (e.key === 'ArrowRight') onNext();
        if (e.key === 'ArrowLeft') onPrevious();
      }}
      aria-label={`${name}, image ${index + 1} of ${images.length}`}
      className="m-0 h-dvh max-h-none w-screen max-w-none bg-ink/95 p-0 text-white backdrop:bg-ink/80 open:flex open:flex-col"
    >
      <div className="flex items-center justify-between px-4 py-3">
        <p className="text-body" aria-live="polite">
          {index + 1} / {images.length}
        </p>
        <button
          type="button"
          onClick={onClose}
          aria-label="Close"
          autoFocus // focus starts on Close: Enter or Escape gets you out at once
          className="grid size-11 place-items-center rounded-full hover:bg-white/10"
        >
          <CloseIcon />
        </button>
      </div>

      <div className="relative flex min-h-0 flex-1 items-center justify-center px-4 pb-6">
        {current && (
          <img
            src={current.url}
            alt={current.alt_text ?? name}
            draggable={false}
            {...swipe.handlers}
            className="size-full touch-pinch-zoom object-contain select-none"
          />
        )}
        {many && (
          <>
            <ViewerArrow
              side="left"
              label="Previous image"
              onClick={onPrevious}
            >
              <ChevronLeftIcon />
            </ViewerArrow>
            <ViewerArrow side="right" label="Next image" onClick={onNext}>
              <ChevronRightIcon />
            </ViewerArrow>
          </>
        )}
      </div>
    </dialog>
  );
}

function ViewerArrow({
  side,
  label,
  onClick,
  children,
}: {
  side: 'left' | 'right';
  label: string;
  onClick: () => void;
  children: ReactNode;
}) {
  return (
    <button
      type="button"
      onClick={onClick}
      aria-label={label}
      className={`absolute top-1/2 ${side === 'left' ? 'left-3' : 'right-3'} grid size-12 -translate-y-1/2 place-items-center rounded-full bg-white/15 hover:bg-white/25`}
    >
      {children}
    </button>
  );
}
