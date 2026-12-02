# Máquina de captura Bronce: piloto odontológico

La captura restaurada emplea las mismas tres páginas y fuentes del piloto original:

1. **Imdent — Depósito Dental Q Narvarte:** [resina Filtek Z350 XT](https://imdent.com/stores/deposito-dental-q-narvarte/products/resina-filtek-z350-xt-4-gr-3m). El depósito se encuentra en Ciudad de México; no se debe presentar como proveedor local.
2. **Tu Universo Dental, Colima:** [resina dental 3M Filtek](https://www.tuuniversodental.com.mx/resina-dental-3m-filtek).
3. **Dentalink Market México:** [jeringa de resina Z-350 XT A2B](https://dentalinkmarket.com/mx/productos/31069-jeringa-de-resina-z-350-xt-color-a2b-4g). Registrar por separado la plataforma y el vendedor efectivo.

El 12 de noviembre de 2026 la ejecución local capturó las tres páginas correctamente en `datos/bronce/odontologia/20261113T022451023084Z/`. Cada archivo conserva el HTML original; el manifiesto registra fuente, URL, fecha UTC, resultado, tamaño, SHA-256 y huella de robots.txt. Una respuesta correcta de las tres fuentes no demuestra que las variantes o presentaciones sean equivalentes, ni existencia o entrega en Colima. El 11 de noviembre de 2026 hubo también una [ejecución manual correcta en GitHub](https://github.com/alejandro20050406/trusted-data-lab/actions/runs/43077854266).

## Ejecución y automatización

Desde la raíz del proyecto: `python scripts/captura_dental.py`. Para ejecutar las pruebas: `python -m unittest discover -s tests`. El extractor revisa robots.txt antes de cada página, limita el tamaño, no sigue redirecciones y registra fallos sin inventar precios.

El [workflow de captura](../../.github/workflows/captura-bronce.yml) se programa diariamente a las 12:23 UTC, admite ejecución manual y conserva artefactos durante 90 días. La versión actual registra los intentos, genera el artefacto de Plata y Oro cuando la captura se completa y versiona Bronce en Git. Las ejecuciones programadas observadas se detallan en la [medición E1](../E1/fiabilidad.md).

Antes de reutilizar o publicar contenido de los proveedores deben revisarse sus términos y permisos; robots.txt por sí solo no concede licencia. Las páginas y condiciones pueden cambiar. La captura del ISSSTE permanece como antecedente separado, no como fuente de esta máquina.

## Alcance y pendientes

Las páginas son una muestra odontológica. La [ficha E1](../E1/ENTREGA.md) describe cómo se homologaron los productos en Plata y Oro. La marca, variante, presentación, envío y vendedor requieren cotejo antes de comparar precios. El documento base pide 36 periodos. El [IPC Salud conservado en Bronce](fuentes-y-serie.md) los supera, con cobertura nacional y una captura posterior al plazo de E0.
