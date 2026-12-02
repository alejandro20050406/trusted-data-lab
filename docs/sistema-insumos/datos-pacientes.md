# Datos de pacientes y su protección (D-01)

**Sistema:** inventario y módulo clínico del consultorio (`consultorio/`).
**Responsable:** Adrián. **Revisión:** Angel y la clienta.
**Estado:** borrador para revisión. **No se guardan datos reales de pacientes hasta que la clienta y Angel aprueben este documento** (criterio de aceptación de D-01, requisito previo de D-05).

> Este sistema es distinto del observatorio de precios. `docs/etica-datos.md` indica que el observatorio no recopila datos de pacientes, y eso sigue igual: los datos de este documento viven solo en la base y el bucket del consultorio, nunca en `datos/` ni en el pipeline de `src/`.

## 1. Qué datos se guardan (mínimos necesarios)

| Dato | Para qué | ¿Obligatorio? |
|---|---|---|
| Nombre del paciente | Identificar la ficha | Sí |
| Teléfono | Contactar para reagendar | No |
| Notas cortas | Recordatorios de organización (no diagnóstico) | No |
| Citas: fecha, hora y estado | Última visita y veces que reagenda | Sí, si se usa la agenda |
| Archivos escaneados (radiografía, consentimiento, receta, otro) | Llevar el registro que pidió la clienta | No |
| Brackets caídos: diente, fecha, foto opcional y nota | Evidencia de qué brackets se caen | No |
| Registro de accesos a archivos: usuario y fecha | Saber quién abrió cada archivo | Automático |

**No se guardan:** CURP, domicilio, correo del paciente, datos de pago, diagnóstico ni historia clínica estructurada. Si la clienta los necesita, se revisa este documento antes de agregarlos.

Los archivos escaneados pueden contener datos de salud (datos personales **sensibles** según la LFPDPPP). Se tratan con las medidas de la sección 4.

## 2. Quién accede

- Se prevé acceso de la dentista y su asistente, quien también atiende recepción. Ambas gestionarán pacientes e inventario; la dentista administrará el sistema y editará productos pedidos. La separación de permisos y las cuentas individuales están pendientes de implementación y verificación. El registro público está desactivado (`disableSignUp`).
- Cada página y cada Server Action del módulo clínico llama a `requireSession()`.
- Las operaciones de archivos comprueban además la lista temporal `ARCHIVOS_USUARIOS_AUTORIZADOS`, con IDs de Better Auth separados por comas y configurados en el servidor. En producción una lista ausente o vacía deniega el acceso; en desarrollo y pruebas una lista vacía permite sesiones autenticadas. Esta barrera general no implementa roles ni autorización por paciente; ambos controles y su verificación siguen pendientes.
- Los desarrolladores (Angel y Adrián) trabajan con **pacientes ficticios** en sus ramas de Neon (`dev-angel`, `dev-adrian`) y en la base en memoria de las pruebas. No tienen acceso a la rama de producción salvo para soporte autorizado por la clienta.

## 3. Aviso de privacidad y consentimiento

Pendiente de redactar con la clienta (ella es la **responsable** del tratamiento; el sistema y sus proveedores son **encargados**). Debe incluir, como mínimo:

1. Identidad y domicilio del consultorio.
2. Finalidades: registro de citas, expediente de archivos escaneados y seguimiento de tratamiento de ortodoncia.
3. Datos sensibles que se tratan (radiografías, recetas, fotografías intraorales), y base jurídica y consentimiento aplicable conforme a los artículos 7 a 9 de la LFPDPPP vigente, incluidas sus excepciones; revisión jurídica pendiente.
4. Proveedores y ubicaciones reales (ver sección 5); determinar jurídicamente si actúan como encargados y si existe alguna transferencia a terceros.
5. Medios para ejercer derechos ARCO y revocar el consentimiento.

Sugerencia: escanear el consentimiento firmado con el tipo "Consentimiento" en la ficha de cada paciente.

## 4. Medidas de seguridad implementadas

| Medida | Dónde |
|---|---|
| El código contempla un bucket de Cloudflare R2 privado; su configuración real sigue pendiente | `lib/archivos/almacen.ts` |
| Subida con URL firmada que se genera solo después de `requireSession()` | `app/(app)/pacientes/acciones.ts` |
| Descarga por `/api/archivos/[id]`: verifica la sesión (401 sin sesión) y redirige a una URL firmada válida por **60 segundos** | `app/api/archivos/[id]/route.ts` |
| Llaves aleatorias (UUID), sin el nombre del paciente | `lib/archivos/validacion.ts` |
| Límite de tamaño (10 MB) y tipos permitidos (JPEG, PNG, WebP, PDF) | `lib/archivos/validacion.ts` |
| Verificación de la firma de los primeros bytes y del tamaño real antes de confirmar; no inspecciona todo el contenido ni detecta malware | `lib/archivos/validacion.ts` |
| Registro de quién y cuándo abrió cada archivo | tabla `acceso_archivo` |
| HTTPS y TLS de proveedores | Configuración real pendiente de verificar |

## 5. Dónde se guardan los datos (transferencia a proveedores)

| Proveedor | Qué guarda | Región a elegir | Anotar aquí la elegida |
|---|---|---|---|
| Neon (PostgreSQL) | Pacientes, citas, metadatos de archivos, accesos | AWS `us-east-2` (Ohio) o la más cercana disponible | _pendiente_ |
| Cloudflare R2 | Escaneos y fotos | Automática o preferencia de ubicación; no garantizan residencia | _pendiente_ |
| Vercel | Ejecuta la app; no guarda datos de pacientes en disco | Región de funciones `iad1` o la más cercana a Neon | _pendiente_ |

Las regiones efectivamente contratadas y el papel jurídico de cada proveedor están pendientes de verificación. La comunicación a un encargado y la transferencia a un tercero deben distinguirse conforme a la ley aplicable.

Las restricciones jurisdiccionales son distintas de las preferencias de ubicación y requieren un endpoint específico; consultar [operación de R2](operacion-r2.md) antes de crear el bucket. La configuración, los permisos y las pruebas reales siguen pendientes.

## 6. Conservación y respaldo

- **NOM-004-SSA3-2012:** el expediente clínico se conserva al menos **5 años** contados desde el último acto médico. Los archivos escaneados y las citas no se borran antes de ese plazo; un paciente que ya no viene se marca como inactivo (`activo = false`), no se elimina.
- **Respaldo de la base:** se informa que la base de prueba en Neon está respaldada y se desea una frecuencia mensual. Falta verificar configuración, retención y restauración. El historial de cambios depende del plan contratado; una copia independiente a un medio bajo control de la dentista está pendiente de configurar. Evaluar copias más frecuentes por el riesgo de perder cambios de hasta un mes.
- **Respaldo de archivos:** activar la réplica o copia periódica del bucket de R2 a un segundo bucket privado (o descarga mensual cifrada). _Pendiente con la clienta._
- **Al terminar el plazo mínimo:** revisar las demás obligaciones y restricciones aplicables antes de autorizar cualquier eliminación; documentar la decisión y, en su caso, la eliminación de todas las copias pertinentes.

## 7. Revisión antes de usar datos reales

- [ ] Angel revisó este documento.
- [ ] La clienta revisó la sección 1 (datos que se guardan) y la sección 3 (aviso y consentimiento) frente a la LFPDPPP.
- [ ] La clienta confirmó la conservación de la NOM-004-SSA3-2012 y quién hace los respaldos.
- [ ] Se anotaron las regiones elegidas de Neon, R2 y Vercel.
- [ ] El bucket de R2 de producción está creado como privado y sus llaves solo están en Vercel.
- [ ] La lista de usuarios autorizados está configurada y probada, incluyendo la denegación de usuarios excluidos; se implementaron y verificaron los permisos diferenciados necesarios.
