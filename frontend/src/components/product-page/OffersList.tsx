import { useProductOffers } from '@/api/queries';
import { TagIcon } from '@/components/ui/icons';
import { Skeleton } from '@/components/ui/Skeleton';
import { formatPrice } from '@/lib/format';

// Episode 046: "Available offers". The server decides which offers apply (GET .../offers).
// Offers are EXTRA information: if that request fails we show nothing, the shopper can still buy.
export function OffersList({ productId }: { productId: number }) {
  const { data: offers, isPending, isError } = useProductOffers(productId);

  if (isError || offers?.length === 0) return null;

  return (
    <section aria-labelledby="offers-title" className="flex flex-col gap-2">
      <h2 id="offers-title" className="text-body font-bold">
        Available offers
      </h2>
      {isPending ? (
        <div className="flex flex-col gap-2" aria-hidden="true">
          <Skeleton className="h-5 w-4/5" />
          <Skeleton className="h-5 w-3/5" />
        </div>
      ) : (
        <ul className="flex flex-col gap-2">
          {offers.map((offer) => (
            <li key={offer.kind} className="flex gap-2 text-body">
              <span className="mt-0.5 shrink-0 text-success-600 [&_svg]:size-5">
                <TagIcon />
              </span>
              <span>
                <span className="font-semibold">{offer.title}:</span>{' '}
                {offer.detail}
                {offer.you_save && Number(offer.you_save) > 0 && (
                  <span className="ml-1 font-semibold text-success-600">
                    (save {formatPrice(offer.you_save)})
                  </span>
                )}
              </span>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
