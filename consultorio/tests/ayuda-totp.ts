import { createHmac } from "node:crypto";

/**
 * TOTP (RFC 6238) calculado aparte, como lo haría una app autenticadora, a
 * partir del URI otpauth:// que entrega la app. No usa el código de Better
 * Auth para que la prueba compruebe la compatibilidad real.
 */
const ALFABETO = "ABCDEFGHIJKLMNOPQRSTUVWXYZ234567";

export function base32(texto: string): Buffer {
  let bits = "";
  for (const c of texto.replace(/=+$/, "").toUpperCase()) {
    const v = ALFABETO.indexOf(c);
    if (v < 0) throw new Error(`Carácter base32 inválido: ${c}`);
    bits += v.toString(2).padStart(5, "0");
  }
  const bytes: number[] = [];
  for (let i = 0; i + 8 <= bits.length; i += 8) bytes.push(parseInt(bits.slice(i, i + 8), 2));
  return Buffer.from(bytes);
}

export function codigoTotp(uri: string, ahora = Date.now()): string {
  const url = new URL(uri);
  const clave = base32(url.searchParams.get("secret")!);
  const periodo = Number(url.searchParams.get("period") ?? 30);
  const digitos = Number(url.searchParams.get("digits") ?? 6);
  const contador = Buffer.alloc(8);
  contador.writeBigUInt64BE(BigInt(Math.floor(ahora / 1000 / periodo)));
  const hmac = createHmac(url.searchParams.get("algorithm")?.toLowerCase() === "sha256" ? "sha256" : "sha1", clave)
    .update(contador)
    .digest();
  const inicio = hmac[hmac.length - 1]! & 0x0f;
  const numero = (hmac.readUInt32BE(inicio) & 0x7fffffff) % 10 ** digitos;
  return String(numero).padStart(digitos, "0");
}

/** Un código de 6 dígitos que no es el vigente ni el de las ventanas vecinas. */
export function codigoInvalido(uri: string, ahora = Date.now()): string {
  const validos = new Set([-1, 0, 1].map((d) => codigoTotp(uri, ahora + d * 30_000)));
  for (let n = 0; ; n++) {
    const c = String(n).padStart(6, "0");
    if (!validos.has(c)) return c;
  }
}
