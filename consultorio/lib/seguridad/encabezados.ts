/**
 * Encabezados de seguridad de la app (punto 1 de la revisión de seguridad).
 *
 * - Los encabezados fijos se aplican a todas las rutas desde `next.config.ts`.
 * - La Content-Security-Policy lleva un nonce distinto en cada petición, así
 *   que la arma `proxy.ts` con `construirCsp` (guía de CSP de Next 16).
 *
 * Este módulo no importa nada de Next ni de Node para poder usarse en
 * `next.config.ts`, en `proxy.ts` y en las pruebas.
 */

export interface Encabezado {
  key: string;
  value: string;
}

/**
 * La cámara la usa el escaneo de archivos (`<input capture>`): se permite solo
 * para el propio origen. Lo demás que la app no usa queda apagado.
 */
export const PERMISSIONS_POLICY = ["camera=(self)", "microphone=()", "geolocation=()", "payment=()", "usb=()"].join(", ");

export function encabezadosFijos(produccion: boolean): Encabezado[] {
  const lista: Encabezado[] = [
    { key: "X-Frame-Options", value: "DENY" },
    { key: "X-Content-Type-Options", value: "nosniff" },
    { key: "Referrer-Policy", value: "strict-origin-when-cross-origin" },
    { key: "Permissions-Policy", value: PERMISSIONS_POLICY },
  ];
  // Solo en producción: en http://localhost el navegador lo ignora y no aporta.
  if (produccion) lista.push({ key: "Strict-Transport-Security", value: "max-age=63072000; includeSubDomains" });
  return lista;
}

/**
 * Origen del bucket R2. La galería carga fotos con una redirección a una URL
 * firmada de R2 (img-src) y el navegador sube los archivos con PUT directo al
 * bucket (connect-src). La cuenta solo puede tener letras y números para que
 * no se cuele nada raro en el encabezado.
 */
export function origenR2(cuenta: string | undefined): string | null {
  if (!cuenta || !/^[a-z0-9]+$/i.test(cuenta)) return null;
  return `https://${cuenta.toLowerCase()}.r2.cloudflarestorage.com`;
}

export interface OpcionesCsp {
  nonce: string;
  desarrollo: boolean;
  r2: string | null;
}

/**
 * Content-Security-Policy de las páginas.
 *
 * - Scripts: solo los que llevan el nonce de la petición; `'strict-dynamic'`
 *   deja que esos scripts carguen los fragmentos de Next. `'unsafe-eval'` solo
 *   en desarrollo (React lo usa para reconstruir pilas de error).
 * - Estilos: `'unsafe-inline'`, porque React pone atributos `style` (barras de
 *   avance, Recharts, Radix) y un nonce no cubre atributos. El riesgo de
 *   inyectar CSS es mucho menor que el de inyectar scripts, que sí quedan
 *   cerrados.
 * - Imágenes: el propio sitio, `data:` (íconos SVG en CSS) y R2.
 */
export function construirCsp({ nonce, desarrollo, r2 }: OpcionesCsp): string {
  const externos = r2 ? ` ${r2}` : "";
  const directivas = [
    "default-src 'self'",
    `script-src 'self' 'nonce-${nonce}' 'strict-dynamic'${desarrollo ? " 'unsafe-eval'" : ""}`,
    "style-src 'self' 'unsafe-inline'",
    `img-src 'self' data:${externos}`,
    "font-src 'self'",
    // En desarrollo, la recarga en caliente usa WebSocket.
    `connect-src 'self'${externos}${desarrollo ? " ws:" : ""}`,
    "worker-src 'self'",
    "manifest-src 'self'",
    "object-src 'none'",
    "base-uri 'self'",
    "form-action 'self'",
    "frame-ancestors 'none'",
  ];
  return directivas.join("; ");
}

/** Nonce de 128 bits en base64, nuevo en cada petición. */
export function generarNonce(): string {
  const bytes = new Uint8Array(16);
  crypto.getRandomValues(bytes);
  let binario = "";
  for (const b of bytes) binario += String.fromCharCode(b);
  return btoa(binario);
}
