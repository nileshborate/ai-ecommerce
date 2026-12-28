import { useState, type PointerEvent } from 'react';
import type { ProductImage } from '@/api/types';
import { useSwipe } from '@/hooks/useSwipe';
import { cn } from '@/lib/cn';
import { ImageViewer } from './ImageViewer';

const ZOOM = 2.2; // how much the picture grows under the mouse

// Episode 046: the big picture + small thumbnails.
//   Laptop: point at a thumbnail to switch; move the mouse over the big picture = zoom
//           into exactly that spot; click = full screen.
//   Phone:  there is no mouse "hover". Swipe the picture left/right, the dots show where
//           you are, a tap opens full screen, and there you can pinch to zoom.
export function ImageGallery({
  images,
  name,
  dim = false,
}: {
  images: ProductImage[];
  name: string;
  dim?: boolean; // out of stock: grey picture
}) {
  const [index, setIndex] = useState(0);
  const [zoom, setZoom] = useState<{ x: number; y: number } | null>(null);
  const [viewerOpen, setViewerOpen] = useState(false);
  const count = images.length;

  const next = () => setIndex((i) => (i + 1) % count); // after the last one: back to the first
  const previous = () => setIndex((i) => (i - 1 + count) % count);
  const swipe = useSwipe(next, previous);

  if (count === 0) {
    return (
      <div className="grid aspect-square place-items-center rounded-card bg-page text-body text-muted">
        No image
      </div>
    );
  }

  const current = images[index];

  // Mouse only: where is the pointer inside the picture, in percent? That point stays
  // under the mouse while the picture is scaled (transform-origin).
  function onPointerMove(e: PointerEvent<HTMLButtonElement>) {
    if (e.pointerType !== 'mouse') return;
    const box = e.currentTarget.getBoundingClientRect();
    setZoom({
      x: ((e.clientX - box.left) / box.width) * 100,
      y: ((e.clientY - box.top) / box.height) * 100,
    });
  }

  return (
    <div className="flex flex-col-reverse gap-3 md:flex-row">
      {/* Thumbnails: under the picture on phones, on the left on laptops */}
      {count > 1 && (
        <ul className="flex gap-2 md:flex-col" aria-label="Product images">
          {images.map((img, i) => (
            <li key={img.id}>
              <button
                type="button"
                onClick={() => setIndex(i)}
                onMouseEnter={() => setIndex(i)} // laptop: just point at it, like big stores do
                aria-label={`Show image ${i + 1} of ${count}`}
                aria-current={i === index}
                className={cn(
                  'size-16 overflow-hidden rounded-lg border-2 bg-page',
                  i === index
                    ? 'border-brand-600'
                    : 'border-line hover:border-brand-300',
                )}
              >
                <img src={img.url} alt="" className="size-full object-cover" />
              </button>
            </li>
          ))}
        </ul>
      )}

      <div className="relative flex-1">
        <button
          type="button"
          onClick={() => {
            if (!swipe.wasSwipe()) setViewerOpen(true); // the end of a swipe is not a tap
          }}
          onPointerMove={onPointerMove}
          onPointerLeave={() => setZoom(null)}
          {...swipe.handlers}
          aria-label={`Open image ${index + 1} of ${count} full screen`}
          className="block aspect-square w-full touch-pan-y overflow-hidden rounded-card border border-line bg-surface md:cursor-zoom-in"
        >
          <img
            src={current.url}
            alt={current.alt_text ?? name}
            draggable={false} // or the browser starts dragging the image instead of our swipe
            className={cn(
              'size-full object-contain transition-transform duration-150 motion-reduce:transition-none',
              dim && 'opacity-60 grayscale',
            )}
            style={
              zoom
                ? {
                    transform: `scale(${ZOOM})`,
                    transformOrigin: `${zoom.x}% ${zoom.y}%`,
                  }
                : undefined
            }
          />
        </button>

        {/* Phone: dots instead of thumbnails being the only hint that there are more pictures */}
        {count > 1 && (
          <div
            className="pointer-events-none absolute inset-x-0 bottom-3 flex justify-center gap-1.5 md:hidden"
            aria-hidden="true"
          >
            {images.map((img, i) => (
              <span
                key={img.id}
                className={cn(
                  'size-2 rounded-full',
                  i === index ? 'bg-brand-600' : 'bg-ink/25',
                )}
              />
            ))}
          </div>
        )}
      </div>

      <ImageViewer
        open={viewerOpen}
        onClose={() => setViewerOpen(false)}
        images={images}
        index={index}
        onNext={next}
        onPrevious={previous}
        name={name}
      />
    </div>
  );
}
