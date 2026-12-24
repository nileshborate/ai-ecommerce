import type { ComponentType } from 'react';
import {
  BookIcon,
  BoxIcon,
  DumbbellIcon,
  HeadphonesIcon,
  KeyboardIcon,
  KitchenIcon,
  LeafIcon,
  PenIcon,
  PhoneIcon,
  ShirtIcon,
} from '@/components/ui/icons';

// Episode 042: the backend stores categories (name + slug) but no pictures.
// The slug is stable, so the frontend maps slug → icon. A new category the admin adds
// later still works: it simply gets the box icon until we give it its own.
const ICONS: Record<string, ComponentType> = {
  electronics: PhoneIcon,
  stationery: PenIcon,
  fashion: ShirtIcon,
  'home-kitchen': KitchenIcon,
  books: BookIcon,
  'sports-fitness': DumbbellIcon,
  audio: HeadphonesIcon,
  'computer-accessories': KeyboardIcon,
  headphones: HeadphonesIcon, // Episode 043: the slugs we saw in EP042's recording
  garden: LeafIcon,
};

export function CategoryIcon({ slug }: { slug: string }) {
  const Icon = ICONS[slug] ?? BoxIcon;
  return <Icon />;
}
