# Tendencia: observabilidad de datos aplicada al observatorio (Calidad 4.7)

## Qué es

La observabilidad de datos aplica a los datos la idea de la observabilidad de sistemas: no basta con saber que el proceso terminó, hay que saber si los datos que produjo son confiables. Suele resumirse en cinco señales: **frescura** (¿llegó el dato de hoy?), **volumen** (¿llegaron tantos registros como se esperaba?), **esquema** (¿cambiaron las columnas o la estructura?), **distribución** (¿los valores se ven como siempre?) y **linaje** (¿de dónde salió cada dato y qué depende de él?). La diferencia con las pruebas es que las pruebas revisan el código con datos conocidos; la observabilidad revisa los datos reales en producción, todos los días.

## Por qué le importa a este observatorio

El producto es un precio en una fecha. Si la captura diaria falla en silencio, o una tienda cambia su HTML y deja de publicar precios, el tablero sigue mostrando datos que parecen actuales. La E3 lo hizo visible: la disponibilidad medida de la captura en 14 días quedó por debajo del 95 % ([solicitud del Sello](../sello-tdl.md)), y los días con falla (respuestas 502 y 504 de Imdent) solo se notan si alguien abre GitHub Actions.

## Lo que el repositorio ya hace

| Señal | Ya existe | Archivo |
| --- | --- | --- |
| Linaje | Cada fila Oro conserva archivo Bronce, registro de origen, fecha UTC y SHA-256; las métricas guardan la lista de registros que las forman | `src/integracion_oro.py`, `datos/publicado/e3/oro_inventario.csv` |
| Esquema | Pandera valida tipos, moneda, URL y rango de precio antes de Plata; el contrato Oro revisa la capa publicada y bloquea la publicación si falla | `src/e1.py`, `src/validacion_lote.py`, `src/contrato_oro.py` |
| Volumen | Cada captura compara tarjetas recuperadas con el total anunciado por la tienda y registra capturas parciales | `src/catalogo_imdent.py` (`total_anunciado`), `scripts/captura_imdent.py` |
| Fallas de entrada | Manifiestos dañados o hashes distintos se registran en `errores_entrada` en lugar de abortar | `src/e1.py` |
| Frescura | Captura programada diaria con evidencia de todos los intentos como artefacto | `.github/workflows/captura-bronce.yml`, `scripts/recoleccion_resiliente.py` |

## Lo que falta y cómo agregarlo

1. **Alerta de frescura.** El candidato E4 incorpora una comprobación a las 15:23 UTC que exige una ejecución programada exitosa para el día UTC cuando la captura está autorizada. La corrida falla si el resultado no está disponible y excluye reintentos manuales. Queda por verificar su ejecución remota y la recepción del aviso. La medición histórica conserva su regla de agrupación documentada. [Workflow](../../../.github/workflows/frescura-captura.yml) · [Operación](../../E4/operacion-y-privacidad.md)
2. **Volumen contra el historial.** Comparar el número de fichas con precio de cada tienda contra la mediana de los últimos 7 días y marcar caídas mayores al 20 %. La tienda Dentac no publica precio en ninguna de sus fichas y solo `diagnostico_faltantes.csv` lo registra; nada avisa.
3. **Distribución.** Guardar por corrida la mediana y el rango intercuartílico del precio por tienda y categoría, y alertar ante cambios bruscos. Detectaría, por ejemplo, un cambio de formato que convierta $1,199.00 en 1.199.
4. **Tablero de salud.** Publicar en la página `/observatorio` la fecha de la última captura correcta y la disponibilidad de los últimos 14 días, para que el cliente vea la frescura del dato junto al dato.

Las cuatro reutilizan lo que ya existe (manifiestos, `resumen.json`, la API de Actions) y no necesitan una herramienta comercial.

## Relación con el Sello TDL

Tres criterios del Sello son señales de observabilidad medidas una vez: disponibilidad (frescura), completitud (esquema y volumen) y reproducibilidad (linaje). Medirlas en cada corrida y no solo al solicitar el sello es el paso que convierte el Sello en una garantía continua.

## Uso de IA

Claude Code redactó esta página a partir de los archivos citados. La elección de la tendencia y las prioridades las revisa el equipo.
