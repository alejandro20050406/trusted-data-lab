"use server";

import { redirect } from "next/navigation";
import { headers } from "next/headers";
import { APIError } from "better-auth/api";
import { z } from "zod";
import { getAuth } from "@/lib/auth";
import { claveLimite, consumirIntento, ipDelCliente, LIMITE_LOGIN, mensajeLimite, reiniciarIntentos } from "@/lib/limite-intentos";

const esquema = z.object({
  email: z.email({ error: "Escribe un correo válido." }),
  password: z.string().min(1, { error: "Escribe tu contraseña." }),
});

export interface EstadoLogin {
  error: string | null;
  email: string;
}

export async function iniciarSesion(_previo: EstadoLogin, formData: FormData): Promise<EstadoLogin> {
  const email = String(formData.get("email") ?? "").trim();
  const datos = esquema.safeParse({ email, password: formData.get("password") });
  if (!datos.success) {
    return { error: datos.error.issues[0]?.message ?? "Revisa los datos.", email };
  }
  const cabeceras = await headers();
  // El límite se cuenta antes de revisar la contraseña: al llegar al tope se
  // rechaza aunque la contraseña sea correcta.
  const clave = claveLimite("login", ipDelCliente(cabeceras));
  const limite = await consumirIntento(clave, LIMITE_LOGIN);
  if (!limite.permitido) {
    return { error: mensajeLimite(limite), email };
  }
  let pideCodigo = false;
  try {
    const resultado = await getAuth().api.signInEmail({ body: datos.data, headers: cabeceras });
    // Con 2FA activo, Better Auth no crea la sesión: deja una cookie firmada
    // de 10 minutos y espera el código.
    pideCodigo = "twoFactorRedirect" in resultado && resultado.twoFactorRedirect === true;
  } catch (error) {
    if (error instanceof APIError) {
      return { error: "El correo o la contraseña no coinciden.", email };
    }
    throw error;
  }
  await reiniciarIntentos(clave);
  redirect(pideCodigo ? "/login/codigo" : "/");
}

const esquemaCodigo = z.object({
  tipo: z.enum(["totp", "respaldo"]),
  codigo: z.string().trim().min(1, { error: "Escribe el código." }).max(32),
});

export interface EstadoCodigo {
  error: string | null;
  tipo: "totp" | "respaldo";
}

/**
 * Segundo paso del inicio de sesión: código de la app autenticadora o uno de
 * los códigos de respaldo (cada uno sirve una sola vez). Tiene su propio
 * límite de 5 intentos por minuto por IP, además del bloqueo de Better Auth.
 */
export async function verificarCodigo(_previo: EstadoCodigo, formData: FormData): Promise<EstadoCodigo> {
  const tipo = formData.get("tipo") === "respaldo" ? "respaldo" : "totp";
  const datos = esquemaCodigo.safeParse({ tipo, codigo: formData.get("codigo") });
  if (!datos.success) {
    return { error: datos.error.issues[0]?.message ?? "Revisa el código.", tipo };
  }
  const cabeceras = await headers();
  const clave = claveLimite("segundo-factor", ipDelCliente(cabeceras));
  const limite = await consumirIntento(clave, LIMITE_LOGIN);
  if (!limite.permitido) {
    return { error: mensajeLimite(limite), tipo };
  }
  const codigo = datos.data.codigo.replace(/\s+/g, "");
  try {
    if (tipo === "totp") {
      await getAuth().api.verifyTOTP({ body: { code: codigo }, headers: cabeceras });
    } else {
      await getAuth().api.verifyBackupCode({ body: { code: codigo }, headers: cabeceras });
    }
  } catch (error) {
    if (error instanceof APIError) {
      return { error: mensajeErrorCodigo(error), tipo };
    }
    throw error;
  }
  await reiniciarIntentos(clave);
  redirect("/");
}

function mensajeErrorCodigo(error: APIError): string {
  const codigo = (error.body as { code?: string } | undefined)?.code ?? "";
  if (codigo === "INVALID_TWO_FACTOR_COOKIE" || codigo === "TOO_MANY_ATTEMPTS_REQUEST_NEW_CODE") {
    return "Pasó demasiado tiempo o hubo muchos intentos. Vuelve a escribir tu correo y contraseña.";
  }
  if (codigo === "ACCOUNT_TEMPORARILY_LOCKED") {
    return "Hubo muchos códigos incorrectos. Espera 15 minutos y vuelve a intentarlo.";
  }
  return "El código no es válido. Revisa que sea el más reciente.";
}

export async function cerrarSesion(): Promise<void> {
  await getAuth().api.signOut({ headers: await headers() });
  redirect("/login");
}
