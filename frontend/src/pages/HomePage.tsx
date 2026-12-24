import { Container } from '@/components/layout/Container';
import { CategoryStrip } from '@/components/home/CategoryStrip';
import { HeroCarousel } from '@/components/home/HeroCarousel';
import { OfferStrip } from '@/components/home/OfferStrip';
import { HomeSections } from '@/components/home/HomeSections';

// Episode 042: the real homepage starts here — the "hero" (the first screen a shopper sees).
// Episode 043 adds the product sections below it (deals, best sellers, new arrivals).
export function HomePage() {
  return (
    <Container className="flex flex-col gap-4 py-4 md:gap-6 md:py-6">
      <HeroCarousel />
      <CategoryStrip />
      <OfferStrip />
      <HomeSections />
    </Container>
  );
}
