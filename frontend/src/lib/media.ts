import { config } from './config';

// Episode 050: the API sends "/media/reviews/ab12….jpg". In development the Vite proxy
// sends /media to FastAPI. In production (Episode 178) the API will send a full CDN
// address ("https://…"): then it is used as it is.
export function mediaUrl(url: string): string {
  return /^https?:\/\//.test(url) ? url : `${config.apiOrigin}${url}`;
}
