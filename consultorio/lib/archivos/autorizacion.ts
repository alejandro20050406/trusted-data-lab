import "server-only";

/** Medida provisional: identifica cuentas habilitadas, sin roles ni alcance por paciente. */
export function puedeAccederArchivos(userId: string, env: NodeJS.ProcessEnv = process.env): boolean {
  const lista = env.ARCHIVOS_USUARIOS_AUTORIZADOS;
  if (lista === undefined || !lista.trim()) return env.NODE_ENV !== "production";
  return lista.split(",").some((id) => id.trim() === userId && id.trim() !== "");
}
