# Paquete de documentación sin filas de terceros

**Preparado para revisión local.** El paquete contiene el diccionario redactado por el proyecto y esta ficha. Excluye las 3 668 observaciones de los comercios e ISSSTE, así como sus páginas, descripciones y metadatos por fila. Sirve para revisar el esquema y diseñar una integración con fuentes cuyos permisos estén documentados.

Desde la raíz del repositorio:

```text
python -m zipfile -c tdl-e3-esquema.zip datos/publicado/e3/diccionario_datos.csv docs/E3/paquete-sin-datos-de-terceros.md
python -m zipfile -t tdl-e3-esquema.zip
python -m zipfile -l tdl-e3-esquema.zip
```

Si se incorpora una fuente con permiso explícito, verificar cobertura y licencia, confirmar el esquema y volver a generar métricas, análisis, diccionario y huellas. El [corte de trabajo E3](../../datos/publicado/e3/README.md) conserva la evidencia histórica.
