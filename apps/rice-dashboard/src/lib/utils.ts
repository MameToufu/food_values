import { clsx, type ClassValue } from 'clsx';
import { twMerge } from 'tailwind-merge';

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function formatPrice(price: number | null | undefined): string {
  if (price === null || price === undefined || Number.isNaN(price)) return 'データなし';
  return `${Math.round(price).toLocaleString()}円`;
}

export function formatDiff(diff: number | null | undefined): string {
  if (diff === null || diff === undefined || Number.isNaN(diff)) return '-';
  if (diff > 0) return `+${diff.toLocaleString()}円`;
  if (diff < 0) return `${diff.toLocaleString()}円`;
  return `±0円`;
}

export function formatRatio(ratio: number | null | undefined): string {
  if (ratio === null || ratio === undefined || Number.isNaN(ratio)) return '-';
  if (ratio > 0) return `+${ratio.toFixed(1)}%`;
  if (ratio < 0) return `${ratio.toFixed(1)}%`;
  return `0.0%`;
}
