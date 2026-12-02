# Política de acceso y respaldos del consultorio

Documento operativo para la app de `consultorio/`. Describe quién entra a qué, cómo se respaldan los datos, cómo se restauran y qué hacer ante un incidente. Los valores marcados `[COMPLETAR]` dependen de los planes contratados y de decisiones del consultorio.

## 1. Quién accede a qué

| Quién | A qué | Cómo |
|---|---|---|
| Dentista | La app completa: pacientes, citas, archivos, inventario | Correo, contraseña y, si la activa, verificación en dos pasos (Más > Seguridad). No hay registro público: la cuenta se crea con `npm run db:seed`. |
| Personal del consultorio | [COMPLETAR: hoy la app tiene una sola cuenta. Si más personas la usan, deben tener cuenta propia y no compartir la de la dentista.] | — |
| Equipo de desarrollo | Paneles de Vercel, Neon y Cloudflare R2, y el repositorio | Cuentas personales con verificación en dos pasos activada en cada servicio. [COMPLETAR: lista de personas con acceso a cada panel.] |
| Nadie más | — | Los archivos de pacientes viven en un bucket privado de R2; solo se abren con un enlace firmado que la app genera tras revisar la sesión y que vence a los 60 segundos. Cada apertura queda registrada (tabla `acceso_archivo`). |

Reglas:

- Cada persona usa su propia cuenta; no se comparten contraseñas.
- Al salir alguien del equipo, se le quita el acceso a Vercel, Neon, Cloudflare y GitHub el mismo día, y se cambian los secretos que haya podido ver (sección 5).
- Las variables de entorno de producción (`BETTER_AUTH_SECRET`, `DATABASE_URL`, claves de R2, `CRON_SECRET`, `VAPID_PRIVATE_KEY`) se guardan solo en Vercel y en un gestor de contraseñas del consultorio. Nunca en el repositorio, en chats ni en correos.
- Las ramas de desarrollo de Neon (`dev-angel`, `dev-adrian`) no deben contener datos reales de pacientes.

## 2. Qué se respalda

| Dato | Dónde vive | Respaldo |
|---|---|---|
| Pacientes, citas, inventario, cuentas, registro de accesos | Neon (PostgreSQL), rama de producción | Restauración a un punto en el tiempo de Neon y una copia `pg_dump` semanal fuera de Neon |
| Escaneos, radiografías y fotos | Cloudflare R2, bucket privado | Copia semanal a un segundo destino privado |
| `BETTER_AUTH_SECRET` | Vercel y gestor de contraseñas | Copia en el gestor de contraseñas. **Sin este secreto no se pueden leer los secretos de la verificación en dos pasos ni los códigos de respaldo guardados en la base**, así que el respaldo de la base no sirve completo sin él. |

## 3. Cada cuánto

- **Neon:** la ventana de restauración a un punto en el tiempo depende del plan. [COMPLETAR: revisar en Neon > Settings la ventana de historial del proyecto y anotarla aquí.] Además, cada lunes, un `pg_dump` de la rama de producción:

  ```
  pg_dump "$DATABASE_URL_PRODUCCION" --format=custom --file=consultorio-AAAA-MM-DD.dump
  ```

  El archivo se guarda cifrado en [COMPLETAR: destino, por ejemplo un disco externo cifrado del consultorio]. Se conservan [COMPLETAR: por ejemplo, las últimas 8] copias.
- **R2:** cada lunes, una copia del bucket a [COMPLETAR: segundo bucket privado o disco cifrado], por ejemplo con `rclone sync`. Verificar en el panel de Cloudflare si el bucket tiene alguna protección contra borrado; no se debe dar por hecho.

## 4. Cómo se restaura y cómo se prueba

### Restaurar la base

1. En Neon, crear una rama nueva desde el punto en el tiempo anterior al problema (Branches > Create branch > «Past data»), o restaurar un `pg_dump` en una rama vacía con `pg_restore`.
2. Revisar los datos en esa rama (Neon > SQL Editor) antes de tocar producción.
3. Para volver a producción, cambiar `DATABASE_URL` en Vercel a la rama restaurada y volver a desplegar, o restaurar la rama principal desde el panel de Neon.
4. Confirmar que `BETTER_AUTH_SECRET` es el mismo que había cuando se hizo el respaldo.

### Restaurar archivos

Copiar de vuelta los objetos del destino de respaldo al bucket de producción con la misma llave (`archivo/<uuid>`). La base guarda la llave de cada archivo en `archivo_paciente.llave`.

### Prueba de restauración (cada mes)

1. Crear una rama de Neon desde un punto de hace 24 horas.
2. Correr la app en local contra esa rama (`DATABASE_URL` en `.env.local`) y comprobar que entra la cuenta, que el número de pacientes y de archivos coincide con producción y que abre un archivo de prueba.
3. Restaurar un objeto del respaldo de R2 en un bucket de prueba y abrirlo.
4. Anotar fecha, quién la hizo y el resultado en [COMPLETAR: bitácora]. Borrar la rama de prueba al terminar.

## 5. Incidentes

### Se filtró la contraseña de la dentista

1. Cerrar todas las sesiones abiertas: en Neon > SQL Editor de la rama de producción,

   ```sql
   delete from session where user_id = (select id from "user" where email = '[correo de la dentista]');
   ```

2. Cambiar la contraseña. **Pendiente:** la app aún no tiene pantalla para cambiarla (ver `revision-seguridad.md`). Mientras tanto, alguien del equipo de desarrollo la cambia con la API de Better Auth desde una sesión válida, o actualiza el hash en la tabla `account` generado con `hashPassword` de `better-auth/crypto`.
3. Si no tenía activa la verificación en dos pasos, activarla.
4. Revisar en `acceso_archivo` qué archivos se abrieron y cuándo, para detectar accesos que no reconozca.
5. Evaluar con el abogado si hay que avisar a los pacientes afectados.

### Se perdió o robaron el celular

1. Cerrar todas las sesiones con la consulta de arriba. Una sesión abierta en el celular sigue siendo válida hasta que se borra o vence.
2. Entrar desde otro equipo con la contraseña y **uno de los códigos de respaldo**.
3. En Más > Seguridad, desactivar la verificación en dos pasos y volver a activarla con el celular nuevo. Guardar los códigos de respaldo nuevos.
4. Si tampoco tiene los códigos de respaldo, alguien del equipo de desarrollo, después de confirmar la identidad de la dentista en persona, la desactiva en Neon:

   ```sql
   delete from two_factor where user_id = (select id from "user" where email = '[correo de la dentista]');
   update "user" set two_factor_enabled = false where email = '[correo de la dentista]';
   ```

   y ella la vuelve a activar al entrar.
5. Cambiar la contraseña si el celular tenía la sesión abierta o la contraseña guardada.

### Se filtró un secreto del servidor

- `BETTER_AUTH_SECRET`: cambiarlo de golpe cierra todas las sesiones, pero también deja ilegibles los secretos de verificación en dos pasos y los códigos de respaldo. Better Auth 1.7.28 acepta en su lugar `BETTER_AUTH_SECRETS="2:<secreto nuevo>,1:<secreto anterior>"`: firma con el primero y sigue descifrando con los anteriores. Esto está en el código instalado (`better-auth/dist/context/create-context.mjs`), pero **no se probó en este repositorio**: antes de usarlo en producción, probarlo en una rama de Neon con una cuenta que tenga 2FA y confirmar que el código sigue funcionando y que las sesiones anteriores se cierran. Si no se puede probar a tiempo, la alternativa segura es la de la sección anterior: desactivar 2FA, cambiar el secreto y volver a activarlo.
- Claves de R2, `DATABASE_URL`, `CRON_SECRET`, `VAPID_PRIVATE_KEY`: generar unas nuevas en el panel correspondiente, actualizarlas en Vercel, volver a desplegar y revocar las anteriores.
