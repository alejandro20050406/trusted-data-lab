# Preparación del expediente clínico del consultorio

**Estado: borrador; no acredita cumplimiento ni autoriza el uso de datos reales.** Fecha de revisión: 2026-12-01. Datos proporcionados por el usuario, pendientes de confirmar con la responsable; la revisión clínica, jurídica y de infraestructura requiere evidencia y aprobación de las personas responsables.

## 1. Alcance y soporte

La aplicación se proyecta como soporte principal y habrá documentos físicos en el consultorio; conservar un índice que permita localizar todas las partes. Responsable de custodia y administración: Amaranta del Rocío López Gutiérrez, cédula profesional 9040817, datos proporcionados sin verificación. Prestadora individual de consulta dental general y ortodoncia. Domicilio informado: calle 27 de Septiembre esquina con Allende, colonia Centro, Colima, Colima, C. P. 28000; número pendiente de confirmar. Existen expedientes previos en papel sin inventario cuantificado; se ha indicado que se vincularán mediante su número de expediente, funcionalidad aún no implementada ni verificada. La aplicación actual registra pacientes, citas, archivos y eventos de brackets; no integra por sí sola una historia clínica completa.

La dentista y su asistente, quien también lleva recepción, requieren acceso. La dentista administrará el sistema y editará los productos pedidos; ambas podrán editar inventario y gestionar pacientes. Solo la dentista debe poder corregir notas. Esos permisos y cuentas individuales aún deben implementarse y verificarse. El acceso de soporte de desarrollo requiere autorización de la dentista, alcance y duración limitados y registro verificable; esto aún no está implementado. El consultorio continuará con formatos físicos ante una interrupción y deberá conciliar los documentos después.

## 2. Lista de cotejo clínica

La responsable sanitaria debe confirmar para los servicios efectivamente prestados los requisitos de las NOM-004 y NOM-013 y sus modificaciones aplicables. Revisar por paciente, marcando no aplica solo con justificación:

- [ ] Identificación: tipo, nombre y domicilio del establecimiento; institución y propietario cuando corresponda; nombre, sexo, edad y domicilio del paciente y demás datos exigibles.
- [ ] Historia clínica: interrogatorio y antecedentes, padecimiento actual, exploración correspondiente a odontología, estudios relevantes, diagnóstico, pronóstico e indicación terapéutica.
- [ ] Nota de evolución en cada atención, con evolución, estudios pertinentes, diagnóstico, pronóstico y tratamiento; si hay medicamentos, dosis, vía y periodicidad.
- [ ] Odontograma y periodontograma, seguimiento y demás elementos odontológicos aplicables según NOM-013, apartado 9.
- [ ] Documentos de interconsulta, referencia o traslado, cuando correspondan.
- [ ] Consentimiento informado para los supuestos aplicables, con contenido y firmas exigidos; verificar caso por caso. El consentimiento clínico es distinto del consentimiento de tratamiento de datos personales.
- [ ] Se respondió afirmativamente sobre consentimientos, pero no se identificaron los procedimientos ni se recibieron formatos; verificar cuáles existen, su aprobación y contenido antes de usarlos o adaptarlos.
- [ ] Notas y reportes con identificación requerida, fecha, hora, nombre completo y firma aplicable del autor; lenguaje técnico legible y sin enmendaduras.
- [ ] Estudios, interpretación, recetas, documentos asociados y localización de sus originales cuando proceda.

## 3. Ficha de control del expediente

Formato de trabajo; no sustituye la historia clínica ni la revisión profesional:

- Folio: __________  Paciente: __________  Fecha de apertura: __________
- Ubicación de papel: __________  Ubicación digital: __________
- Responsable de custodia: __________  Último acto médico: __________
- Historia clínica: __________  Notas de evolución: __________
- Estudios y recetas: __________  Consentimientos: __________
- Odontograma y periodontograma: __________  Otros documentos: __________
- Faltantes, justificación y fecha de resolución: __________

## 4. Integridad y firma

Se solicita firma electrónica de la dentista; proveedor y mecanismo no se han identificado. El profesional documenta cada atención y firma conforme a la modalidad y disposiciones aplicables. Una sesión o URL firmada no equivale automáticamente a firma de nota clínica. Antes de habilitarla, definir con revisión jurídica la solución, identidad del firmante, evidencia de integridad, verificación y conservación. Registrar correcciones como nuevas entradas atribuibles a la dentista, con fecha y motivo, sin destruir el original. Estas funciones aún no están implementadas. Las notas de organización no sustituyen notas clínicas.

## 5. Custodia y conservación

Conservar el expediente por al menos cinco años desde el último acto médico, considerando otros plazos o impedimentos aplicables. La fecha de una cita programada o el último archivo cargado no prueban por sí solos la fecha del último acto médico. Designar responsable, inventariar todas las copias y medios y revisar cada eliminación con asesoría; no eliminar automáticamente al cumplir cinco años. Mantener restricción de acceso durante todo el periodo de conservación.

## 6. Respaldo y recuperación

La dentista es responsable de custodia y solicita respaldos mensuales. Se informa que la base de prueba en Neon está respaldada; falta comprobar la configuración, el alcance, la retención y una restauración efectiva, así como los respaldos de archivos. Una frecuencia mensual puede implicar hasta un mes de pérdida de datos: evaluar con la dentista copias más frecuentes y el procedimiento en papel. Neon y Vercel se reportan configurados; R2 aún no. Pendiente verificar el entorno real, cifrado y custodia de claves, ubicación independiente y control de acceso, tanto para PostgreSQL como para objetos. Probar periódicamente la restauración en un entorno aislado usando datos ficticios, comprobando correspondencia entre metadatos y archivos. Documentar fecha, versión, origen, resultado, incidencias y responsable; no registrar contenido clínico ni secretos en la evidencia.

## 7. Privacidad y acceso

Antes de usar datos reales, completar y revisar aviso de privacidad, inventario de datos, finalidades, medios para derechos ARCO, responsables y encargados, proveedores y sus ubicaciones reales. Determinar con asesoría la base jurídica y el consentimiento aplicable, incluidas excepciones. No confundir comunicación a un encargado con transferencia a terceros sin verificar su relación legal. Actualizar la referencia del documento previo: la ley federal de 2025 exige revisar artículos 7 a 9; su artículo 9 contempla excepciones. Verificar cuentas individuales, acceso mínimo, baja de usuarios, bucket privado, cifrado, registro de accesos, incidentes y configuración real de los proveedores. No afirmar que estos controles funcionan en producción sin evidencia.

## 8. Prueba integral con datos ficticios

Fecha y entorno: __________  Responsable: __________  Resultado: pendiente.

1. Crear un paciente ficticio y localizar todas las partes de su expediente.
2. Integrar historia, nota de evolución, identificación y firma mediante el mecanismo aprobado; adjuntar documentos ficticios aplicables.
3. Comprobar acceso autorizado y denegación sin sesión; comprobar registro de acceso a archivos y cambios que procedan.
4. Registrar una corrección sin perder el original; verificar identidad y fecha.
5. Restaurar base y archivos desde una copia en entorno aislado; comprobar que el índice y los documentos coinciden.
6. Comprobar que el procedimiento de custodia impide una eliminación anticipada y que se documenta la fecha del último acto médico.
7. Registrar fallas y repetir la prueba después de corregirlas. No marcar pasos como aprobados sin evidencia reproducible.

## 9. Liberación y revisión

- [ ] Responsable sanitaria revisó el contenido y los formatos clínicos.
- [ ] Asesoría jurídica revisó aviso, consentimiento, firma, derechos ARCO y relación con proveedores.
- [ ] Responsable técnica verificó accesos, configuración real, respaldos y prueba de restauración.
- [ ] Se evaluaron las NOM-004, NOM-013 y NOM-024 según el uso y las disposiciones vigentes; se documentaron requisitos, evidencia y excepciones.
- [ ] Se resolvieron defectos de la prueba ficticia y se documentó la fecha, responsables y evidencias sin datos sensibles.
- [ ] La responsable autorizó el uso del flujo con datos reales conforme a los controles del proyecto.

La evaluación de conformidad por un organismo acreditado y aprobado puede solicitarse conforme al numeral 5.21 de la NOM-004. La conclusión depende del expediente real, la operación y la infraestructura; este documento no constituye certificación.

## Fuentes oficiales

- [NOM-004-SSA3-2012, expediente clínico](https://sidof.segob.gob.mx/notas/docFuente/5272787).
- [NOM-013-SSA2-2015, enfermedades bucales](https://dof.gob.mx/normasOficiales/6264/salud2a11_C/salud2a11_C.html); comprobar modificaciones aplicables.
- [NOM-024-SSA3-2012, sistemas de registro electrónico](https://platiica.economia.gob.mx/normalizacion/nom-024-ssa3-2012/).
- [Ley Federal de Protección de Datos Personales en Posesión de los Particulares](https://www.diputados.gob.mx/LeyesBiblio/pdf/LFPDPPP.pdf).
