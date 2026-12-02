/**
 * Límite de intentos de inicio de sesión y de código 2FA (punto 2 de la
 * revisión de seguridad).
 *
 * Better Auth trae su propio límite, pero solo lo aplica a las peticiones
 * HTTP a /api/auth/*. El formulario de login de la app usa Server Actions que
 * llaman a `auth.api.*` directamente y se lo saltan, así que aquí se aplica el
 * mismo límite con la misma tabla (`rate_limit`, en Neon).
 *
 * Regla: 5 intentos por minuto por IP. La dentista se equivoca, como mucho,
 * un par de veces seguidas; 5 le da margen y deja a un atacante en 7 200
 * contraseñas por día por IP, contra miles por segundo sin límite. Un intento
 * correcto reinicia el contador.
 */
import "server-only";
import { randomUUID } from "node:crypto";
import { isIP } from "node:net";
import { eq, sql } from "drizzle-orm";
import { getDb, type Db } from "@/lib/db";
import { rateLimit } from "@/lib/db/schema";

export interface Regla {
  max: number;
  ventanaSegundos: number;
}

export const LIMITE_LOGIN: Regla = { max: 5, ventanaSegundos: 60 };

export interface Resultado {
  permitido: boolean;
  /** Segundos que faltan para que se abra la ventana, si no se permitió. */
  reintentarEn: number;
}

/** Cubeta común cuando no hay una IP confiable: falla cerrado, no abierto. */
export const SIN_IP = "sin-ip";

/**
 * IP del cliente para el límite. En Vercel, `x-forwarded-for` lo pone la
 * plataforma con la IP pública del cliente y reescribe el que mande el
 * navegador. Igual que Better Auth, solo se acepta si trae un único valor
 * válido: una cadena con varias IP puede traer una falsificada a la izquierda.
 * Las IPv6 se agrupan por su /64, porque un solo equipo suele tener muchas.
 */
export function ipDelCliente(cabeceras: Headers, desarrollo = process.env.NODE_ENV !== "production"): string | null {
  const valor = cabeceras.get("x-forwarded-for");
  if (valor) {
    const partes = valor
      .split(",")
      .map((p) => p.trim())
      .filter(Boolean);
    if (partes.length === 1) {
      const ip = partes[0]!;
      const version = isIP(ip);
      if (version === 4) return ip;
      if (version === 6) return prefijoIpv6(ip);
    }
  }
  // Sin proxy delante (next dev, Playwright) no hay encabezado.
  return desarrollo ? "127.0.0.1" : null;
}

function prefijoIpv6(ip: string): string {
  const mapeada = /^::ffff:(\d+\.\d+\.\d+\.\d+)$/i.exec(ip);
  if (mapeada) return mapeada[1]!;
  const [izq = "", der = ""] = ip.toLowerCase().split("::");
  const a = izq ? izq.split(":") : [];
  const b = der ? der.split(":") : [];
  const grupos = ip.includes("::") ? [...a, ...Array(8 - a.length - b.length).fill("0"), ...b] : a;
  return `${grupos.slice(0, 4).map((g) => g.padStart(4, "0")).join(":")}::/64`;
}

/**
 * Clave del contador. Login y código se cuentan por IP; las acciones de Más >
 * Seguridad que piden la contraseña con una sesión ya abierta, por cuenta
 * (quien tenga una sesión robada no debe poder probar contraseñas sin tope).
 */
export function claveLimite(accion: "login" | "segundo-factor" | "contrasena", id: string | null): string {
  // Prefijo propio para no chocar con las claves que escribe Better Auth.
  return `app:${accion}|${id ?? SIN_IP}`;
}

/**
 * Cuenta un intento y dice si se permite, en una sola sentencia atómica: dos
 * peticiones simultáneas no pueden leer el mismo contador viejo. Aquí
 * `last_request` guarda el inicio de la ventana; Better Auth borra la fila
 * cuando pasa la ventana más larga que conoce.
 */
export async function consumirIntento(clave: string, regla: Regla, db: Db = getDb(), ahora = Date.now()): Promise<Resultado> {
  const inicioVentana = ahora - regla.ventanaSegundos * 1000;
  const vencida = sql`${rateLimit.lastRequest} <= ${inicioVentana}`;
  const [fila] = await db
    .insert(rateLimit)
    .values({ id: randomUUID(), key: clave, count: 1, lastRequest: ahora })
    .onConflictDoUpdate({
      target: rateLimit.key,
      set: {
        count: sql`case when ${vencida} then 1 else ${rateLimit.count} + 1 end`,
        lastRequest: sql`case when ${vencida} then ${ahora} else ${rateLimit.lastRequest} end`,
      },
    })
    .returning({ count: rateLimit.count, lastRequest: rateLimit.lastRequest });
  if (!fila || fila.count <= regla.max) return { permitido: true, reintentarEn: 0 };
  const reintentarEn = Math.max(1, Math.ceil((Number(fila.lastRequest) + regla.ventanaSegundos * 1000 - ahora) / 1000));
  return { permitido: false, reintentarEn };
}

/** Después de un intento correcto, el contador vuelve a cero. */
export async function reiniciarIntentos(clave: string, db: Db = getDb()): Promise<void> {
  await db.delete(rateLimit).where(eq(rateLimit.key, clave));
}

export function mensajeLimite(r: Resultado): string {
  const minutos = r.reintentarEn > 60 ? ` ${Math.ceil(r.reintentarEn / 60)} minutos` : ` ${r.reintentarEn} segundos`;
  return `Demasiados intentos seguidos. Espera${minutos} y vuelve a intentarlo.`;
}
