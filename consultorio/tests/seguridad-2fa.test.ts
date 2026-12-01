import { afterAll, beforeAll, describe, expect, it } from "vitest";
import { eq } from "drizzle-orm";
import { prepararDb } from "./ayuda-db";
import { base32, codigoInvalido, codigoTotp } from "./ayuda-totp";
import type { Db } from "@/lib/db";

/**
 * Punto 3 de la revisión de seguridad: segundo factor con TOTP y códigos de
 * respaldo (plugin twoFactor de Better Auth). Se prueba con las mismas
 * llamadas `auth.api.*` que usan las Server Actions.
 */

process.env.BETTER_AUTH_SECRET = "secreto-de-prueba-solo-para-vitest-0123456789";
process.env.BETTER_AUTH_URL = "http://localhost:3000";
process.env.SEED_DENTISTA_EMAIL = "dentista@consultorio.test";
process.env.SEED_DENTISTA_PASSWORD = "clave-de-prueba-123";

const EMAIL = "dentista@consultorio.test";
const PASSWORD = "clave-de-prueba-123";

let db: Db;
let cerrar: () => Promise<void>;
let uri = "";
let codigos: string[] = [];

beforeAll(async () => {
  const preparada = await prepararDb();
  db = preparada.db;
  cerrar = preparada.cerrar;
  const { sembrar } = await import("@/lib/db/seed");
  await sembrar(db);
});

afterAll(async () => cerrar());

async function auth() {
  return (await import("@/lib/auth")).getAuth();
}

/** Cookies de una respuesta, listas para el encabezado `cookie` de la siguiente. */
function cookiesDe(r: Response): string {
  return r.headers
    .getSetCookie()
    .map((c) => c.split(";")[0]!)
    .filter((c) => !c.endsWith("="))
    .join("; ");
}

async function entrarConContrasena() {
  const r = await (await auth()).api.signInEmail({ body: { email: EMAIL, password: PASSWORD }, asResponse: true });
  return { r, cuerpo: (await r.clone().json()) as { twoFactorRedirect?: boolean; token?: string }, cookie: cookiesDe(r) };
}

describe("activar el segundo factor", () => {
  it("la cuenta del seed empieza sin 2FA y entra solo con contraseña", async () => {
    const { r, cuerpo, cookie } = await entrarConContrasena();
    expect(r.status).toBe(200);
    expect(cuerpo.twoFactorRedirect).toBeUndefined();
    expect(cookie).toContain("better-auth.session_token");
  });

  it("activar pide la contraseña correcta", async () => {
    const { cookie } = await entrarConContrasena();
    await expect(
      (await auth()).api.enableTwoFactor({ body: { password: "otra", method: "totp" }, headers: new Headers({ cookie }) }),
    ).rejects.toMatchObject({ body: { code: "INVALID_PASSWORD" } });
  });

  it("genera el URI y 10 códigos de respaldo, pero no queda activo hasta verificar un código", async () => {
    const { cookie } = await entrarConContrasena();
    const a = await auth();
    const r = await a.api.enableTwoFactor({ body: { password: PASSWORD, method: "totp", issuer: "Consultorio" }, headers: new Headers({ cookie }) });
    if (r.method !== "totp") throw new Error("se esperaba totp");
    uri = r.totpURI;
    codigos = r.backupCodes;
    expect(uri).toMatch(/^otpauth:\/\/totp\/Consultorio:/);
    expect(codigos).toHaveLength(10);

    const { user, twoFactor } = await import("@/lib/db/schema");
    const [u] = await db.select().from(user).where(eq(user.email, EMAIL));
    expect(u!.twoFactorEnabled).toBe(false);

    // Secreto y códigos cifrados en la base: no aparecen en claro.
    const [fila] = await db.select().from(twoFactor).where(eq(twoFactor.userId, u!.id));
    // El URI lleva el secreto en base32; Better Auth guarda el secreto original
    // cifrado. Se comprueban las dos formas.
    const secretoUri = new URL(uri).searchParams.get("secret")!;
    const secretoOriginal = base32(secretoUri).toString("utf8");
    expect(secretoOriginal.length).toBeGreaterThanOrEqual(16);
    expect(fila!.secret).not.toContain(secretoUri);
    expect(fila!.secret).not.toContain(secretoOriginal);
    for (const c of codigos) expect(fila!.backupCodes).not.toContain(c);

    // Un código inválido no lo activa.
    await expect(a.api.verifyTOTP({ body: { code: codigoInvalido(uri) }, headers: new Headers({ cookie }) })).rejects.toMatchObject({
      body: { code: "INVALID_CODE" },
    });
    // El primer código válido lo activa.
    await a.api.verifyTOTP({ body: { code: codigoTotp(uri) }, headers: new Headers({ cookie }) });
    const [despues] = await db.select().from(user).where(eq(user.email, EMAIL));
    expect(despues!.twoFactorEnabled).toBe(true);
  });
});

describe("entrar con el segundo factor activo", () => {
  it("la contraseña sola ya no crea sesión: pide el código", async () => {
    const { r, cuerpo, cookie } = await entrarConContrasena();
    expect(r.status).toBe(200);
    expect(cuerpo.twoFactorRedirect).toBe(true);
    expect(cookie).toContain("better-auth.two_factor");
    expect(cookie).not.toContain("better-auth.session_token");
  });

  it("rechaza un código inválido y acepta el válido", async () => {
    const { cookie } = await entrarConContrasena();
    const a = await auth();
    await expect(a.api.verifyTOTP({ body: { code: codigoInvalido(uri) }, headers: new Headers({ cookie }) })).rejects.toMatchObject({
      body: { code: "INVALID_CODE" },
    });
    const r = await a.api.verifyTOTP({ body: { code: codigoTotp(uri) }, headers: new Headers({ cookie }), asResponse: true });
    expect(r.status).toBe(200);
    expect(cookiesDe(r)).toContain("better-auth.session_token");
  });

  it("sin la cookie del primer paso, un código válido no sirve", async () => {
    const a = await auth();
    await expect(a.api.verifyTOTP({ body: { code: codigoTotp(uri) }, headers: new Headers() })).rejects.toMatchObject({
      body: { code: "INVALID_TWO_FACTOR_COOKIE" },
    });
  });

  it("un código de respaldo sirve una sola vez", async () => {
    const a = await auth();
    const primero = await entrarConContrasena();
    const r = await a.api.verifyBackupCode({ body: { code: codigos[0]! }, headers: new Headers({ cookie: primero.cookie }), asResponse: true });
    expect(r.status).toBe(200);
    expect(cookiesDe(r)).toContain("better-auth.session_token");

    const segundo = await entrarConContrasena();
    await expect(
      a.api.verifyBackupCode({ body: { code: codigos[0]! }, headers: new Headers({ cookie: segundo.cookie }) }),
    ).rejects.toMatchObject({ body: { code: "INVALID_BACKUP_CODE" } });

    // Otro código de respaldo sí funciona.
    const r2 = await a.api.verifyBackupCode({ body: { code: codigos[1]! }, headers: new Headers({ cookie: segundo.cookie }), asResponse: true });
    expect(r2.status).toBe(200);
  });

  it("tras 5 intentos fallidos con la misma cookie hay que volver a empezar", async () => {
    const a = await auth();
    const { cookie } = await entrarConContrasena();
    const malo = codigoInvalido(uri);
    let ultimo: unknown;
    for (let i = 0; i < 6; i++) {
      ultimo = await a.api.verifyTOTP({ body: { code: malo }, headers: new Headers({ cookie }) }).catch((e: unknown) => e);
    }
    expect(ultimo).toMatchObject({ body: { code: expect.stringMatching(/TOO_MANY_ATTEMPTS_REQUEST_NEW_CODE|INVALID_TWO_FACTOR_COOKIE/) } });
    // Ni siquiera un código válido sirve con esa cookie.
    await expect(a.api.verifyTOTP({ body: { code: codigoTotp(uri) }, headers: new Headers({ cookie }) })).rejects.toBeTruthy();
  });
});
