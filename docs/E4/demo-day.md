# Demo Day · Observatorio de Abastecimiento Inteligente Colima

El evento está previsto para el 2 de diciembre de 2026, hora de Ciudad de México. El expediente no contiene acta, registro del jurado ni grabación del evento. Los responsables aquí indicados constituyen el reparto propuesto.

| Tiempo | Voz | Guion y acción |
| --- | --- | --- |
| 0:00–0:45 | Adrián | «¿Qué señales puede usar un consultorio de Colima para revisar su compra de insumos? Mostramos una referencia nacional, un experimento de ingeniería y una lectura del surtido que observamos.» Mostrar título y pregunta. |
| 0:45–1:35 | Adrián | «México aporta el IPC Salud vía OCDE/INEGI. El piloto de catálogo usa tres tiendas y el mapa territorial usa OpenStreetMap. Cada captura conserva fuente, fecha y huella de entrada. La muestra comercial tiene alcance acotado.» Mostrar el mapa del flujo y distinguir sus fuentes. |
| 1:35–2:30 | Ángel | «Con 292 meses, el pronóstico lleva el índice nacional a un cambio central de 4.0 % para octubre de 2027, con intervalo nominal de 3.0 % a 5.1 %. La varianza de residuos aumenta al final. Lo usaría como escenario de presupuesto.» Mostrar fecha, predicción y alcance. |
| 2:30–3:15 | Ángel | «El benchmark pareado redujo la mediana de procesamiento de 8.720 a 6.122 segundos, con la misma huella de salida. En el mapa de catálogo, dos ejes explican 69.8 % de la variación de 2,087 fichas. Sirve para orientar una revisión por categoría.» Mostrar ambos denominadores. |
| 3:15–4:15 | Adrián | Abrir la vista de ensayo y anotar fecha, recuento y huella anterior. Iniciar una captura aprobada para la sesión o el recorrido de prueba local. Abrir el manifiesto y mostrar el ID de lote, fecha y hash. |
| 4:15–5:05 | Adrián | Mostrar puerta Pandera, fila rechazada y motivo, recuentos de Plata y Oro. Generar el JSON desde el Oro de la corrida. Mostrar verificación de recuento y huella. |
| 5:05–5:55 | Ángel | Recargar la vista y mostrar el cambio de fecha o indicador. Compararlo con el valor de Oro y el hash de entrada del JSON. Identificar en voz alta si se proyecta un ensayo local, un despliegue anónimo comprobado o un video. |
| 5:55–6:35 | Ángel | «La puerta de datos separa los registros rechazados, CI mide pruebas y cobertura, y el análisis comunica sus supuestos. El último corte documentado no alcanza la disponibilidad exigida por el Sello. El dictamen externo y la reproducción independiente también siguen pendientes.» |
| 6:35–7:00 | Adrián | «El piloto entrega una revisión mensual para que el consultorio decida qué cotizar, qué revisar y con qué margen presupuestar. Proponemos validar el servicio en una primera compra.» Cerrar al minuto siete. |

## Preguntas cruzadas · 5 minutos

| Tiempo | Responde primero | Pregunta | Respuesta esperada de ambos |
| --- | --- | --- | --- |
| 0:00–0:50 | Ángel | Ingeniería. ¿Cómo rastreas un valor de pantalla hasta su origen? | JSON y SHA de Oro, contrato, manifiesto de Bronce, fecha, fuente y archivo. |
| 0:50–1:40 | Adrián | Estadística. ¿Cómo explicas el intervalo de 3.0–5.1 %? | Es un intervalo nominal de predicción del IPC nacional bajo los supuestos del modelo. La variación residual al final limita su lectura. |
| 1:40–2:30 | Adrián | Calidad. ¿Qué mide 12/14? | Cobertura binaria de días programados en el corte histórico. Los reintentos manuales se registran por separado. El 95 % sobre 14 días exige 14/14. |
| 2:30–3:20 | Ángel | Ingeniería. ¿Qué ocurre con un precio ausente? | Pandera lo envía a cuarentena, se conserva su motivo y se mantiene el denominador de entrada. |
| 3:20–4:10 | Adrián | Estadística. ¿Qué significa el 69.8 % del mapa? | Es la fracción de varianza de las cinco variables estandarizadas resumida en dos ejes, dentro de esas fichas. |
| 4:10–5:00 | Ángel | Calidad. ¿Qué falta para mostrar el Sello? | La matriz vigente distingue disponibilidad, completitud, cobertura, secretos, auditoría y reproducción. Los dos últimos necesitan intervención externa. |

Si falla la demo, identificar el video como Plan B y aplicar el criterio del documento rector. Si la captura comercial sigue pendiente de permisos o la promoción pública no está acreditada, el lote sintético se usa como ensayo y se registra como tal. La ficha conserva por separado los registros de evento, ensayo y respaldo.

El tramo técnico se ensayó en Chromium sin sesión sobre una copia local. La [grabación](plan-b-ensayo.mp4) registra el cambio de fecha en la ruta real, y el [manifiesto](ensayo-grabado.json) compara las huellas de Oro y del JSON. La comprobación cronometrada de las intervenciones orales y su reparto queda pendiente de Adrián y Ángel.
