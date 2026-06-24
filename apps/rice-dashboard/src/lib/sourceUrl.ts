const ESTAT_SOURCE_ORIGIN = 'https://www.e-stat.go.jp';

export function safeEstatSourceUrl(sourceUrl: string): string | null {
  try {
    const url = new URL(sourceUrl);
    if (url.protocol !== 'https:' || url.origin !== ESTAT_SOURCE_ORIGIN) {
      return null;
    }
    return url.toString();
  } catch {
    return null;
  }
}
