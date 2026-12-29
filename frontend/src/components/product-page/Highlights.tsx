import { CheckIcon } from '@/components/ui/icons';

// Episode 047: 3–8 short bullet points — what most shoppers want to know in 5 seconds.
export function Highlights({ items }: { items: string[] }) {
  if (items.length === 0) return null; // older products have none: show nothing

  return (
    <section aria-labelledby="highlights-title" className="flex flex-col gap-2">
      <h2 id="highlights-title" className="text-body font-bold">
        Highlights
      </h2>
      <ul className="flex flex-col gap-1.5">
        {items.map((item) => (
          <li key={item} className="flex gap-2 text-body">
            <span className="mt-0.5 shrink-0 text-success-600 [&_svg]:size-5">
              <CheckIcon />
            </span>
            {item}
          </li>
        ))}
      </ul>
    </section>
  );
}
