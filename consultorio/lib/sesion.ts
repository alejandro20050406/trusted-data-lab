import "server-only";
import { cache } from "react";
import { cookies, headers } from "next/headers";
import { redirect } from "next/navigation";
import { getAuth, type Auth } from "@/lib/auth";

export type Sesion = NonNullable<Awaited<ReturnType<Auth["api"]["getSession"]>>>;

/** Devuelve la sesión actual o `null`, sin redirigir. */
export const obtenerSesion = cache(async (): Promise<Sesion | null> => {
  // Primero `headers()`: marca la página como dinámica antes de tocar la base.
  const cabeceras = new Headers(await headers());
  // Cuando una Server Action cambia las cookies (activar o desactivar 2FA rota
  // la sesión), Next vuelve a dibujar la página en la misma petición:
  // `headers()` conserva la cookie original, ya borrada, y `cookies()` trae la nueva.
  const galletas = (await cookies()).toString();
  if (galletas) cabeceras.set("cookie", galletas);
  else cabeceras.delete("cookie");
  return getAuth().api.getSession({ headers: cabeceras });
});

/**
 * Protege páginas y Server Actions. Si no hay sesión válida, redirige a
 * `/login`; si la hay, devuelve la sesión con el usuario.
 */
export async function requireSession(): Promise<Sesion> {
  const sesion = await obtenerSesion();
  if (!sesion) {
    redirect("/login");
  }
  return sesion;
}
