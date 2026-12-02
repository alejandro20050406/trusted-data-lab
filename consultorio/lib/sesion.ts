import "server-only";
import { cache } from "react";
import { cookies, headers } from "next/headers";
import { redirect } from "next/navigation";
import { and, desc, eq, ne } from "drizzle-orm";
import { getAuth, type Auth } from "@/lib/auth";
import { getDb, type Db } from "@/lib/db";
import { session } from "@/lib/db/schema";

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

/**
 * Borra todas las sesiones de la cuenta menos la más reciente. Se usa justo
 * después de activar 2FA, cuando Better Auth acaba de crear la sesión nueva
 * del equipo que lo activó. Devuelve cuántas sesiones cerró.
 */
export async function conservarSoloSesionMasReciente(userId: string, db: Db = getDb()): Promise<number> {
  const [reciente] = await db
    .select({ id: session.id })
    .from(session)
    .where(eq(session.userId, userId))
    .orderBy(desc(session.createdAt))
    .limit(1);
  if (!reciente) return 0;
  const borradas = await db
    .delete(session)
    .where(and(eq(session.userId, userId), ne(session.id, reciente.id)))
    .returning({ id: session.id });
  return borradas.length;
}
