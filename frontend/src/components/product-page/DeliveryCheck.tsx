import { useState, type FormEvent } from 'react';
import { friendlyMessage } from '@/api/errors';
import { useDeliveryEstimate } from '@/api/queries';
import { MapPinIcon } from '@/components/ui/icons';
import { cn } from '@/lib/cn';

const KEY = 'shopsphere.pincode'; // remembered, so the next product page checks it at once
const PINCODE = /^[1-9]\d{5}$/; // 6 digits, never starting with 0 — the SAME rule as the server

function savedPincode(): string | null {
  try {
    const value = localStorage.getItem(KEY);
    return value && PINCODE.test(value) ? value : null;
  } catch {
    return null;
  }
}

// Episode 046: "Deliver to: [411039] Check".
// The browser checks the FORMAT at once (no request for "41103"); the server checks it again
// and decides the delivery date, because only the server knows the rules and the stock.
export function DeliveryCheck({ productId }: { productId: number }) {
  const [input, setInput] = useState(() => savedPincode() ?? '');
  const [pincode, setPincode] = useState<string | null>(savedPincode); // the one we asked about
  const [formatError, setFormatError] = useState(false);
  const { data, error, isFetching } = useDeliveryEstimate(productId, pincode);

  function onSubmit(e: FormEvent) {
    e.preventDefault(); // a form, so Enter works too — but no page reload
    if (!PINCODE.test(input)) {
      setFormatError(true);
      return;
    }
    setFormatError(false);
    setPincode(input);
    try {
      localStorage.setItem(KEY, input);
    } catch {
      // not saved: fine, it still works on this page
    }
  }

  return (
    <section aria-labelledby="delivery-title" className="flex flex-col gap-2">
      <h2
        id="delivery-title"
        className="flex items-center gap-1.5 text-body font-bold [&_svg]:size-5"
      >
        <MapPinIcon /> Delivery
      </h2>
      <form onSubmit={onSubmit} noValidate className="flex max-w-sm gap-2">
        <label htmlFor="pincode" className="sr-only">
          Delivery pincode
        </label>
        <input
          id="pincode"
          value={input}
          onChange={(e) => {
            setInput(e.target.value.replace(/\D/g, '').slice(0, 6)); // digits only, at most 6
            setFormatError(false);
          }}
          inputMode="numeric" // phone: the number keyboard
          autoComplete="postal-code"
          placeholder="Enter pincode"
          aria-invalid={formatError}
          aria-describedby="pincode-help"
          className={cn(
            'h-11 min-w-0 flex-1 rounded-lg border bg-surface px-3 text-body tracking-widest outline-none focus:border-brand-600',
            formatError ? 'border-danger-600' : 'border-line',
          )}
        />
        <button
          type="submit"
          className="h-11 rounded-lg px-4 text-body font-semibold text-brand-600 hover:bg-brand-50"
        >
          Check
        </button>
      </form>

      {/* aria-live: a screen reader reads the answer when it arrives */}
      <div id="pincode-help" aria-live="polite" className="text-body">
        {formatError ? (
          <p className="text-danger-600">Enter a valid 6-digit pincode</p>
        ) : isFetching ? (
          <p className="text-muted">Checking {pincode}…</p>
        ) : error ? (
          <p className="text-danger-600">{friendlyMessage(error)}</p>
        ) : data ? (
          <div className="flex flex-col gap-0.5">
            <p
              className={cn(
                'font-semibold',
                data.deliverable ? 'text-success-600' : 'text-danger-600',
              )}
            >
              {data.message}
            </p>
            {data.deliverable && (
              <p className="text-caption text-muted">
                {data.city ? `${data.city} · ` : ''}
                {data.cod_available
                  ? 'Cash on delivery available'
                  : 'Pay online only (no cash on delivery)'}
              </p>
            )}
          </div>
        ) : (
          <p className="text-caption text-muted">
            Check the delivery date for your area
          </p>
        )}
      </div>
    </section>
  );
}
