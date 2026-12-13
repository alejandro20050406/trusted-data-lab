# Operación de la captura automática

La captura programada comprueba cada fuente y reintenta las pendientes después de 1, 5 y 15 minutos. Las tiendas que ya terminaron no se vuelven a descargar durante la misma ejecución. Solo las capturas completas se copian a Bronce; si alguna fuente sigue fallando, la ejecución termina en error y no genera Plata ni Oro.

El expediente de [operación E4](E4/operacion-y-privacidad.md#operación-y-promoción) describe las autorizaciones del candidato, permisos, retención y promoción. La bitácora de intentos registra el resultado por fuente, la duración y los reintentos. Si el responsable habilita la conservación de artefactos comerciales, GitHub retiene Bronce minimizado, capas y candidato durante 90 días. Archiva los lotes autorizados antes del vencimiento. El flujo procesa el Bronce fijado en la referencia de código y el lote actual.

La [verificación de frescura](../.github/workflows/frescura-captura.yml) comprueba que exista una captura programada exitosa en las últimas 24 horas. Antes exigía una del día UTC, pero GitHub retrasa muchas horas los horarios programados y la revisión podía correr antes que la captura del día. La revisión está prevista para las 15:23 UTC y omite las ejecuciones disparadas manualmente. El responsable de operación debe verificar la entrega de las notificaciones de Actions al habilitar la captura.

Los reintentos no pueden garantizar la disponibilidad de los proveedores ni reconstruir precios que no se observaron durante una interrupción. El cron es una hora objetivo y GitHub puede iniciar ejecuciones más tarde; revisar Actions y el estado de cada fuente ante retrasos o fallos.
