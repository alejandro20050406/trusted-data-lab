import { afterAll, afterEach, beforeAll, describe, expect, it, vi } from "vitest";
import { prepararDb } from "./ayuda-db";
import type { Db } from "@/lib/db";

/**
 * Punto 2 de la revisión de seguridad: límite de 5 intentos de inicio de
 * sesión por minuto por IP, guardado en la base (PGlite aquí, Neon en Vercel).
 */

let cabeceras = new Headers();
vi.mock("next/headers", () => ({ headers: async () => cabeceras, cookies: async () => ({ getAll: () => [], get: () => undefined, set: () => {}, toString: () => cabeceras.get("cookie") ?? "" }) }));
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
const BUENA = "clave-de-prueba-123";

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

afterEach(() => {
  vi.useRealTimers();
});

function formulario(email: string, password: string) {
  const f = new FormData();
  f.set("email", email);
  f.set("password", password);
  return f;
}

/** Corre la Server Action y devuelve el error o "REDIRECT:/" si entró. */
async function entrar(password: string): Promise<string> {
  const { iniciarSesion } = await import("@/app/login/acciones");
  try {
    const r = await iniciarSesion({ error: null, email: "" }, formulario(EMAIL, password));
    return r.error ?? "";
  } catch (e) {
    return (e as Error).message;
  }
}

describe("ipDelCliente", () => {
  it("acepta x-forwarded-for con una sola IP", async () => {
    const { ipDelCliente } = await import("@/lib/limite-intentos");
    expect(ipDelCliente(new Headers({ "x-forwarded-for": "203.0.113.7" }), false)).toBe("203.0.113.7");
  });

  it("rechaza una cadena con varias IP, que puede traer una falsificada", async () => {
    const { ipDelCliente } = await import("@/lib/limite-intentos");
    expect(ipDelCliente(new Headers({ "x-forwarded-for": "1.2.3.4, 203.0.113.7" }), false)).toBeNull();
  });

  it("rechaza valores que no son IP", async () => {
    const { ipDelCliente } = await import("@/lib/limite-intentos");
    expect(ipDelCliente(new Headers({ "x-forwarded-for": "localhost" }), false)).toBeNull();
    expect(ipDelCliente(new Headers(), false)).toBeNull();
  });

  it("agrupa IPv6 por su /64 y convierte las IPv4 mapeadas", async () => {
    const { ipDelCliente } = await import("@/lib/limite-intentos");
    const a = ipDelCliente(new Headers({ "x-forwarded-for": "2001:db8:1:2:aaaa::1" }), false);
    const b = ipDelCliente(new Headers({ "x-forwarded-for": "2001:db8:1:2:bbbb::9" }), false);
    expect(a).toBe("2001:0db8:0001:0002::/64");
    expect(b).toBe(a);
    expect(ipDelCliente(new Headers({ "x-forwarded-for": "::ffff:198.51.100.4" }), false)).toBe("198.51.100.4");
  });

  it("sin proxy, en desarrollo usa localhost", async () => {
    const { ipDelCliente } = await import("@/lib/limite-intentos");
    expect(ipDelCliente(new Headers(), true)).toBe("127.0.0.1");
  });
});

describe("consumirIntento", () => {
  it("permite 5 por minuto, rechaza el 6.º y se abre al pasar la ventana", async () => {
    const { consumirIntento, LIMITE_LOGIN } = await import("@/lib/limite-intentos");
    const t0 = 1_800_000_000_000;
    for (let i = 0; i < 5; i++) expect((await consumirIntento("prueba|a", LIMITE_LOGIN, db, t0 + i)).permitido).toBe(true);
    const sexto = await consumirIntento("prueba|a", LIMITE_LOGIN, db, t0 + 10_000);
    expect(sexto).toEqual({ permitido: false, reintentarEn: 50 });
    expect((await consumirIntento("prueba|b", LIMITE_LOGIN, db, t0 + 10_000)).permitido).toBe(true);
    expect((await consumirIntento("prueba|a", LIMITE_LOGIN, db, t0 + 60_000)).permitido).toBe(true);
  });

  it("los intentos simultáneos no rebasan el límite", async () => {
    const { consumirIntento, LIMITE_LOGIN } = await import("@/lib/limite-intentos");
    const t = 1_900_000_000_000;
    const r = await Promise.all(Array.from({ length: 12 }, () => consumirIntento("prueba|paralelo", LIMITE_LOGIN, db, t)));
    expect(r.filter((x) => x.permitido)).toHaveLength(5);
  });
});

describe("formulario de inicio de sesión (Server Action)", () => {
  it("tras 5 contraseñas incorrectas rechaza el 6.º intento aunque sea correcto, y vuelve a funcionar tras la ventana", async () => {
    cabeceras = new Headers({ "x-forwarded-for": "198.51.100.20" });
    vi.useFakeTimers({ toFake: ["Date"] });
    const inicio = new Date("2027-01-04T15:00:00Z");
    vi.setSystemTime(inicio);

    for (let i = 0; i < 5; i++) expect(await entrar("incorrecta")).toBe("El correo o la contraseña no coinciden.");
    expect(await entrar(BUENA)).toMatch(/^Demasiados intentos seguidos\. Espera \d+ segundos/);

    // Otra IP no queda bloqueada.
    cabeceras = new Headers({ "x-forwarded-for": "198.51.100.21" });
    expect(await entrar(BUENA)).toBe("REDIRECT:/");

    cabeceras = new Headers({ "x-forwarded-for": "198.51.100.20" });
    vi.setSystemTime(new Date(inicio.getTime() + 61_000));
    expect(await entrar(BUENA)).toBe("REDIRECT:/");
  });

  it("un inicio correcto reinicia el contador", async () => {
    cabeceras = new Headers({ "x-forwarded-for": "198.51.100.30" });
    for (let i = 0; i < 4; i++) await entrar("incorrecta");
    expect(await entrar(BUENA)).toBe("REDIRECT:/");
    for (let i = 0; i < 4; i++) expect(await entrar("incorrecta")).toBe("El correo o la contraseña no coinciden.");
  });
});

describe("rutas HTTP de Better Auth", () => {
  async function peticion(ruta: string, ip: string, cuerpo?: object) {
    const { getAuth } = await import("@/lib/auth");
    return getAuth().handler(
      new Request(`http://localhost:3000/api/auth${ruta}`, {
        method: cuerpo ? "POST" : "GET",
        headers: { "content-type": "application/json", origin: "http://localhost:3000", "x-forwarded-for": ip },
        body: cuerpo ? JSON.stringify(cuerpo) : undefined,
      }),
    );
  }

  it("login, cambio de contraseña y 2FA no existen por HTTP: solo por las Server Actions con límite", async () => {
    for (const ruta of ["/sign-in/email", "/change-password", "/two-factor/verify-totp", "/two-factor/verify-backup-code", "/two-factor/disable"]) {
      const r = await peticion(ruta, "192.0.2.40", { email: EMAIL, password: BUENA, code: "000000" });
      expect(r.status, ruta).toBe(404);
    }
    // auth.api (lo que usan las Server Actions) sigue funcionando.
    const { getAuth } = await import("@/lib/auth");
    const r = await getAuth().api.signInEmail({ body: { email: EMAIL, password: BUENA }, asResponse: true });
    expect(r.status).toBe(200);
  });

  it("el límite general de Better Auth (100/min) cuenta en la base, no en memoria", async () => {
    vi.useFakeTimers({ toFake: ["Date"] });
    vi.setSystemTime(new Date("2027-02-01T15:00:00Z"));
    for (let i = 0; i < 100; i++) expect((await peticion("/get-session", "192.0.2.50")).status).not.toBe(429);
    expect((await peticion("/get-session", "192.0.2.50")).status).toBe(429);
    const { rateLimit } = await import("@/lib/db/schema");
    const filas = await db.select().from(rateLimit);
    expect(filas.some((f) => f.key.includes("192.0.2.50"))).toBe(true);
  });
});
