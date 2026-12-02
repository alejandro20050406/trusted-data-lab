# Solicitud de auditoría cruzada (borrador, sin enviar)

> **Estado: no enviado.** Nadie ha mandado estos mensajes. Requieren autorización de quien firma. Hasta que el equipo auditor entregue su informe, el criterio «Hallazgos críticos abiertos = 0» del Sello TDL es **pendiente externo** (responsable: docente y equipo auditor; consecuencia: no hay sello).

## 1. Mensaje al docente: identificar al equipo asignado

Asunto: Equipo asignado para la auditoría cruzada de E1 · Trusted Data Lab

Profesor/a:

Somos el equipo de Adrián y Ángel (Observatorio de Abastecimiento Inteligente Colima, repositorio `alejandro20050406/trusted-data-lab`). Todavía no tenemos registrado qué equipo audita nuestro E1 ni a quién debemos auditar nosotros. ¿Nos puede indicar la asignación y un contacto?

Con ese dato queremos cerrar antes del 4 de diciembre, 23:59 (hora de Ciudad de México), el criterio de hallazgos críticos del Sello TDL. Gracias.

## 2. Mensaje al equipo auditor: pedir su informe sobre E1

Asunto: Informe de auditoría de E1 · Trusted Data Lab

Hola:

Les agradeceríamos su informe de auditoría sobre nuestra entrega E1. Para que sea reproducible, la referencia es la etiqueta `e1` del repositorio y, para el corte actual, el SHA que publicaremos en `docs/E4/ENTREGA.md`. El kit de reproducción está en `REPRODUCIR.md`.

Para cada hallazgo les pedimos: severidad (crítico, mayor, menor), evidencia (archivo, línea o salida) y qué debe cambiar. Nos comprometemos a responder cada uno con commit y prueba, y a pedirles confirmación del cierre. Necesitamos el informe antes de las 12:00 del 4 de diciembre para poder atender los críticos dentro del plazo.

## 3. Registro de hallazgos (plantilla)

| ID | Hallazgo | Severidad | Evidencia | Acción | Commit | Prueba | Confirmación del auditor (nombre y fecha) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A-01 | | | | | | | |

Reglas del registro:

- Un hallazgo no se marca cerrado sin commit, prueba y confirmación escrita del auditor.
- No se reclasifica la severidad del auditor sin su acuerdo.
- Si no llega informe, el registro queda vacío y así se informa; no se redactan hallazgos ajenos.
