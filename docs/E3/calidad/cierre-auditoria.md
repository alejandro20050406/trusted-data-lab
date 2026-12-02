# Cierre de la auditoría (Calidad 4.3)

**Estado: sin reporte de auditoría recibido. No hay hallazgos que cerrar y el criterio «0 hallazgos críticos abiertos» no se puede verificar.**

## Qué pide la E3 y qué hay

La E2 terminaba cuando «existe un reporte de auditoría de su sistema hecho por otro equipo». La E3 pide cerrar cada hallazgo de ese reporte con su acción correctiva, su evidencia y su estado, sin dejar abierto ningún hallazgo crítico.

El 30 de noviembre de 2026 el equipo confirmó que **no recibió ese reporte**. No está en el repositorio, en `docs/E2/ENTREGA.md` ni en la relatoría E2. Tampoco lo tiene el equipo fuera del repositorio.

El usuario volvió a confirmar el 1 de diciembre la ausencia de reportes E2. El [protocolo de coordinación](../../E2/auditoria-cruzada.md) conserva el formato y el borrador para ambas auditorías.

## Lo que no se hizo, a propósito

- No se redactó un reporte en nombre del equipo auditor ni se inventaron hallazgos para cerrarlos.
- No se presentan los defectos internos de `calidad/defectos-*.csv` como si fueran hallazgos de auditoría. Son registros PSP del propio equipo y tienen su propia [retrospectiva](retrospectiva-psp.md).
- No se marca el criterio del Sello como cumplido: con cero hallazgos recibidos, «0 críticos abiertos» sería verdadero solo en el papel.

## Tabla de cierre

| Hallazgo | Severidad | Responsable | Acción correctiva | Evidencia | Fecha | Estado |
| --- | --- | --- | --- | --- | --- | --- |
| Sin reporte recibido | — | Equipo auditor, por confirmar | Coordinar la solicitud de reporte | Confirmación del usuario | 1 de diciembre de 2026, fecha de revisión | Pendiente del reporte |

## Qué hacer cuando llegue el reporte

1. Guardar el texto original sin cambios en `docs/E3/calidad/auditoria-recibida.md`, con el nombre del equipo auditor y la fecha de recepción.
2. Copiar cada hallazgo a la tabla de arriba con la severidad que le dio el auditor. Si no la trae, clasificarla con el equipo auditor, no por cuenta propia.
3. Por cada hallazgo, enlazar la evidencia de la corrección: commit, archivo, prueba automática o medición. Un hallazgo sin evidencia queda «abierto».
4. Volver a correr `python -m scripts.medir_sello_tdl` y actualizar la fila de auditoría en [la solicitud del Sello](../sello-tdl.md).

## Controles que un auditor podría revisar hoy

Como referencia para quien audite, estas son las evidencias de calidad que ya existen. No sustituyen la auditoría.

| Control | Evidencia |
| --- | --- |
| Pruebas automáticas en cada push | `.github/workflows/e1.yml`, `e2.yml`, `consultorio.yml`; cobertura de las pruebas Python medida en [la solicitud del Sello](../sello-tdl.md) |
| Contrato de la capa publicada | `src/contrato_oro.py`; `scripts/publicar_dataset_e3.py` se niega a publicar con una violación |
| Linaje y alteraciones | SHA-256 por archivo Bronce en `oro_inventario.csv` y `SHA256SUMS.txt` del dataset |
| Fallas de entrada sin abortar | `errores_entrada` en `src/e1.py`; 9 fallas inyectadas, 0 corridas abortadas ([optimizacion.md](../optimizacion.md)) |
| Secretos | [`evidencia/secretos.json`](evidencia/secretos.json) |

## Uso de IA

Claude Code redactó esta página. La confirmación de que no existe el reporte es del equipo.
