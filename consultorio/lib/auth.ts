import { betterAuth } from "better-auth";
import { drizzleAdapter } from "better-auth/adapters/drizzle";
import { nextCookies } from "better-auth/next-js";
import { twoFactor } from "better-auth/plugins";
import { getDb, schema } from "@/lib/db";
import { LIMITE_LOGIN } from "@/lib/limite-intentos";

/** Nombre con el que aparece la cuenta en la app autenticadora. */
export const NOMBRE_EMISOR_TOTP = "Consultorio";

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
    // La app no llama a /api/auth desde el navegador: el login, el código 2FA y
    // Más > Seguridad usan Server Actions con su propio límite
    // (lib/limite-intentos.ts). Estas rutas HTTP responden 404 para que no
    // haya un segundo camino con otro contador. `auth.api.*` sigue funcionando.
    disabledPaths: [
      "/sign-in/email",
      "/change-password",
      "/change-email",
      "/delete-user",
      "/two-factor/enable",
      "/two-factor/disable",
      "/two-factor/generate-backup-codes",
      "/two-factor/get-totp-uri",
      "/two-factor/send-otp",
      "/two-factor/verify-otp",
      "/two-factor/verify-totp",
      "/two-factor/verify-backup-code",
    ],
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
    plugins: [
      // Segundo factor opcional: la dentista lo activa en Más > Seguridad.
      // El secreto TOTP y los códigos de respaldo se guardan cifrados con
      // BETTER_AUTH_SECRET. Tras 10 códigos fallidos seguidos, Better Auth
      // bloquea el segundo factor de la cuenta 15 minutos.
      twoFactor({
        issuer: NOMBRE_EMISOR_TOTP,
        backupCodeOptions: { amount: 10, storeBackupCodes: "encrypted" },
      }),
      // nextCookies va al final para aplicar las cookies de los plugins anteriores.
      nextCookies(),
    ],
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
