# Análisis multivariado E3: perfiles de las tiendas de Imdent

> Documento generado por `python -m scripts.analisis_multivariado_e3`. No se edita a mano: todas las cifras salen del script.
> Datos: `datos/publicado/e3/oro_inventario.csv` (corte al 2026-11-29, SHA-256 `979d0accdc45b47e…`).
> Tablas y figuras en [`multivariado/`](multivariado/).

## Pregunta, unidad y grupos

La pregunta E3 de la [propuesta](../E0/propuesta.md#preguntas-analíticas) compara zonas urbanas de Colima con datos de DENUE. DENUE nunca se integró y la fuente geoespacial de E2 tiene cinco consultorios, de modo que no hay datos para comparar zonas. Con la aprobación del equipo, el análisis usa lo que el observatorio sí mide y que el PDF del proyecto acepta como grupos (tiendas):

- **Unidad de análisis:** una ficha de producto con precio en el catálogo de Imdent, tomada de la capa Oro publicada (última oferta válida por URL).
- **Grupos (MANOVA):** las tres tiendas de Imdent que publican precio. La cuarta tienda configurada (Dentac) no publica ningún precio y no aparece en Oro.
- **Tamaño de muestra:** 2,087 fichas: Del Caribe 791, Goldentist 46, Q Narvarte 1,250.
- **Filas excluidas:** 1,579 entradas ISSSTE (la fuente no publica precio) y 2 ofertas de Tu Universo Dental y Dentalink (una ficha cada una, insuficiente como grupo). Fichas Imdent sin precio válido: 0.
- **Faltantes:** ninguno en la matriz. Oro solo conserva ofertas con precio; las fichas sin precio quedaron en la cuarentena de Plata y no se imputan aquí.

## Matriz multivariada

El precio de cada ficha no cambió en ninguna de las capturas diarias, por lo que las variables de historial (variación, cambios de precio) son constantes y no se usan. Las cinco variables siguientes salen de la capa Oro:

| Variable | Definición | Lectura de negocio |
| --- | --- | --- |
| `log_precio` | log10 del precio publicado en MXN (precio_observado_mxn). | Nivel de precio. Se usa el logaritmo porque los precios van de unos pesos a cientos de miles. |
| `desv_categoria` | log10(precio) menos la mediana de log10(precio) de su categoría, calculada con las fichas de las tres tiendas. | Caro (positivo) o barato (negativo) frente a productos de su mismo tipo. En sin_clasificar la referencia es el conjunto de productos no clasificados, que no es un tipo homogéneo. |
| `log_surtido` | log10 del número de fichas con precio de la misma categoría en la misma tienda. | Amplitud del surtido alrededor del producto: cuántas alternativas del mismo tipo ofrece esa tienda. |
| `palabras_nombre` | Número de palabras del nombre publicado. | Detalle de la ficha: nombres largos suelen incluir marca, presentación o variante. |
| `digitos_nombre` | Número de caracteres numéricos del nombre publicado. | Especificidad técnica: tallas, calibres, tonos, contenido o medidas escritas en el nombre. |

La capa Oro solo tiene una variable numérica fuerte, el precio. Dos variables derivan de él (`log_precio`, `desv_categoria`), una describe el surtido de la tienda y dos describen el nombre publicado. Las dos últimas son conteos discretos.

Matriz de correlaciones (Pearson), [`correlaciones.csv`](multivariado/correlaciones.csv) y [mapa de calor](multivariado/correlaciones.png); covarianzas en [`covarianzas.csv`](multivariado/covarianzas.csv) y [mapa de calor](multivariado/covarianzas.png):

|  | Precio (log10) | Precio frente a su categoría | Surtido de su categoría (log10) | Palabras en el nombre | Dígitos en el nombre |
| --- | --- | --- | --- | --- | --- |
| Precio (log10) | 1.00 | 0.95 | -0.05 | 0.07 | -0.03 |
| Precio frente a su categoría | 0.95 | 1.00 | -0.17 | 0.10 | 0.01 |
| Surtido de su categoría (log10) | -0.05 | -0.17 | 1.00 | -0.09 | -0.04 |
| Palabras en el nombre | 0.07 | 0.10 | -0.09 | 1.00 | 0.50 |
| Dígitos en el nombre | -0.03 | 0.01 | -0.04 | 0.50 | 1.00 |

La correlación más fuerte es entre precio (log10) y precio frente a su categoría (r = 0.95), esperable porque una se calcula a partir de la otra.

## Normalidad multivariada

Prueba de Mardia ([`src/multivariado_e3.py`](../../src/multivariado_e3.py)), con la convención del paquete MVN de R. La implementación se verificó contra un caso publicado: para *Iris setosa* (n = 50, p = 4) reproduce la asimetría 25.664 (p = 0.1772) y la curtosis 1.295 (p = 0.1953) del manual de MVN; la prueba está en [`tests/test_multivariado_e3.py`](../../tests/test_multivariado_e3.py).

| Conjunto | n | Asimetría χ² (35 gl) | Curtosis z |
| --- | --- | --- | --- |
| Todas las fichas | 2,087 | 3,874.2 (p < 0.0001) | 34.40 (p < 0.0001) |
| Del Caribe | 791 | 1,696.6 (p < 0.0001) | 21.08 (p < 0.0001) |
| Goldentist | 46 | 406.6 (p < 0.0001) | 13.57 (p < 0.0001) |
| Q Narvarte | 1,250 | 2,109.5 (p < 0.0001) | 16.44 (p < 0.0001) |

![Q-Q de distancias de Mahalanobis](multivariado/qq_mahalanobis.png)

**Interpretación.** Se rechaza la normalidad multivariada, tanto en conjunto como dentro de cada tienda. En la gráfica Q-Q las distancias de Mahalanobis se separan de la recta en la cola superior: hay fichas mucho más alejadas del centro de lo que predice una normal de 5 dimensiones. Era previsible: dos variables son conteos discretos y los precios incluyen extremos (39 fichas con precio menor a 10 MXN y un máximo de $280,000). **Consecuencia para el MANOVA:** los valores p de Wilks y Pillai suponen normalidad, así que no se toman al pie de la letra. Se reporta además un valor p por permutación de la traza de Pillai, que no supone normalidad, y se da más peso a Pillai, el estadístico más robusto cuando fallan los supuestos.

## Componentes principales

Las variables se estandarizan (media 0, desviación 1) antes de calcular, porque están en escalas distintas; el PCA se hace sobre la matriz de correlaciones. Las cargas son correlaciones entre cada variable y cada componente.

|  | Valor propio | Varianza explicada | Acumulada |
| --- | --- | --- | --- |
| CP1 | 1.993 | 0.399 | 0.399 |
| CP2 | 1.497 | 0.299 | 0.698 |
| CP3 | 0.970 | 0.194 | 0.892 |
| CP4 | 0.495 | 0.099 | 0.991 |
| CP5 | 0.045 | 0.009 | 1.000 |

![Gráfica de sedimentación](multivariado/sedimentacion.png)

Con el criterio de Kaiser (valor propio mayor que 1) se retienen 2 componentes; el tercero queda en 0.97 y se interpreta porque representa una sola variable que los otros dos no cubren. Los dos primeros explican 69.8% de la varianza y los tres primeros 89.2%.

|  | CP1 · Índice de precio relativo | CP2 · Especificidad de la ficha | CP3 · Amplitud del surtido |
| --- | --- | --- | --- |
| Precio (log10) | 0.95 | -0.20 | 0.16 |
| Precio frente a su categoría | 0.98 | -0.15 | 0.04 |
| Surtido de su categoría (log10) | -0.24 | -0.16 | 0.96 |
| Palabras en el nombre | 0.24 | 0.83 | 0.08 |
| Dígitos en el nombre | 0.11 | 0.85 | 0.14 |

- **CP1 · Índice de precio relativo.** Cargan fuerte el precio (0.95) y el precio frente a su categoría (0.98). Un valor alto indica una ficha cara en términos absolutos y también para su tipo de producto.
- **CP2 · Especificidad de la ficha.** Cargan las palabras (0.83) y los dígitos del nombre (0.85). Un valor alto indica una ficha que escribe marca, medida, tono o presentación. El precio carga poco en este componente (-0.20), y sus puntajes no están correlacionados con los de CP1 (los componentes son ortogonales); eso no significa que el detalle de la ficha no tenga ninguna relación con el precio.
- **CP3 · Amplitud del surtido.** Lo forma casi solo el surtido (0.96): cuántas alternativas de la misma categoría ofrece la tienda.
- CP4 y CP5 no se nombran: juntos explican 10.8% y sus cargas solo separan variables ya cubiertas.

Cada nombre se comprueba en el script: si alguna variable que lo sustenta carga con |r| < 0.5, el componente se publica como «sin nombre de negocio».

![Biplot](multivariado/biplot.png)

**Lectura del biplot.** Las flechas de precio apuntan a la derecha (CP1) y las del nombre hacia arriba (CP2), casi en ángulo recto: el nivel de precio y el detalle de la ficha son dimensiones independientes en estos datos. El surtido apunta ligeramente a la izquierda en el plano CP1-CP2 porque su peso está en CP3.

## MANOVA: ¿las tiendas tienen perfiles distintos?

Hipótesis nula: el vector de medias de las 5 variables es el mismo en las tres tiendas. Se calculó con `statsmodels` (`MANOVA.from_formula`).

| Estadístico | Valor | F | gl | p |
| --- | --- | --- | --- | --- |
| Lambda de Wilks | 0.6564 | 97.45 | 10, 4160 | p < 0.0001 |
| Traza de Pillai | 0.3550 | 89.81 | 10, 4162 | p < 0.0001 |
| Pillai por permutación (999 permutaciones, semilla 20261130) | 0.3550 | — | — | p = 0.0010 |

**Supuestos verificados.**

| Supuesto | Resultado | Veredicto |
| --- | --- | --- |
| Normalidad multivariada | Se rechaza la normalidad multivariada, tanto en conjunto como dentro de cada tienda. | No se cumple |
| Homogeneidad de matrices de covarianza | M de Box = 419.1, χ² = 410.2, 30 gl, p < 0.0001 | No se cumple |
| Tamaño de grupo | Del Caribe 791, Goldentist 46, Q Narvarte 1,250; todos mayores que p = 5 | Se cumple, pero muy desbalanceado |
| Independencia | Cada ficha es una URL distinta; fichas de la misma tienda comparten políticas de precio | Parcial |

La M de Box es sensible a la falta de normalidad y con n grande rechaza diferencias pequeñas, pero aquí el rechazo es claro. Con covarianzas distintas y grupos desbalanceados, Wilks puede ser engañoso; Pillai es el estadístico recomendado y la permutación confirma el resultado sin suponer normalidad.

**Interpretación.** Las tres tiendas difieren en su perfil multivariado (Pillai = 0.355; Wilks = 0.656; 1 − Λ = 0.34, una medida aproximada del tamaño del efecto multivariado). Los centros en el espacio de componentes muestran de dónde viene la diferencia:

| Tienda | Fichas | Precio mediano | Centro CP1 (precio) | Centro CP2 (ficha) | Centro CP3 (surtido) |
| --- | --- | --- | --- | --- | --- |
| Del Caribe | 791 | $770.00 | 0.83 | -0.11 | -0.03 |
| Goldentist | 46 | $3,490.00 | 2.12 | -0.64 | -1.20 |
| Q Narvarte | 1,250 | $149.25 | -0.60 | 0.09 | 0.06 |

Ordenadas por su centro en CP1 (precio), de más barata a más cara: Q Narvarte, Del Caribe, Goldentist. La distancia entre centros es mayor en CP1 (rango 2.73) que en CP2 (rango 0.73): la diferencia entre tiendas está sobre todo en el precio y menos en cómo escriben sus fichas. En CP3 el centro más bajo es el de Goldentist; esto no es un hallazgo independiente, porque `log_surtido` cuenta fichas por tienda y categoría y una tienda con catálogo chico tiene surtido bajo por construcción. Goldentist tiene 46 fichas y su centro es el menos preciso.

**Sensibilidad sin `log_surtido`.** Como esa variable depende de la tienda por construcción y toma el mismo valor en todas las fichas de una celda, el MANOVA se repitió con las otras 4 variables: Wilks = 0.7059 (F = 98.97, p < 0.0001), Pillai = 0.2959 (F = 90.39, p < 0.0001) y Pillai por permutación p = 0.0010. La conclusión de que las tiendas difieren se mantiene sin esa variable.

### Por qué no es lo mismo que correr varios ANOVA separados

Con 5 ANOVA separados, cada uno a α = 0.05, la probabilidad de al menos un falso positivo si ninguna diferencia fuera real sube a 1 − 0.95^5 = 22.6% (si las pruebas fueran independientes). El MANOVA hace una sola prueba con un error tipo I de 5 %. Además, los ANOVA ignoran que las respuestas están correlacionadas: aquí el precio y el precio frente a la categoría tienen r = 0.95, de modo que dos ANOVA «significativos» cuentan casi la misma evidencia dos veces. El MANOVA usa la matriz de covarianzas completa y puede detectar diferencias que solo aparecen en la combinación de variables. Como contraste, los ANOVA separados dan 5 de 5 variables con p < 0.05:

| Variable | F | p |
| --- | --- | --- |
| Precio (log10) | 388.68 | p < 0.0001 |
| Precio frente a su categoría | 414.32 | p < 0.0001 |
| Surtido de su categoría (log10) | 78.34 | p < 0.0001 |
| Palabras en el nombre | 4.79 | p = 0.0084 |
| Dígitos en el nombre | 4.55 | p = 0.0107 |

## El mapa para el cliente

![Mapa de componentes principales](multivariado/mapa_componentes.png)

El mapa está publicado en el tablero público del consultorio, en la ruta `/observatorio` ([`consultorio/app/observatorio/page.tsx`](../../consultorio/app/observatorio/page.tsx)), con los datos de [`mapa-pca.json`](../../consultorio/lib/observatorio/mapa-pca.json) que genera este script.

**Interpretación para el cliente.** Cada punto es un producto de una de tres tiendas en línea. Hacia la derecha están los productos más caros, en pesos y frente a otros de su tipo; hacia arriba, los que describen mejor marca, medida o presentación en su nombre. Q Narvarte concentra los productos de menor precio (mediana $149.25) y Goldentist los de mayor precio (mediana $3,490.00), pero las nubes se traslapan: en cualquier tienda hay productos caros y baratos, y comparar un producto concreto exige revisar marca y presentación. Los dos ejes resumen 70% de la información de las cinco variables; el resto queda fuera del mapa.

## Limitaciones

- Los grupos no son las zonas de Colima que planteó E0, sino tiendas de una plataforma con sede fuera de Colima. El resultado describe esas tiendas, no el mercado local.
- Las categorías son heurísticas por texto; 1,376 de 2,087 fichas son `sin_clasificar`, y para ellas «precio frente a su categoría» compara contra un conjunto heterogéneo.
- No se verificó que productos de tiendas distintas sean equivalentes; las tiendas no comparten ningún nombre de producto idéntico.
- No hay normalidad multivariada ni homogeneidad de covarianzas; los valores p paramétricos son orientativos y la conclusión se apoya en la permutación.
- Goldentist tiene 46 fichas; su centro y su covarianza son poco precisos.
- `log_surtido` se asigna por celda tienda × categoría: depende de la tienda por construcción y las fichas de una misma celda comparten valor. Por eso se reporta el MANOVA sin esa variable.
- Los precios son observaciones de un día, no cotizaciones, y no incluyen envío.

## Reproducción

Desde la raíz del repositorio, con el entorno de [`requirements-e3.txt`](../../requirements-e3.txt):

```powershell
.\.venv\Scripts\python.exe -m scripts.analisis_multivariado_e3
```

Regenera este documento, las tablas y figuras de [`multivariado/`](multivariado/) y el JSON del tablero. La corrida es determinista (la permutación usa semilla fija); [`resultados.json`](multivariado/resultados.json) guarda todas las cifras con más decimales. Las pruebas: `.\.venv\Scripts\python.exe -m unittest tests.test_multivariado_e3`.

## Uso de IA

Claude Code escribió el módulo, el script, las pruebas y la primera versión de este texto a partir de la salida del script. La elección de la unidad de análisis y de los grupos la decidió el equipo; la revisión de la interpretación es del equipo.
