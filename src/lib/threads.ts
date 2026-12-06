/** The hard ceiling on scan threads, independent of the machine. */
export const MAX_SCAN_THREADS = 20;

/**
 * The usable thread cap for a machine: the lesser of its logical cores and the
 * hard ceiling, so a powerful workstation and a small laptop both stay within
 * their means. Any value that is not a finite positive core count falls back
 * to four cores, the app and engine default.
 */
export function machineThreadCap(hardwareConcurrency?: number, hardLimit: number = MAX_SCAN_THREADS): number {
  const cores = typeof hardwareConcurrency === "number" && Number.isFinite(hardwareConcurrency) && hardwareConcurrency > 0 ? hardwareConcurrency : 4;
  return Math.max(1, Math.min(cores, hardLimit));
}
