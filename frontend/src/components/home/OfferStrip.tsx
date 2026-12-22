import type { ComponentType } from 'react';
import {
  CardIcon,
  CashIcon,
  ReturnIcon,
  TruckIcon,
} from '@/components/ui/icons';

// Episode 042: the "why shop here" strip. Sample promises for now; the real rules
// (delivery charge, bank offers) arrive with the cart and checkout episodes.
interface Offer {
  icon: ComponentType;
  title: string;
  text: string;
}

const OFFERS: Offer[] = [
  { icon: TruckIcon, title: 'Free delivery', text: 'On orders above ₹499' },
  {
    icon: CardIcon,
    title: '10% instant discount',
    text: 'With selected bank cards',
  },
  { icon: ReturnIcon, title: '7-day easy returns', text: 'No questions asked' },
  { icon: CashIcon, title: 'Cash on delivery', text: 'Pay when it arrives' },
];

export function OfferStrip() {
  return (
    <section
      aria-label="Offers"
      className="grid grid-cols-2 gap-3 lg:grid-cols-4"
    >
      {OFFERS.map(({ icon: Icon, title, text }) => (
        <div
          key={title}
          className="flex flex-col items-start gap-2 rounded-card bg-surface p-4 shadow-card sm:flex-row sm:items-center sm:gap-3"
        >
          <span className="grid size-10 shrink-0 place-items-center rounded-full bg-accent-100 text-accent-600">
            <Icon />
          </span>
          <div>
            <p className="text-body font-semibold">{title}</p>
            <p className="text-caption text-muted">{text}</p>
          </div>
        </div>
      ))}
    </section>
  );
}
