import { useState } from 'react';
import { useInterval } from './useInterval';

export interface TimeLeft {
  hours: number;
  minutes: number;
  seconds: number;
  done: boolean;
}

// Episode 043: a countdown to a time the SERVER chose (e.g. "deals end at midnight").
//  endsAt      when it ends (from the server)
//  serverTime  the server's clock when it answered
//  receivedAt  the browser's clock when the answer arrived (React Query: dataUpdatedAt)
// A computer clock can be minutes wrong. offset = server clock − browser clock fixes that,
// so every shopper sees the same countdown.
export function useCountdown(
  endsAt: string,
  serverTime: string,
  receivedAt: number,
): TimeLeft {
  const [now, setNow] = useState(() => Date.now());
  const offset = Date.parse(serverTime) - receivedAt;
  const left = Math.max(0, Date.parse(endsAt) - (now + offset)); // derived on every render, never stored

  useInterval(() => setNow(Date.now()), left > 0 ? 1000 : null); // tick every second, stop at zero

  const total = Math.floor(left / 1000);
  return {
    hours: Math.floor(total / 3600),
    minutes: Math.floor((total % 3600) / 60),
    seconds: total % 60,
    done: left === 0,
  };
}
