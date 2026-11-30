# Calidad E3 (temas 4.3 a 4.7)

| Tema | Documento | Estado |
| --- | --- | --- |
| 4.3 Cierre de la auditoría | [cierre-auditoria.md](cierre-auditoria.md) | Sin reporte de auditoría recibido; nada que cerrar y criterio no verificable |
| 4.4 a 4.6 MoProSoft, CMMI y comparativa de modelos | [modelos-proceso.md](modelos-proceso.md) | Autoevaluación con evidencia y brechas |
| PSP: retrospectiva E0 a E3 | [retrospectiva-psp.md](retrospectiva-psp.md) | Generada desde los registros; exactitud de estimación, fases y rendimiento de revisión no calculables por falta de columnas |
| 4.7 Tendencia actual | [tendencia-observabilidad.md](tendencia-observabilidad.md) | Observabilidad de datos aplicada al observatorio |
| Sello TDL | [../sello-tdl.md](../sello-tdl.md) | Mediciones reales en [`evidencia/`](evidencia/) |

Para regenerar lo que sale de scripts:

```powershell
.\.venv\Scripts\python.exe -m scripts.retrospectiva_psp
.\.venv\Scripts\python.exe -m scripts.escanear_secretos --salida docs/E3/calidad/evidencia/secretos.json
.\.venv\Scripts\python.exe -m coverage run --branch --source=src,scripts -m unittest discover -s tests
.\.venv\Scripts\python.exe -m coverage json -o docs/E3/calidad/evidencia/cobertura.json
.\.venv\Scripts\python.exe -m scripts.verificar_reproducibilidad --salida docs/E3/calidad/evidencia/reproducibilidad.json
.\.venv\Scripts\python.exe -m scripts.medir_sello_tdl
```
