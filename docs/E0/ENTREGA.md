# Entrega E0 — Observatorio de Abastecimiento Inteligente para Consultorios de Colima

**Integrantes:** Adrián y Ángel. **Repositorio:** [trusted-data-lab](https://github.com/alejandro20050406/trusted-data-lab).

La [propuesta](propuesta.md) plantea el abastecimiento para consultorios médicos y dentales, una entrevista con la dentista Amaranta, preguntas E1, E2 y E3 y un plan de fuentes.

## Máquina de captura

La [revisión de fuentes y serie](fuentes-y-serie.md) identifica el IPC de salud en Bronce y distingue la propuesta odontológica actual del historial de la entrega. La [verificación de referencias](../referencias-entrega-E0-E3.md) conserva los puntos de corte.

El integrante que solicitó la revisión informó que la entrevista duró una hora y se realizó el 21 de noviembre de 2026. La minuta verificable sigue pendiente y la fecha informada es posterior al plazo E0.

- El piloto odontológico captura las fuentes originales: Imdent, Tu Universo Dental y Dentalink Market. El 12 de noviembre de 2026 se verificó localmente una captura correcta de las tres páginas.
- Ejecutar `python scripts/captura_dental.py` desde la raíz del proyecto. Las pruebas se ejecutan con `python -m unittest discover -s tests`.
- El flujo de captura admite ejecución diaria y manual. GitHub registró una ejecución manual el 11 de noviembre y ejecuciones programadas exitosas el 12 y el 13. Véase [fiabilidad E1](../E1/fiabilidad.md).
- La captura institucional previa del ISSSTE se conserva como antecedente separado. DENUE y las fuentes de precios para otras especialidades siguen pendientes. Ver [plan de captura](captura-bronce.md).
- Una versión anterior de la ficha mencionaba una indicación docente sobre los 36 periodos. Falta confirmación directa de esa indicación. Se conserva el requisito del documento base y se documentan los dos cortes nacionales que superan la longitud.

Los registros individuales y las [metas de calidad](../../calidad/objetivos.md) se contrastaron en la [retrospectiva PSP](../E3/calidad/retrospectiva-psp.md). Las capas Plata y Oro y sus resultados posteriores constan en la [ficha E1](../E1/ENTREGA.md).
