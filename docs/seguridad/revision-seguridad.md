# Revisión de seguridad del consultorio: cierre de pendientes

Rama `seguridad-consultorio`, desde `main` en 605ae5a. Cierra los siete puntos pendientes de la revisión de solo lectura del consultorio. Lo que ya estaba bien (sesión en todas las páginas y acciones, registro público apagado, validación de archivos por firma de bytes, URL firmadas de 60 s, cron con secreto en tiempo constante, consultas parametrizadas, 0 secretos en el historial) no se tocó.

Este documento resume medidas técnicas y su evidencia. No certifica cumplimiento legal.

## Estado por punto

| # | Punto | Estado | Evidencia | Pendiente |
|---|---|---|---|---|
| 1 | Encabezados de seguridad | Cerrado | Commit 5f8f1f1. `consultorio/next.config.ts`, `consultorio/proxy.ts`, `consultorio/lib/seguridad/encabezados.ts`. Pruebas: `tests/seguridad-encabezados.test.ts` (11) y `e2e/seguridad-encabezados.spec.ts` (5 × 2 tamaños). Revisión manual en build de producción (abajo). | `style-src` conserva `'unsafe-inline'` (motivo abajo). |
| 2 | Límite de intentos de login | Cerrado | Commit b24f765, más las correcciones de la revisión. `consultorio/lib/limite-intentos.ts`, `consultorio/lib/auth.ts` (`disabledPaths`), migración `drizzle/0004_seguridad.sql`. Pruebas: `tests/seguridad-limite.test.ts` (11, con PGlite). | Confirmar en el despliegue de Vercel que un `x-forwarded-for` enviado por el cliente se reemplaza (abajo). |
| 3 | Segundo factor (2FA) | Cerrado | Commit 0d283a3, más las correcciones de la revisión. `app/(app)/mas/seguridad/`, `app/login/codigo/`, `app/login/acciones.ts`. Pruebas: `tests/seguridad-2fa.test.ts` (8), `tests/seguridad-2fa-acciones.test.ts` (3) y `e2e/seguridad-2fa.spec.ts` (2 × 2 tamaños). | Es opcional: la dentista debe activarlo en Más > Seguridad. No hay pantalla para cambiar la contraseña. |
| 4 | Dependencias | Cerrado con un aviso documentado | Commits 0ebca47 y 1909d49. `consultorio/package.json`, `.github/dependabot.yml`. | Aviso moderado de esbuild vía drizzle-kit sin arreglo estable (abajo). |
| 5 | Almacén local de archivos | Cerrado | Commit d170640. `lib/archivos/almacen.ts`. Pruebas: `tests/seguridad-almacen.test.ts` (8). En el build de producción con `ALMACEN_LOCAL=1`, `PUT /api/almacen-local/...` responde 404. | — |
| 6 | GitHub Actions | Cerrado | Commit 6e5459c. Los cuatro workflows de `.github/workflows/`. actionlint 1.7.12 sin errores. | actionlint corrió sin shellcheck: los scripts `run:` no se analizaron por dentro. |
| 7 | Datos personales y operación | Borradores entregados | Este documento, `aviso-privacidad.md` y `politica-acceso-y-respaldos.md`. | El aviso es un borrador con campos `[COMPLETAR]`; lo debe revisar un abogado. |

## 1. Encabezados

- **Fijos, en todas las rutas** (`next.config.ts` → `headers()`): `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`, `Referrer-Policy: strict-origin-when-cross-origin`, `Permissions-Policy: camera=(self), microphone=(), geolocation=(), payment=(), usb=()` y, solo en producción, `Strict-Transport-Security: max-age=63072000; includeSubDomains`.
- **CSP con nonce** (`proxy.ts`, según `node_modules/next/dist/docs/01-app/02-guides/content-security-policy.md` de Next 16.4.6): un nonce de 128 bits nuevo en cada página; `script-src 'self' 'nonce-…' 'strict-dynamic'`, sin `'unsafe-eval'` en producción (solo en desarrollo, como pide la guía); `frame-ancestors 'none'`, `object-src 'none'`, `base-uri 'self'`, `form-action 'self'`. El origen de R2 (`https://<cuenta>.r2.cloudflarestorage.com`) solo entra en `img-src` (la galería redirige a la URL firmada) y `connect-src` (la subida hace PUT directo al bucket).
- Para que Next pueda poner el nonce, el layout raíz llama a `connection()` y todas las páginas se generan al pedirlas. Ya lo eran casi todas porque leen la sesión; ahora también `/estilo` y `/observatorio`.
- `/sw.js` conserva su propia CSP (`default-src 'self'; script-src 'self'`) y el proxy no lo toca. Cada prefijo excluido del proxy termina en `/` o en el fin de la ruta, así que `/apix` sí lleva CSP.
- **Por qué `style-src 'unsafe-inline'`:** React pone atributos `style` (barras de avance, Recharts, Radix) y un nonce no cubre atributos. Inyectar CSS es mucho menos grave que inyectar scripts, que sí quedan cerrados. Quitarlo exigiría reescribir esos componentes.

**Confirmación en la respuesta** (build de producción, `next start`, 2026-12-01):

```
GET /login
X-Frame-Options: DENY
X-Content-Type-Options: nosniff
Referrer-Policy: strict-origin-when-cross-origin
Permissions-Policy: camera=(self), microphone=(), geolocation=(), payment=(), usb=()
Strict-Transport-Security: max-age=63072000; includeSubDomains
content-security-policy: default-src 'self'; script-src 'self' 'nonce-…' 'strict-dynamic'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self'; connect-src 'self'; worker-src 'self'; manifest-src 'self'; object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors 'none'
```

`/observatorio` responde con los mismos encabezados. En ese build, en el navegador, se recorrió `/login`, el inicio de sesión con 2FA, el inventario, la activación de 2FA y `/observatorio` sin violaciones de CSP en la consola. En el Chromium de Playwright, el service worker se registra y controla la página con la CSP puesta. La subida de archivos con la CSP se probó en `next dev` (e2e), porque el build de producción sin R2 no tiene almacén, a propósito.

## 2. Límite de intentos

- **Hallazgo nuevo:** el rate limit de Better Auth solo se aplica a las peticiones HTTP a `/api/auth/*`. El formulario de login usa una Server Action que llama a `auth.api.signInEmail` y se lo saltaba. Además, por omisión Better Auth guarda los contadores en memoria y solo los activa en producción; en Vercel cada función tiene su memoria.
- **Un solo camino:** la app no llama a `/api/auth` desde el navegador, así que las rutas HTTP que revisan contraseña o códigos (`/sign-in/email`, `/change-password`, `/change-email`, `/delete-user` y las de `/two-factor/*`) responden 404 (`disabledPaths`). Así no hay un segundo contador: todo intento pasa por las Server Actions.
- **Regla:** 5 intentos por minuto en las Server Actions (`lib/limite-intentos.ts`, tabla `rate_limit`): login y código 2FA por IP; las acciones de Más > Seguridad que piden la contraseña con una sesión abierta (activar, códigos nuevos, desactivar), por cuenta, para que una sesión robada no sirva para probar contraseñas sin tope. Con 5/min una persona que se equivoca tiene margen y un atacante queda en 7 200 intentos por día por IP. Un intento correcto reinicia el contador. El resto de `/api/auth/*` conserva el límite general de Better Auth (100/min), guardado en la misma tabla.
- **Sin límite por cuenta en el login:** un ataque repartido entre muchas IP no tiene tope global. Se dejó así a propósito: un tope por cuenta permitiría a cualquiera dejar fuera a la dentista con intentos fallidos. La defensa para ese caso es una contraseña larga y la verificación en dos pasos.
- **IP:** solo `x-forwarded-for` y solo si trae un único valor válido, como hace Better Auth 1.7.28; una cadena con varias IP se descarta porque la de la izquierda puede ser falsa. Las IPv6 se agrupan por /64. Según la documentación de Vercel (`vercel.com/docs/headers/request-headers`), la plataforma reescribe `x-forwarded-for` para evitar que se falsifique. Sin IP confiable se usa una cubeta común: falla cerrado, a costa de que todos los intentos sin IP compartan el límite.
- **Atomicidad:** un solo `INSERT … ON CONFLICT DO UPDATE`. La prueba con 12 intentos simultáneos deja pasar exactamente 5.
- **Segundo factor:** además del límite por IP, Better Auth invalida la cookie del primer paso tras 5 códigos fallidos y bloquea el segundo factor de la cuenta 15 minutos tras 10 fallos seguidos. Quien ya tenga la contraseña podría provocar ese bloqueo a propósito; se acepta porque no le da acceso.
- **Fuera de Vercel:** si la app corre detrás de un proxy que no pone `x-forwarded-for` con un solo valor, todos los intentos caen en la cubeta común y cualquiera podría bloquear el login por ventanas de 60 s. En Vercel no pasa porque la plataforma pone el encabezado.

## 3. Segundo factor

- Plugin `twoFactor` de Better Auth 1.7.28: TOTP (30 s, 6 dígitos) y 10 códigos de respaldo. El secreto y los códigos se guardan cifrados con `BETTER_AUTH_SECRET` (la prueba comprueba que ni el secreto, en base32 ni en su forma original, ni los códigos aparecen en claro en la base).
- Al activarlo se cierran las sesiones de los demás equipos, para que una sesión robada antes no siga valiendo.
- **Más > Seguridad:** activar con contraseña, código QR (paquete `uqr` 0.1.3, MIT, sin dependencias, dibujado como SVG en React), enlace `otpauth://` para el mismo celular, clave para escribir a mano, verificación del primer código y códigos de respaldo que se muestran una sola vez. Permite generar códigos nuevos y desactivar, ambos con contraseña. Botones de al menos 44 px (verificado en e2e).
- **Login:** si la cuenta tiene 2FA, la contraseña correcta lleva a `/login/codigo`, que acepta el código de la app o uno de respaldo.
- La cuenta del seed sigue sin 2FA. La prueba e2e lo activa con un secreto generado en la prueba y lo desactiva al final.
- Ajuste necesario: activar o desactivar 2FA rota la sesión. `obtenerSesion` ahora arma la cookie con `cookies()`, porque `headers()` conserva la cookie anterior cuando Next vuelve a dibujar la página tras la Server Action.

## 4. Dependencias: `npm audit` antes y después

| | Antes (605ae5a) | Después |
|---|---|---|
| `npm audit --omit=dev` | 9 (1 crítica, 8 moderadas) | 4 moderadas |
| `npm audit` | 9 (1 crítica, 8 moderadas) | 4 moderadas |

| Aviso | Antes | Qué se hizo |
|---|---|---|
| cross-spawn 7.0.0–7.0.6, crítica (GHSA-ghv9-86vm-4v8m) | Sí | `npm audit fix` → 7.1.2 |
| minimatch 7.0.0–11.0.7 vía ts-morph → shadcn, moderada (×4) | Sí | shadcn 4.23.1 y pasa a `devDependencies` (solo se usa al compilar) |
| esbuild ≤0.24.2 vía @esbuild-kit → drizzle-kit, moderada (×4) | Sí | **Sigue.** drizzle-kit 0.31.11 ya es la última estable y el arreglo automático la bajaría a 0.18.1. npm la cuenta como de producción porque Better Auth declara drizzle-kit como dependencia *peer* opcional, pero la app no la importa y el aviso afecta al servidor de desarrollo de esbuild, que no se usa. |

Tras los cambios pasan lint, tipos, Vitest, `drizzle-kit check` y `next build`. Dependabot revisa cada semana npm (`/consultorio`), pip (raíz) y GitHub Actions.

Como `app/globals.css` importa `shadcn/tailwind.css`, un build con `npm ci --omit=dev` fallaría. Vercel y el CI instalan las dependencias de desarrollo, así que no afecta hoy.

## 5. Almacén local

`almacenLocalPermitido()` exige `ALMACEN_LOCAL=1` y `NODE_ENV !== "production"`, sin importar el proveedor. Playwright lo activa de forma explícita. En producción, si faltan las variables de R2, la app falla con un error claro en lugar de guardar archivos de pacientes en el disco.

`instrumentation.ts` no cambió: la base PGlite en memoria sigue exigiendo `DATABASE_URL=pglite:…` explícito y solo se bloquea en producción en Vercel, porque la prueba de rendimiento la usa con `next start`.

## 6. GitHub Actions

| Acción | SHA | Versión |
|---|---|---|
| actions/checkout | 11d5960a326750d5838078e36cf38b85af677262 | v4.4.0 |
| actions/setup-python | a26af69be951a213d495a4c3e4e4022e16d87065 | v5.6.0 |
| actions/setup-node | 49933ea5288caeca8642d1e84afbd3f7d6820020 | v4.4.0 |
| actions/upload-artifact | ea165f8d65b6e75b540449e92b4886f43607fa02 | v4.6.2 |

Los SHA se obtuvieron con `gh api repos/<dueño>/<acción>/git/ref/tags/<tag>`; los cuatro tags apuntan directo a un commit. `contents: read` en `consultorio.yml`, `e1.yml` y `e2.yml`; `contents: write` solo en `captura-bronce.yml`. Ningún workflow usa `pull_request_target` ni referencia secretos.

## Verificación final

| Comando | Resultado |
|---|---|
| `npm run lint` | Sin errores |
| `npx tsc --noEmit` | Sin errores |
| `npx vitest run` | 235 de 235 (24 archivos; antes 194) |
| `npx playwright test` | 104 de 104 (52 pruebas × 2 tamaños) |
| `python -m unittest discover -s tests` con `.venv` | 110 de 110 |
| actionlint 1.7.12 | Sin errores |

## Revisión del diff

Un subagente revisor de seguridad leyó el diff completo contra el código instalado de Better Auth y Next. No encontró problemas de severidad alta. Se corrigieron sus hallazgos reales: límite por cuenta en las acciones de Más > Seguridad (media), rutas HTTP de login y 2FA desactivadas para que no haya un segundo contador, cierre de las demás sesiones al activar 2FA, una prueba que no demostraba el cifrado del secreto TOTP y el matcher del proxy sin límite de palabra. También se corrigió el procedimiento para cambiar `BETTER_AUTH_SECRET` en la política de respaldos.

## Lo que queda pendiente

1. **Activar 2FA en la cuenta real** de la dentista (Más > Seguridad) y guardar los códigos de respaldo fuera del celular.
2. **Pantalla para cambiar la contraseña.** No existe; el procedimiento provisional está en `politica-acceso-y-respaldos.md`.
3. **Verificar la IP en Vercel:** desde fuera, mandar una petición con un `x-forwarded-for` inventado y confirmar que el límite cuenta la IP real (por ejemplo, 6 intentos fallidos con cabeceras distintas deben bloquearse al 6.º).
4. **Probar en el despliegue** la subida de archivos y la galería con R2 y la CSP puestas.
5. `style-src 'unsafe-inline'` (motivo arriba) y el aviso de esbuild vía drizzle-kit, hasta que haya versión estable sin él.
6. Completar y revisar con un abogado el aviso de privacidad, y llenar los `[COMPLETAR]` de la política de respaldos.
