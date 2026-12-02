# Reporte técnico final · Observatorio de Abastecimiento Inteligente Colima

**Corte editorial:** 2 de diciembre de 2026, Ciudad de México. **Base Git auditada:** `58616b3560716bc960bd51c03be7f7a23b93681d`. Los resultados por etapa conservan sus propios cortes y entradas. Véanse la [verificación](verificacion.md) y la [matriz](matriz.md) para el estado del candidato de trabajo.

## Arquitectura, fuentes y linaje

1. **Bronce.** Los extractores registran fecha, origen, archivo y SHA-256. El alcance incluye fichas dentales, el catálogo comercial, el catálogo ISSSTE, IPC Salud vía OCDE/INEGI y nodos/vías OSM. Los permisos deben comprobarse por fuente, alcance y tipo de salida. [Fuentes E0](../E0/fuentes-y-serie.md) · [Ética](../etica-datos.md) · [Privacidad y operación](operacion-y-privacidad.md)
2. **Plata.** `src.e1` ingiere manifiestos, verifica hashes, aplica contratos Pandera y separa cuarentena por motivo y tipo. El diagnóstico analiza faltantes y atípicos, e incorpora transformaciones min-max y z-score, discretización y jerarquías según el propósito. La imputación de evaluación se conserva como análisis exploratorio. [Transformaciones y puerta](../E1/ENTREGA.md) · [Pipeline](../../src/e1.py)
3. **Oro.** La integración produce inventario, geografía y series en contratos separados. Se conservan procedencia, corte y huellas. La resolución de entidades deja equivalencias dudosas bajo revisión. En el corte histórico del Sello, Oro tuvo 3,668 filas y 45,595/45,595 campos obligatorios aplicables completos. La cuarentena conserva el volumen por separado. [Contrato](../../src/contrato_oro.py) · [Datasheet](../E3/datasheet.md) · [Medición](../E3/calidad/evidencia/medicion-corte-2026-12-01.json)
4. **Observatorio.** Las vistas de pronóstico, mapa multivariado y mapa Colima consumen JSON preparados. El JSON conserva identidad de entrada y corte. Las rutas clínicas comparten el proyecto web y tienen controles de autorización propios. El acceso anónimo, el despliegue y la separación de datos deben acreditarse en el destino final. [Rutas y fuentes](../observatorio-E1-E3.md) · [Revisión de seguridad](../seguridad/revision-seguridad.md)

## Análisis y decisiones

| Etapa | Resultado y límites |
| --- | --- |
| E1 · Series | El corte sucesor OCDE tiene 292 meses de IPC Salud nacional hasta octubre de 2026. La selección compara error fuera de muestra y diagnósticos de residuos. Holt–Winters dio RMSE de 0.3722 puntos en los 12 meses de validación. La razón de varianzas del tercio final sobre el inicial fue 2.95 en el ajuste de validación y 2.91 en el definitivo. Se comunica un intervalo de predicción nominal y un escenario nacional de presupuesto. [Serie y modelo](../observatorio-E1-E3.md) · [Notebook histórico](../../laboratorio/e1_series.ipynb) |
| E2 · Experimento | El piloto archivado usa 22 páginas y 1,275 tarjetas por corrida, con bloques y réplicas. El factorial 2³ y el 3×2 se complementan con matrices teóricas 2⁴ y 2⁴⁻¹. La confirmación conservó la huella de control. El benchmark pareado fue 8.720→6.122 s de mediana. La geografía usa distancias euclidianas y la cobertura del extracto OSM. [Diseño](../E2/experimento-imdent.md) · [Benchmark](../E3/optimizacion.md) · [Geoespacial](../observatorio-E1-E3.md) |
| E3 · Multivariado | Las dos primeras componentes resumen 69.8 % de la variación de cinco variables en 2,087 fichas. La selección desigual de tiendas, la posible dependencia entre fichas y las covarianzas heterogéneas limitan la inferencia. El reporte para el cliente comunica el mapa de forma descriptiva. [Análisis E3](../E3/analisis-multivariado.md) · [Reproducciones E0–E3](estadistica-y-psp.md) |

## Calidad, privacidad y auditoría

La primera puerta valida los datos y conserva cuarentena. La segunda ejecuta lint, pruebas, cobertura y escaneo de secretos, junto con comprobaciones de datos bajo su configuración. La tercera exige un resultado estadístico interpretable bajo los supuestos declarados. Las evaluaciones ISO/IEC 25010 y 25012 documentan denominador y límites de la muestra. La auditoría cruzada requiere informes de ambos equipos, seguimiento por hallazgo y confirmación del auditor. La evidencia del Sello permanece condicionada a sus seis criterios. [SQA](../E1/plan-sqa.md) · [CI](../../.github/workflows/e1.yml) · [Evaluación ISO](../E2/evaluacion-calidad.md) · [Auditoría](../E2/auditoria-cruzada.md) · [Sello](../E3/sello-tdl.md)

## Operación y reproducción

Trabajar en un clon limpio y registrar SHA del candidato, dependencias instaladas, conjunto Bronce y fecha UTC. El histórico E3 fija el Bronce comercial en `6cf1d72acf52702f1aedc2f767ac07a0515e7132`. Operar con una copia autorizada y conservar manifestaciones de huellas. La publicación de un dataset con datos comerciales exige acreditar derechos y controles de privacidad. La reproducción interna puede realizarse en un entorno autorizado aun cuando la redistribución esté pendiente. [Política de respaldos](../seguridad/politica-acceso-y-respaldos.md) · [Política de recolección](../operacion-recoleccion.md)

```powershell
git clone <url-autorizada> tdl-verificacion
cd tdl-verificacion
git checkout --detach <sha-del-candidato>
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-e3.txt -r requirements-lab.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests
.\.venv\Scripts\python.exe -m scripts.verificar_reproducibilidad --bronce-ref 6cf1d72acf52702f1aedc2f767ac07a0515e7132 --salida salida-reproduccion-e4.json
```

El comparador registra huellas completas y separa cambios de fecha en `datapackage.json` y en la línea de `SHA256SUMS.txt` que lo referencia. Validar también que cada manifiesto corresponda a sus propios archivos. La referencia interna histórica produjo 21/23 huellas idénticas y dos diferencias de fecha. El verificador debe devolver código cero y ninguna diferencia material. Adjuntar el JSON, las versiones de la instalación y la identidad del revisor para acreditar la prueba independiente. [Verificador](../../scripts/verificar_reproducibilidad.py) · [Comparación histórica](../E3/calidad/evidencia/reproducibilidad.json)

La prueba de Windows con CPython 3.14.0 conserva el [inventario de versiones resueltas](evidencia/dependencias-python-windows.txt) para replicar precisamente ese entorno. En otras plataformas se debe registrar el conjunto resuelto y comparar resultados antes de darlo por equivalente.

En operación, un lote autorizado debe generar resultados de la puerta, capas controladas y un candidato persistente. La promoción requiere validar el contenido y cotejar el corte y los indicadores en la vista anónima. Una restauración se acredita con los hashes antes y después para cada tipo de fuente cubierto. [Operación y privacidad](operacion-y-privacidad.md)

## Aprendizajes y decisión de cierre

El linaje permite investigar discrepancias sin revisar toda la captura. Los resultados del laboratorio deben viajar con el denominador, el corte y los supuestos. Separar disponibilidad de captura, cobertura de análisis y acceso público permite identificar el incidente concreto. La matriz asigna responsables y consecuencias para permisos, observaciones docentes, auditoría, reproducción independiente y entrega. [Relatoría](relatoria-final.md) · [Matriz](matriz.md)
