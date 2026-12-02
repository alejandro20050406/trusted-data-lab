# Aviso de privacidad integral (BORRADOR)

> **Borrador para revisión de un abogado.** Este texto lo preparó el equipo de desarrollo a partir de lo que la app guarda hoy. No es asesoría legal ni garantiza el cumplimiento de la Ley Federal de Protección de Datos Personales en Posesión de los Particulares (LFPDPPP) ni de su reglamento. La ley vigente se publicó en el DOF el 20 de marzo de 2025 y cambió la autoridad de protección de datos; el abogado debe confirmar artículos, plazos y autoridad antes de publicarlo. Los campos `[COMPLETAR]` los define el consultorio.

## 1. Responsable

[COMPLETAR: nombre completo de la persona física o razón social del consultorio], con domicilio en [COMPLETAR: calle, número, colonia, municipio, estado y código postal], es responsable del tratamiento de sus datos personales.

Contacto para temas de privacidad: [COMPLETAR: correo electrónico y teléfono del consultorio].

## 2. Datos personales que tratamos

De los pacientes:

- Datos de identificación y contacto: nombre y teléfono.
- Datos de la atención: fechas y estado de sus citas, notas cortas de organización y registro de brackets caídos (diente y fecha).
- Documentos clínicos digitalizados: radiografías, consentimientos, recetas y fotografías dentales.

Los documentos clínicos y las fotografías dentales contienen información sobre su estado de salud, que la ley considera **dato personal sensible**. Para tratarlos pedimos su consentimiento expreso y por escrito (ver sección 7).

Del personal del consultorio que usa la app: nombre, correo, contraseña (guardada como hash, que no permite recuperarla), dirección IP y navegador de cada sesión, y el registro de qué archivo de paciente abrió y cuándo.

No tratamos datos financieros ni patrimoniales de los pacientes en esta app.

## 3. Finalidades

Finalidades necesarias para la atención:

1. Identificarle y llevar su registro como paciente.
2. Programar, reagendar y dar seguimiento a sus citas.
3. Conservar los documentos clínicos digitalizados que forman parte de su atención.
4. Registrar incidencias del tratamiento (por ejemplo, brackets caídos) y los insumos usados.

Finalidades secundarias: [COMPLETAR: si el consultorio usará los datos para recordatorios por WhatsApp, promociones u otras finalidades no necesarias; si no hay, escribir «Ninguna»]. Si hay finalidades secundarias, usted puede negarse a ellas sin que esto afecte su atención, escribiendo a [COMPLETAR: correo].

## 4. Proveedores que procesan los datos por cuenta del consultorio

La app se aloja en servicios de terceros que guardan o procesan los datos solo por instrucciones del consultorio (encargados):

| Proveedor | Qué hace | Dónde |
|---|---|---|
| Vercel Inc. | Aloja y ejecuta la aplicación web | [COMPLETAR: región configurada en Vercel] |
| Neon Inc. (base de datos PostgreSQL) | Guarda pacientes, citas y registros | [COMPLETAR: región del proyecto en Neon] |
| Cloudflare, Inc. (R2) | Guarda los documentos y fotografías en un bucket privado | [COMPLETAR: ubicación del bucket] |
| Servicios de notificaciones del navegador (Google, Apple o Mozilla, según el celular) | Entregan al celular del personal los avisos de la app (inventario y tareas). El contenido viaja cifrado de extremo a extremo (Web Push) y el servicio no puede leerlo | Fuera de México |

[COMPLETAR por el abogado: si estas remisiones a encargados requieren mencionarse de otra forma y si hay transferencias a terceros que no sean encargados.]

## 5. Transferencias

No transferimos sus datos a terceros fuera de los encargados de la sección 4, salvo las que la ley permite sin su consentimiento (por ejemplo, requerimientos de autoridad competente). [COMPLETAR: si el consultorio comparte datos con laboratorios dentales, aseguradoras u otros profesionales; si es así, listar a quién y para qué, y pedir consentimiento cuando la ley lo exija.]

## 6. Derechos ARCO y revocación del consentimiento

Usted puede **Acceder** a sus datos, **Rectificarlos** si son inexactos, **Cancelarlos** cuando considere que no se requieren para las finalidades y **Oponerse** a su tratamiento para fines específicos. También puede revocar su consentimiento, salvo cuando la ley obligue a conservar la información (por ejemplo, la normativa sanitaria sobre el expediente clínico).

Para ejercerlos, envíe una solicitud a [COMPLETAR: correo] o entréguela en [COMPLETAR: domicilio] con:

1. Su nombre y un medio para responderle.
2. Copia de una identificación oficial (o, si actúa un representante, el documento que lo acredite).
3. La descripción clara del derecho que quiere ejercer y de los datos involucrados.
4. Para rectificación, el dato correcto y, si aplica, el documento que lo respalde.

Responderemos en un plazo de [COMPLETAR por el abogado: plazo legal vigente] días hábiles. Si su solicitud procede, la haremos efectiva dentro del plazo que marque la ley.

Si considera que su derecho no fue atendido, puede acudir a la autoridad de protección de datos personales: [COMPLETAR por el abogado: autoridad competente vigente y su sitio].

## 7. Consentimiento para datos sensibles

[COMPLETAR por el abogado: texto del consentimiento expreso y por escrito para tratar documentos clínicos y fotografías, con espacio para nombre, firma y fecha. Se recomienda que forme parte del formato de primera consulta.]

## 8. Medidas de seguridad

Entre otras medidas, la app exige inicio de sesión para todo dato de pacientes, limita los intentos de acceso, permite verificación en dos pasos, guarda los documentos en un almacén privado con enlaces que vencen a los 60 segundos y registra quién abre cada documento. El detalle técnico está en `docs/seguridad/revision-seguridad.md`.

## 9. Cambios a este aviso

Cualquier cambio se publicará en [COMPLETAR: dónde: recepción del consultorio, sitio web o ambos].

Última actualización: [COMPLETAR: fecha].
