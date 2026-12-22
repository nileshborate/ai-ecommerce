import { Link } from 'react-router';
import type { Banner } from '@/features/home/banners';
import { CategoryIcon } from '@/features/home/categoryIcons';
import { cn } from '@/lib/cn';

interface HeroSlideProps {
  banner: Banner;
  position: number; // 1, 2, 3 ...
  total: number;
  active: boolean;
}

// Episode 042: ONE banner. The carousel puts all of them side by side in a row.
export function HeroSlide({ banner, position, total, active }: HeroSlideProps) {
  return (
    <div
      role="group"
      aria-roledescription="slide"
      aria-label={`${position} of ${total}: ${banner.title}`}
      inert={!active} // hidden slides: no Tab stop, screen readers skip them
      className={cn(
        'flex w-full shrink-0 items-center justify-between gap-6 bg-gradient-to-r px-6 pt-8 pb-12 text-white md:px-16 md:py-12',
        banner.theme,
      )}
    >
      <div className="max-w-xl">
        <p className="text-caption font-semibold tracking-wide uppercase opacity-90">
          {banner.eyebrow}
        </p>
        <h2 className="mt-1 text-title font-extrabold md:text-display">
          {banner.title}
        </h2>
        <p className="mt-2 text-body opacity-90">{banner.text}</p>
        <Link
          to={banner.to}
          className="mt-5 inline-flex h-11 items-center rounded-lg bg-white px-5 text-sm font-semibold text-ink hover:bg-brand-50"
        >
          {banner.cta}
        </Link>
      </div>
      <div className="hidden size-40 shrink-0 place-items-center rounded-full bg-white/15 md:grid [&_svg]:size-20">
        <CategoryIcon slug={banner.slug} />
      </div>
    </div>
  );
}
