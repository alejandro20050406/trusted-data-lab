# Experimento factorial del extractor Imdent (E2)

## Protocolo

Se eligió la ruta de ingeniería porque el repositorio conserva un lote completo de páginas Bronce y un extractor ejecutable. La ruta de negocio requeriría autorización y coordinación con el cliente, métrica acordada, asignación aleatoria de exposiciones y un registro consentido de respuestas. Esta ejecución técnica no estima efectos de una campaña.

La unidad experimental es una corrida serial sobre todas las páginas de un mismo [lote Bronce](../../datos/bronce/imd_catalogo/20261113T041858593172Z/manifiesto.json). El script verifica el estado y SHA-256 de cada página, decodifica toda la muestra antes del cronómetro y conserva el orden natural de paginación dentro del lote. El banco usa exclusivamente archivos locales. Se cronometra el análisis de HTML y la extracción de productos, total anunciado y enlace siguiente. Se excluyen descargas, pausas de cortesía, lectura inicial, comprobaciones de calidad posteriores y escritura de CSV.

| Factor 2³ | −1 | +1 |
| --- | --- | --- |
| A, metadatos | Dos análisis completos de HTML, uno para total y otro para paginación | Un análisis compartido filtrado a scripts y enlaces |
| B, alcance de productos | Documento completo | Recorte conservador de tarjetas con análisis completo si procede |
| C, selector de productos | Selector CSS | `find_all` con el mismo filtro |

Cada uno de tres bloques temporales contiene las ocho configuraciones una vez, en orden aleatorio independiente con semilla 4434. Cada configuración tiene tres réplicas de proceso completas. El lote fijo es común a todas las corridas. Los bloques representan cambios temporales de la sesión mediante un efecto aditivo. El segundo diseño ejecuta 18 corridas en tres bloques con el recorte fijo, dos niveles de selector y tres estrategias de metadatos (separado completo, compartido completo y compartido filtrado).

Las respuestas son segundos de reloj de pared, número de páginas con error, discrepancias del lote y tarjetas extraídas. Se compara por página el número extraído y el orden de navegación con el manifiesto. Además se coteja el total anunciado y, para cada corrida, el SHA-256 de la estructura canónica completa contra la salida de control. La tasa de error por página usa páginas del lote como denominador. Alteraciones de precio, nombre, URL u otros campos que no cambian el conteo se detectan por el hash de salida. La referencia se produce con la configuración anterior de operación y expresa equivalencia técnica. La veracidad comercial de cada precio no forma parte del ensayo.

El criterio de selección exige cero errores en las tres réplicas. Entre las configuraciones elegibles se escoge la menor mediana. Se repite una corrida confirmatoria fuera del ajuste con verificación de equivalencia y se informa su tiempo. Un benchmark separado contrasta la configuración anterior con la incorporada al código de captura.

## Resultados del 1 de diciembre de 2026

Se ejecutaron 24 corridas factoriales, 18 de dos vías y una confirmación. En cada corrida se analizaron 22 páginas y 1,275 tarjetas. Se observaron 0/528 páginas con error en el 2³, 0/396 en el diseño de dos vías y 0/22 en la confirmación. Las 43 corridas produjeron el mismo SHA-256 estructurado que el control. Estos denominadores cuentan ejecuciones repetidas sobre las mismas páginas.

La combinación con menor mediana fue **metadatos filtrados, recorte de tarjetas y selector nativo**, con 7.119 s frente a 11.049 s de la configuración anterior en el factorial. La confirmación tomó **5.526 s** y reprodujo el conteo y la huella. El tiempo varió entre bloques. La comparación específica de operación usa un [benchmark pareado separado](../E3/optimizacion.md#validación-de-la-configuración-de-captura-elegida-en-e2).

En el 2³, el efecto medio de A fue −3.390 s (ANOVA p = 0.000023), el de B −0.770 s (p = 0.180) y el de C −1.137 s (p = 0.056). Los contrastes dobles y triple están en el CSV de efectos. A nivel exploratorio de 0.05, el ajuste respaldó un efecto de la estrategia de metadatos, con evidencia insuficiente para las otras pruebas de tratamiento e interacción. El bloque mostró variación temporal (p = 0.00187).

En el 3×2, la elección de metadatos también mostró un efecto (p = 0.00000625). Las medias con selector nativo fueron 9.266 s con análisis separado, 6.430 s con análisis compartido completo y 5.854 s con análisis compartido filtrado. El ajuste dio p = 0.225 para el selector y p = 0.918 para la interacción. La elección operativa usa las medianas y la comprobación del resultado completo, así que el selector nativo forma parte de la configuración observada con menor tiempo sin que el ensayo establezca su efecto individual al nivel de 0.05.

Los valores p de Shapiro-Wilk fueron 0.843 y 0.200 para 2³ y 3×2, respectivamente. En Levene fueron 0.596 y 0.730. Durbin–Watson sobre el orden de ejecución fue 1.762 y 2.081. No se detectaron desviaciones bajo esos contrastes descriptivos. Con tres réplicas por celda, la potencia para detectar desviaciones es limitada y la inferencia queda condicionada a este lote, algoritmo y sesión.

## Análisis y reproducción

- [Notebook de análisis](../../laboratorio/e2_experimento_imdent.ipynb) y [script de medición y análisis](../../scripts/experimento_imdent_e2.py).
- [Entorno, semilla y manifiesto](../../datos/e2/experimento-imdent/medicion.json), [24 mediciones del factorial 2³](../../datos/e2/experimento-imdent/corridas_2x2x2.csv), [18 mediciones del diseño de dos vías](../../datos/e2/experimento-imdent/corridas_3x2.csv) y [confirmación](../../datos/e2/experimento-imdent/confirmacion.csv).
- [ANOVA 2³](../../datos/e2/experimento-imdent/anova_2x2x2.csv), [efectos y contrastes](../../datos/e2/experimento-imdent/efectos_2x2x2.csv), [ANOVA 3×2](../../datos/e2/experimento-imdent/anova_3x2.csv), [diagnóstico de supuestos](../../datos/e2/experimento-imdent/supuestos.json), [interacción 2³](../../datos/e2/experimento-imdent/interaccion_2x2x2.png) e [interacción 3×2](../../datos/e2/experimento-imdent/interaccion_3x2.png).

ANOVA de efectos fijos sobre segundos, con el término aditivo de bloque y todas las interacciones del tratamiento. Si los residuos muestran desviaciones importantes, los valores p se conservan como diagnóstico del modelo y la decisión usa comparación descriptiva y confirmación independiente del ajuste. Los gráficos Q-Q, de residuo frente a ajustado y de residuo frente al orden permiten detectar anomalías. Shapiro-Wilk y Levene centrado en mediana tienen potencia limitada con tres réplicas. Si cada corrida reproduce los resultados y hay cero errores, la respuesta de error tiene varianza cero y se reporta de forma descriptiva sin ajustar ANOVA.

```powershell
python -m pip install -r requirements-lab.txt
python -m scripts.experimento_imdent_e2 medir --salida salida-experimento-imdent
python -m scripts.experimento_imdent_e2 analizar --salida salida-experimento-imdent
```

Las mediciones nuevas serán distintas. El notebook reproduce los ajustes usando las duraciones históricas del ensayo aquí conservado.

## Matrices teóricas

La [matriz 2⁴ completa](../../datos/e2/experimento-imdent/matriz_teorica_2a4.csv) enumera 16 combinaciones. La [fracción principal 2⁴⁻¹](../../datos/e2/experimento-imdent/matriz_teorica_2a4_mitad.csv) usa D = ABC y conserva ocho combinaciones. Se ahorran 8 corridas por réplica (50 %), o 16 al diseñar dos réplicas. La relación definitoria I = ABCD da resolución IV y los alias A = BCD, B = ACD, C = ABD, D = ABC, AB = CD, AC = BD y AD = BC. Los signos corresponden a la fracción positiva. Las dos matrices son diseños teóricos.
