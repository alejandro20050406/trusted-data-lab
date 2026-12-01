import { betterAuth } from "better-auth";
import { drizzleAdapter } from "better-auth/adapters/drizzle";
import { nextCookies } from "better-auth/next-js";
import { getDb, schema } from "@/lib/db";
import { LIMITE_LOGIN } from "@/lib/limite-intentos";

function crearAuth() {
  return betterAuth({
    database: drizzleAdapter(getDb(), {
      provider: "pg",
      schema,
    }),
    emailAndPassword: {
      enabled: true,
      // Solo la dentista usa el sistema: la cuenta se crea con el seed.
      disableSignUp: true,
    },
    // Límite de intentos para las peticiones HTTP a /api/auth/*. Se guarda en
    // Neon (tabla rate_limit) porque en Vercel cada función tiene su propia
    // memoria y un contador en memoria se reinicia. Las Server Actions del
    // login no pasan por aquí: usan lib/limite-intentos.ts con la misma regla.
    rateLimit: {
      enabled: true,
      storage: "database",
      window: 60,
      max: 100,
      customRules: {
        "/sign-in/*": { window: LIMITE_LOGIN.ventanaSegundos, max: LIMITE_LOGIN.max },
        "/two-factor/*": { window: LIMITE_LOGIN.ventanaSegundos, max: LIMITE_LOGIN.max },
      },
    },
    advanced: {
      // En Vercel, x-forwarded-for lo pone la plataforma (ver lib/limite-intentos.ts).
      ipAddress: { ipAddressHeaders: ["x-forwarded-for"] },
    },
    plugins: [nextCookies()],
  });
}

export type Auth = ReturnType<typeof crearAuth>;

let instancia: Auth | undefined;

/**
 * Better Auth se crea al primer uso, no al importar el módulo, para que
 * `next build` no necesite conectarse a la base.
 */
export function getAuth(): Auth {
  instancia ??= crearAuth();
  return instancia;
}
