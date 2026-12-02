# Reproducir los resultados de Trusted Data Lab

Este kit es para una persona que **no pertenece al equipo**. Solo hay que ejecutar un comando y devolver el formulario del final. Reproducir sin ser del equipo es lo que exige el criterio «Reproducibilidad» del Sello TDL (`docs/E3/sello-tdl.md`).

## Requisitos

| Herramienta | Versión | Nota |
| --- | --- | --- |
| Python | 3.12 (la que usa el CI; 3.14 también corrió la verificación interna) | con `venv` y `pip` |
| Git | 2.40 o superior | |
| Red | para instalar `requirements-e3.txt` | |
| Node | 24, solo si se quiere correr `consultorio/` | no hace falta para las huellas |

## Un comando

Desde la raíz de un clon del repositorio, en el commit que se quiere verificar:

```powershell
python -m scripts.verificar_reproducibilidad --bronce-ref 6cf1d72acf52702f1aedc2f767ac07a0515e7132 --salida salida-reproduccion.json
```

El script clona el commit actual en una carpeta temporal, crea un entorno virtual nuevo, instala dependencias, corre `src.e1`, `scripts.publicar_dataset_e3` y `scripts.analisis_multivariado_e3`, y ejecuta las pruebas. Después compara las huellas SHA-256 con lo versionado. `--bronce-ref` fija las capturas Bronce que alimentan el cálculo; sin él, el resultado depende de qué capturas haya en el commit. Si se verifica una referencia final distinta, hay que usar el SHA que indique el equipo.

## Huellas esperadas

Corte interno del 30 de nov. (commit base `58616b3`, Bronce `6cf1d72`, fuente: `docs/E4/reproduccion-base.json`). Estas huellas son el punto de partida; en la referencia final el equipo publica las suyas.

| Archivo | SHA-256 esperado |
| --- | --- |
| `LICENSE.md` | `9df7f7da5c53b8a1bf068973b9c09963242084c8c6270ec1d3b7948d71112456` |
| `README.md` | `2b87b13443dd01e31077128795166082ae3daefbd81ed25ce3e01d04f79f7f08` |
| `SHA256SUMS.txt` (ver regla de `created`) | `8570bbc03c98c0e8f7ae7b9ae77dbba6fe1f1357431a5fca3c18ba9504cf3f7e` |
| `datapackage.json` (ver regla de `created`) | `c05b12313027d63569bcee5610470908702c37c056b1d216d838c1b8b0b4fa77` |
| `diccionario_datos.csv` | `acc2ec73d10b79dae43992060dc4d6a442be00a30a756002d38da6317855f2da` |
| `oro_inventario.csv` | `979d0accdc45b47eef965672fd135510814338b23236099363e89c0ad44bedda` |
| `consultorio/lib/observatorio/mapa-pca.json` | `861ca4387653b66b1bd054ab8b43879bac62212e930dbf257cbf229fbb194d34` |
| `docs/E3/analisis-multivariado.md` | `a63cf525d0cc71d97708c1c24c1799d705b11c3003a02078feb8e4289f5c9573` |
| `docs/E3/multivariado/anovas_separados.csv` | `95c191adb8cf65311db864ba9c025ce845eca0bc08d607108c467a63c1885cc2` |
| `docs/E3/multivariado/biplot.png` | `c17f6442900fcc066414988b2540cfeaccefb81f3d9f37c9bd2fbfd0dc215f5a` |
| `docs/E3/multivariado/correlaciones.csv` | `3dd92f8a218dff95f0dfdc9f31e2df5ed2ef74b5117a85ae7149d835604682cf` |
| `docs/E3/multivariado/correlaciones.png` | `54f4e614aba766efa5c2c04d8ac7aadfcea8f02aa32aeb992912bd0e1f39c49b` |
| `docs/E3/multivariado/covarianzas.csv` | `62211124652cfc0273d63e1946a66569111b99a3a24280867502f37476bc70af` |
| `docs/E3/multivariado/covarianzas.png` | `558174747a99a67404a10e69585684c77987783c97b6869965f8d01a37b558a5` |
| `docs/E3/multivariado/descriptivos_por_tienda.csv` | `72492131924418d61bddcbdcb2a7b0e0887f6b74844e56e5adcd74b456ff45b3` |
| `docs/E3/multivariado/diccionario_variables.csv` | `e4e1da05996cd0b6aaccc21f0e857ae472bd68cba6bf7ed8873ab4cf4e74718e` |
| `docs/E3/multivariado/mapa_componentes.png` | `05c970c156e89d7b5beb91a0b222c08649bd9e1373cda334536f468f343b2ddb` |
| `docs/E3/multivariado/matriz_multivariada.csv` | `a94bfe641a528866730cf3c33ac547ba8b26bdd10fb7addec4bb9ea2bb75681f` |
| `docs/E3/multivariado/pca_cargas.csv` | `87e66a45f3db1a41a6b37b4c16782937d79c9c3fd8c6d0320b64b473d4aa85f2` |
| `docs/E3/multivariado/pca_varianza.csv` | `68e3a00499f89984f3d07e70ac04639fe7d7ba1790a78c28e1a695fbdb6af76f` |
| `docs/E3/multivariado/qq_mahalanobis.png` | `dc9aac62d90b919bef0da292ccc8d96e9bc0ec068c5ae116faa77dbab3320b53` |
| `docs/E3/multivariado/resultados.json` | `b56b3a3806df02e3ab8bc1036d78e10f221fea4abfe9819fe9a75c9aabd2d440` |
| `docs/E3/multivariado/sedimentacion.png` | `195d9170544280cbcb8f4a311c022b57076fbd20f33a562c759c31722fb74f0a` |

## Regla para `created`

`datapackage.json` guarda en `created` el momento de publicación, y `SHA256SUMS.txt` incluye la huella de ese archivo. Por eso esos dos archivos **no** deben coincidir byte a byte. La regla, fijada antes de medir: se comparan sin el campo `created` y sin la línea de `datapackage.json` respectivamente. El resultado `diferencias_reales` del JSON debe ser una lista vacía. Cualquier otra diferencia cuenta como fallo, no como excepción.

## Cómo interpretar la salida

- `completado: true` y `diferencias_reales: []` significa que se reprodujo.
- `diferentes_solo_por_fecha_de_publicacion` puede listar los dos archivos de arriba.
- Si `completado` es `false`, envíe el campo `error` y los `pasos`; no reintente con otras versiones sin anotarlo.

## Formulario de devolución

Complete y envíe a las personas del equipo, junto con `salida-reproduccion.json`:

```text
Nombre y rol de quien reproduce:
¿Pertenece al equipo? (debe ser «no»):
Fecha y hora (con zona):
Sistema operativo y versión:
Versión de Python / Git:
SHA del commit verificado y SHA de --bronce-ref:
completado (true/false):
diferencias_reales (lista):
Diferencias observadas fuera de las esperadas:
Observaciones:
Firma (nombre y fecha):
```

Mientras este formulario no vuelva firmado, el criterio de reproducción por un tercero permanece **pendiente externo** (ver `docs/E4/matriz.md`).
