// Episode 042: the hero banners. Plain data, so the carousel only knows HOW to show
// a banner, not WHAT is on it. Later the admin panel can serve this list from the API
// and the carousel does not change at all.
export interface Banner {
  id: string;
  eyebrow: string; // the small label above the headline
  title: string;
  text: string;
  cta: string; // "call to action": the button text
  to: string; // where the button goes
  slug: string; // category slug, used for the big icon on the right
  theme: string; // full Tailwind class names (Tailwind only finds classes written out in full)
}

export const BANNERS: Banner[] = [
  {
    id: 'audio-days',
    eyebrow: 'Big Audio Days',
    title: 'Earbuds & headphones up to 40% off',
    text: 'Top brands, fast delivery, 7-day easy returns.',
    cta: 'Shop audio',
    to: '/c/audio',
    slug: 'audio',
    theme: 'from-brand-800 to-brand-500',
  },
  {
    id: 'back-to-school',
    eyebrow: 'Back to school',
    title: 'Stationery from ₹49',
    text: 'Notebooks, pens and everything for the new term.',
    cta: 'Shop stationery',
    to: '/c/stationery',
    slug: 'stationery',
    theme: 'from-accent-600 to-accent-400',
  },
  {
    id: 'fitness-week',
    eyebrow: 'Fitness week',
    title: 'Start strong in 2027',
    text: 'Yoga mats, dumbbells and more for your home workout.',
    cta: 'Shop fitness',
    to: '/c/sports-fitness',
    slug: 'sports-fitness',
    theme: 'from-success-600 to-emerald-400',
  },
  {
    id: 'new-fashion',
    eyebrow: 'Just arrived',
    title: 'The winter fashion edit',
    text: 'Fresh styles for every day, every budget.',
    cta: 'Shop fashion',
    to: '/c/fashion',
    slug: 'fashion',
    theme: 'from-fuchsia-700 to-pink-500',
  },
];
