import { afterAll, beforeAll, describe, expect, it, vi } from "vitest";
import { eq } from "drizzle-orm";
import { prepararDb } from "./ayuda-db";
import { codigoTotp } from "./ayuda-totp";
import type { Db } from "@/lib/db";

/**
 * Server Actions de Más > Seguridad (punto 3 de la revisión de seguridad):
 * límite de intentos de contraseña por cuenta y cierre de las demás sesiones
 * al activar el segundo factor.
 */

let cabeceras = new Headers();
vi.mock("next/headers", () => ({
  headers: async () => cabeceras,
  cookies: async () => ({ toString: () => cabeceras.get("cookie") ?? "", get: () => undefined, getAll: () => [], set: () => {} }),
}));
vi.mock("next/navigation", () => ({
  redirect: (url: string) => {
    throw new Error(`REDIRECT:${url}`);
  },
}));

process.env.BETTER_AUTH_SECRET = "secreto-de-prueba-solo-para-vitest-0123456789";
process.env.BETTER_AUTH_URL = "http://localhost:3000";
process.env.SEED_DENTISTA_EMAIL = "dentista@consultorio.test";
process.env.SEED_DENTISTA_PASSWORD = "clave-de-prueba-123";

const EMAIL = "dentista@consultorio.test";
const PASSWORD = "clave-de-prueba-123";

let db: Db;
let cerrar: () => Promise<void>;

beforeAll(async () => {
  const preparada = await prepararDb();
  db = preparada.db;
  cerrar = preparada.cerrar;
  const { sembrar } = await import("@/lib/db/seed");
  await sembrar(db);
});

afterAll(async () => cerrar());

/** Inicia sesión y devuelve la cookie de esa sesión. */
async function nuevaSesion(): Promise<string> {
  const { getAuth } = await import("@/lib/auth");
  const r = await getAuth().api.signInEmail({ body: { email: EMAIL, password: PASSWORD }, asResponse: true });
  return r.headers
    .getSetCookie()
    .map((c) => c.split(";")[0]!)
    .filter((c) => c.includes("session_token"))
    .join("; ");
}

async function sesionesDeLaCuenta() {
  const { session, user } = await import("@/lib/db/schema");
  const [u] = await db.select().from(user).where(eq(user.email, EMAIL));
  return db.select().from(session).where(eq(session.userId, u!.id));
}

describe("límite de contraseña en Más > Seguridad", () => {
  it("tras 5 contraseñas incorrectas rechaza la 6.ª aunque sea correcta", async () => {
    cabeceras = new Headers({ cookie: await nuevaSesion(), "x-forwarded-for": "198.51.100.60" });
    const { iniciarActivacion } = await import("@/app/(app)/mas/seguridad/acciones");
    for (let i = 0; i < 5; i++) {
      expect(await iniciarActivacion("incorrecta")).toEqual({ ok: false, error: "La contraseña no es correcta." });
    }
    const sexta = await iniciarActivacion(PASSWORD);
    expect(sexta.ok).toBe(false);
    expect(!sexta.ok && sexta.error).toMatch(/^Demasiados intentos seguidos/);
  });

  it("el límite es por cuenta: cambiar de IP no lo reinicia", async () => {
    cabeceras = new Headers({ cookie: await nuevaSesion(), "x-forwarded-for": "198.51.100.61" });
    const { desactivarSegundoFactor } = await import("@/app/(app)/mas/seguridad/acciones");
    const r = await desactivarSegundoFactor("incorrecta");
    expect(!r.ok && r.error).toMatch(/^Demasiados intentos seguidos/);
  });
});

describe("activar 2FA cierra las demás sesiones", () => {
  it("solo queda la sesión nueva del equipo que lo activó", async () => {
    const { reiniciarIntentos, claveLimite } = await import("@/lib/limite-intentos");
    const { user } = await import("@/lib/db/schema");
    const [u] = await db.select().from(user).where(eq(user.email, EMAIL));
    await reiniciarIntentos(claveLimite("contrasena", u!.id), db);

    const otroEquipo = await nuevaSesion();
    const esteEquipo = await nuevaSesion();
    const antes = await sesionesDeLaCuenta();
    expect(antes.length).toBeGreaterThanOrEqual(2);

    cabeceras = new Headers({ cookie: esteEquipo, "x-forwarded-for": "198.51.100.62" });
    const { iniciarActivacion, confirmarActivacion } = await import("@/app/(app)/mas/seguridad/acciones");
    const inicio = await iniciarActivacion(PASSWORD);
    if (!inicio.ok) throw new Error(inicio.error);
    expect(await confirmarActivacion(codigoTotp(inicio.uri))).toEqual({ ok: true });

    const despues = await sesionesDeLaCuenta();
    expect(despues).toHaveLength(1);
    const idsAntes = new Set(antes.map((s) => s.id));
    expect(idsAntes.has(despues[0]!.id)).toBe(false);

    // La cookie del otro equipo ya no abre sesión.
    const { getAuth } = await import("@/lib/auth");
    expect(await getAuth().api.getSession({ headers: new Headers({ cookie: otroEquipo }) })).toBeNull();
  });
});
