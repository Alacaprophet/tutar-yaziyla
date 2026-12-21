export type Harf = 'kucuk' | 'buyuk' | 'baslik';
export type ParaBirimi = 'TRY' | 'USD' | 'EUR' | 'GBP' | (string & {}) | [ad: string, altBirim: string];

export interface TutarSecenekleri {
  paraBirimi?: ParaBirimi;
  /** "TL" / "Kr" gibi kısa adlar */
  kisa?: boolean;
  harf?: Harf;
  /** Kelimeler arası ayraç; bitişik yazım için "" */
  ayrac?: string;
  /** Kuruş 0 ise "sıfır kuruş" yaz */
  sifirKurus?: boolean;
}

export interface FaturaSecenekleri {
  paraBirimi?: ParaBirimi;
  harf?: Harf;
  /** Varsayılan: "Yalnız: " */
  onEk?: string;
}

export function sayiYaziyla(n: number | bigint | string): string;
export function tutarYaziyla(tutar: number | bigint | string, secenekler?: TutarSecenekleri): string;
export function faturaYaziyla(tutar: number | bigint | string, secenekler?: FaturaSecenekleri): string;
/** Number.MAX_SAFE_INTEGER'ı aşan sonuçlar bigint döner. */
export function yazidanSayiya(metin: string): number | bigint;

export function trBuyuk(metin: string): string;
export function trKucuk(metin: string): string;
export function trBaslik(metin: string): string;

export const PARA_BIRIMLERI: Readonly<Record<string, readonly [string, string, string, string]>>;
