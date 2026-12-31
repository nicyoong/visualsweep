export const APP_NAME = "VisualSweep";
export const APP_VERSION = "1.0.0";

/** The Keygen licensing service endpoint we call. Public, not secret. */
export const KEYGEN_API = "https://api.keygen.sh";

/** The one-time purchase price, displayed on marketing pages. */
export const PRICE = "RM59";

export function windowTitle(page: string): string {
  return `${APP_NAME} - ${page}`;
}
