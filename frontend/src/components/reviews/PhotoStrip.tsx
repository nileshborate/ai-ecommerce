import { useState } from 'react';
import { ImageViewer } from '@/components/product-page/ImageViewer';
import { cn } from '@/lib/cn';
import { mediaUrl } from '@/lib/media';

interface StripPhoto {
  id: number;
  url: string;
}

// Episode 050: a row of small square photos. A click opens the SAME full-screen viewer
// as the product pictures (Episode 046): ← → keys, swipe, Escape.
export function PhotoStrip({
  photos,
  label, // "Customer photos" or "Photos from Asha K."
  size = 'md',
  max, // show only the first N (+ "+3" on the last one)
}: {
  photos: StripPhoto[];
  label: string;
  size?: 'sm' | 'md';
  max?: number;
}) {
  const [index, setIndex] = useState<number | null>(null);
  const images = photos.map((p) => ({ url: mediaUrl(p.url), alt_text: label }));
  const shown = max ? photos.slice(0, max) : photos;
  const hidden = photos.length - shown.length;

  return (
    <>
      <ul className="flex flex-wrap gap-2" aria-label={label}>
        {shown.map((photo, i) => (
          <li key={photo.id}>
            <button
              type="button"
              onClick={() => setIndex(i)}
              aria-label={`${label}: photo ${i + 1} of ${photos.length}`}
              className={cn(
                'relative overflow-hidden rounded-lg border border-line bg-page hover:border-brand-600',
                size === 'sm' ? 'size-16' : 'size-20 md:size-24',
              )}
            >
              <img
                src={mediaUrl(photo.url)}
                alt=""
                loading="lazy" // photos further down load only when you scroll to them
                className="size-full object-cover"
              />
              {hidden > 0 && i === shown.length - 1 && (
                <span className="absolute inset-0 grid place-items-center bg-ink/60 text-body font-bold text-white">
                  +{hidden}
                </span>
              )}
            </button>
          </li>
        ))}
      </ul>
      <ImageViewer
        open={index !== null}
        onClose={() => setIndex(null)}
        images={images}
        index={index ?? 0}
        onNext={() => setIndex((i) => ((i ?? 0) + 1) % images.length)}
        onPrevious={() =>
          setIndex((i) => ((i ?? 0) - 1 + images.length) % images.length)
        }
        name={label}
      />
    </>
  );
}
