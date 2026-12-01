"use server";

import { headers } from "next/headers";
import { APIError } from "better-auth/api";
import { z } from "zod";
import { getAuth, NOMBRE_EMISOR_TOTP } from "@/lib/auth";
import { conservarSoloSesionMasReciente, requireSession } from "@/lib/sesion";
import { claveLimite, consumirIntento, ipDelCliente, LIMITE_LOGIN, mensajeLimite, reiniciarIntentos } from "@/lib/limite-intentos";

/**
 * Activar y administrar el segundo factor (punto 3 de la revisión de
 * seguridad). Cada acción pide la sesión; las que cambian el segundo factor
 * piden también la contraseña.
 *
 * Activar y desactivar rotan la sesión (Better Auth borra la anterior), así
 * que aquí no se usa revalidatePath: volvería a dibujar la página con la
 * cookie vieja. El cliente llama a router.refresh() cuando ya tiene la nueva.
 */

export type Respuesta<T = object> = ({ ok: true } & T) | { ok: false; error: string };

const contrasena = z.string().min(1, { error: "Escribe tu contraseña." }).max(256);
const codigoTotp = z
  .string()
  .transform((s) => s.replace(/\s+/g, ""))
  .pipe(z.string().regex(/^\d{6}$/, { error: "El código tiene 6 dígitos." }));

/**
 * Las acciones que revisan la contraseña con una sesión abierta llevan su
 * propio límite por cuenta (5 por minuto). Las llamadas a `auth.api.*` desde
 * el servidor no pasan por el límite de Better Auth.
 */
async function conLimiteDeContrasena<T>(userId: string, fn: () => Promise<Respuesta<T>>): Promise<Respuesta<T>> {
  const clave = claveLimite("contrasena", userId);
  const limite = await consumirIntento(clave, LIMITE_LOGIN);
  if (!limite.permitido) return { ok: false, error: mensajeLimite(limite) };
  const r = await fn();
  if (r.ok) await reiniciarIntentos(clave);
  return r;
}

function mensajeError(error: unknown): string {
  if (error instanceof APIError) {
    const codigo = (error.body as { code?: string } | undefined)?.code ?? "";
    if (codigo === "INVALID_PASSWORD") return "La contraseña no es correcta.";
    if (codigo === "INVALID_CODE") return "El código no es válido. Revisa que sea el más reciente.";
    if (codigo === "ACCOUNT_TEMPORARILY_LOCKED") return "Hubo muchos códigos incorrectos. Espera 15 minutos.";
    return "No se pudo completar. Vuelve a intentarlo.";
  }
  throw error;
}

/** Paso 1: genera el secreto y los códigos de respaldo. Aún no queda activo. */
export async function iniciarActivacion(password: string): Promise<Respuesta<{ uri: string; clave: string; codigos: string[] }>> {
  const sesion = await requireSession();
  const datos = contrasena.safeParse(password);
  if (!datos.success) return { ok: false, error: datos.error.issues[0]!.message };
  return conLimiteDeContrasena<{ uri: string; clave: string; codigos: string[] }>(sesion.user.id, async () => {
    try {
      const r = await getAuth().api.enableTwoFactor({
        body: { password: datos.data, issuer: NOMBRE_EMISOR_TOTP, method: "totp" },
        headers: await headers(),
      });
      if (r.method !== "totp") return { ok: false, error: "No se pudo preparar la app autenticadora." };
      const clave = new URL(r.totpURI).searchParams.get("secret") ?? "";
      return { ok: true, uri: r.totpURI, clave, codigos: r.backupCodes };
    } catch (e) {
      return { ok: false, error: mensajeError(e) };
    }
  });
}

/**
 * Paso 2: el primer código correcto deja activo el segundo factor. Después se
 * cierran las sesiones de otros equipos: una sesión robada antes de activarlo
 * no debe seguir valiendo.
 */
export async function confirmarActivacion(codigo: string): Promise<Respuesta> {
  const sesion = await requireSession();
  const datos = codigoTotp.safeParse(codigo);
  if (!datos.success) return { ok: false, error: datos.error.issues[0]!.message };
  const cabeceras = await headers();
  const clave = claveLimite("segundo-factor", ipDelCliente(cabeceras));
  const limite = await consumirIntento(clave, LIMITE_LOGIN);
  if (!limite.permitido) return { ok: false, error: mensajeLimite(limite) };
  try {
    await getAuth().api.verifyTOTP({ body: { code: datos.data }, headers: cabeceras });
  } catch (e) {
    return { ok: false, error: mensajeError(e) };
  }
  await reiniciarIntentos(clave);
  // Better Auth acaba de crear la sesión nueva de este equipo; se borran las demás.
  await conservarSoloSesionMasReciente(sesion.user.id);
  return { ok: true };
}

/** Reemplaza los códigos de respaldo; los anteriores dejan de servir. */
export async function nuevosCodigosRespaldo(password: string): Promise<Respuesta<{ codigos: string[] }>> {
  const sesion = await requireSession();
  const datos = contrasena.safeParse(password);
  if (!datos.success) return { ok: false, error: datos.error.issues[0]!.message };
  return conLimiteDeContrasena<{ codigos: string[] }>(sesion.user.id, async () => {
    try {
      const r = await getAuth().api.generateBackupCodes({ body: { password: datos.data }, headers: await headers() });
      return { ok: true, codigos: r.backupCodes };
    } catch (e) {
      return { ok: false, error: mensajeError(e) };
    }
  });
}

export async function desactivarSegundoFactor(password: string): Promise<Respuesta> {
  const sesion = await requireSession();
  const datos = contrasena.safeParse(password);
  if (!datos.success) return { ok: false, error: datos.error.issues[0]!.message };
  return conLimiteDeContrasena<object>(sesion.user.id, async () => {
    try {
      await getAuth().api.disableTwoFactor({ body: { password: datos.data }, headers: await headers() });
    } catch (e) {
      return { ok: false, error: mensajeError(e) };
    }
    return { ok: true };
  });
}
