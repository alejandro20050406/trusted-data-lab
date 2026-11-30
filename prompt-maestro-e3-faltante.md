# Prompt maestro: completar lo que falta de la E3 (Análisis Estadístico y Calidad)

Pega todo lo que sigue como primer mensaje de una sesión nueva de Claude Code abierta en la raíz de este repositorio.

---

## Rol y objetivo

Trabajas en el repositorio `trusted-data-lab` (observatorio de precios de insumos dentales). La parte de Ingeniería de Datos de la Etapa 3 (E3) ya está entregada y fusionada en `main`: optimización medida, dataset publicado con CC BY 4.0, `docs/E3/datasheet.md`, `docs/E3/ENTREGA.md`, `docs/relatoria-E3.md` y el tag `e3`.

Falta lo que el documento «proyecto 4434#.pdf» (asignación «PROYECTO INTEGRADOR DE MATERIA» del curso «Análisis Estadístico para la Ciencia de Datos» en Google Classroom, sección «E3 · Mapa multivariado y sello») pide para las otras dos materias. Tu tarea es construirlo, con evidencia real, y abrir un PR. **Solo abres el PR: no hagas merge, no crees ni muevas tags, no actives auto-merge.** La persona dueña del repo revisa y fusiona.

Antes de empezar, vuelve a leer el PDF (sección E3, Calidad y Análisis Estadístico) con las herramientas de Drive/Classroom y trabaja contra su texto, no contra este resumen. El «Terminado cuando» de la E3 es: el tablero muestra el mapa de componentes principales interpretado, todos los hallazgos críticos de la auditoría están cerrados y el equipo presenta la evidencia completa para el Sello TDL.

## Reglas que no se negocian

1. **Nada inventado.** Ningún dato, medición, hallazgo de auditoría, tiempo, defecto ni resultado estadístico se fabrica. Todo número sale de un cálculo que corriste en esta sesión, con el comando y la fecha registrados. Si un criterio del Sello no se cumple, la solicitud lo dice con su valor real y qué falta; no se maquilla.
2. **Pregunta antes de suponer.** Si algo depende de información que no está en el repo (el reporte de auditoría de E2, los grupos definidos en E0, qué herramienta de IA se usó en E1 y E2, tiempos reales de cada integrante), pregunta a la persona usuaria con AskUserQuestion y espera. No rellenes con supuestos.
3. **Sin datos personales en el repo.** No incluyas nombres de usuario de Windows, rutas con el usuario, correos ni tokens. Sustituye rutas temporales por `<temporal>`.
4. **Sin secretos.** No imprimas ni guardes claves, tokens ni contraseñas, ni siquiera de prueba.
5. **Ramas y commits.** Crea una rama nueva desde `main` actualizado (`git pull origin main` primero), por ejemplo `trabajo-e3-estadistica-calidad`. Commits atómicos con estilo `feat(E3): ...` / `docs(E3): ...`. Termina cada mensaje de commit con la línea de atribución que indique el arnés de la sesión, y el cuerpo del PR con «🤖 Generated with [Claude Code](https://claude.com/claude-code)». No uses `--no-verify`.
6. **Prosa de documentos en español normal**, clara, sin relleno. El chat contigo puede ser breve.
7. **Plazo.** La entrega E3 vence el 30 de noviembre de 2026 a las 23:59, y lo tardío se evalúa sobre 70. El tag `e3` ya existe sobre el merge del PR #13. **No lo muevas ni lo borres.** Al terminar, avisa a la persona usuaria que decidirá si el tag debe moverse al nuevo merge.
8. **Herramientas.** Usa los skills disponibles (planificación, TDD, revisión de código, seguridad, git-pr-safe), subagentes para explorar y revisar, y graphify para la estructura del proyecto (`graphify-out/` está en `.gitignore`; no se commitea). Declara en cada documento qué hizo una herramienta de IA.

## Paso 0 · Exploración y preguntas (no escribas código todavía)

1. Lee `docs/E0/propuesta.md` y `docs/E0/ENTREGA.md`: de ahí salen los **grupos de comparación definidos en E0** que usa el MANOVA y la unidad de análisis. Cita dónde lo leíste.
2. Lee `docs/E1/ENTREGA.md`, `docs/E2/ENTREGA.md`, `docs/relatoria-E1.md`, `docs/relatoria-E2.md`, `calidad/objetivos.md`, `calidad/tiempo-*.csv`, `calidad/defectos-*.csv` y `.github/workflows/*.yml`.
3. Localiza el **tablero público**. Parte probable: `consultorio/app/(app)/mas/observatorio/page.tsx` y `consultorio/e2e/a13-observatorio.spec.ts`. Confirma qué es, cómo se despliega y cómo se alimenta (de dónde lee datos).
4. Revisa las columnas reales de `datos/publicado/e3/oro_inventario.csv` (3,668 filas: 2,089 ofertas comerciales y 1,579 entradas ISSSTE; la capa Oro solo tiene precio como variable numérica fuerte) y la Plata en `datos/e1/`.
5. Pregunta a la persona usuaria, en una sola tanda:
   - ¿Dónde está el **reporte de auditoría** que hizo el otro equipo sobre su observatorio (E2)? Necesitas su texto para cerrar los hallazgos. Si no existe en el repo, pídelo; **no lo reconstruyas**.
   - ¿Qué herramientas de IA se usaron en E1 y E2, y para qué?
   - ¿Cuál es la unidad de análisis preferida para la matriz multivariada (tienda, producto, día)? Propón una con su justificación (por ejemplo, tienda × categoría de insumo) y confirma.
   - ¿Hay tiempos y defectos reales de E3 que aún no estén en `calidad/*.csv`?
6. Presenta un plan corto por entregable y espera la aprobación antes de implementar.

## Parte A · Análisis Estadístico (unidad 5)

Implementa un módulo reproducible (`src/multivariado_e3.py` y `scripts/analisis_multivariado_e3.py`, o la estructura que encaje con el repo), con pruebas en `tests/`, usando `numpy`, `pandas`, `scipy`, `statsmodels`, `scikit-learn` y `matplotlib` (agrégalos a `requirements-e3.txt` con versión fija; los ya presentes no se duplican).

1. **Matriz multivariada.** Al menos **cinco variables numéricas** por unidad de análisis, derivadas de datos reales (por ejemplo, precio mediano, dispersión, proporción de productos con precio, número de productos, precio mediano en categorías definidas). Define cada variable en un diccionario. Entrega las matrices de **covarianzas** y de **correlaciones** (CSV y mapa de calor). Documenta tamaño de muestra y tratamiento de faltantes.
2. **Normalidad multivariada.** Prueba de **Mardia** o **Henze-Zirkler** (implementada y verificada contra un caso de referencia conocido) y **gráfica Q-Q de distancias de Mahalanobis** contra la chi-cuadrada con p grados de libertad. Interpreta el resultado con honestidad: si no hay normalidad, dilo y explica la consecuencia para el MANOVA.
3. **PCA.** Estandariza antes de calcular. Entrega la gráfica de sedimentación, la varianza explicada y acumulada, las cargas, y el **biplot**. Cada componente recibe un **nombre de negocio** respaldado por sus cargas (por ejemplo, «índice de precio en básicos»). No nombres un componente que sus cargas no sustenten.
4. **MANOVA** sobre los grupos de E0 con varias respuestas a la vez. Reporta **lambda de Wilks y traza de Pillai** con su F, grados de libertad y p. Verifica y reporta los supuestos (normalidad multivariada, homogeneidad de matrices de covarianza con M de Box o equivalente, tamaños de grupo). Incluye un párrafo sobre **por qué no equivale a correr varios ANOVA separados** (inflación del error tipo I y correlación entre respuestas).
5. **El mapa.** Proyecta las unidades en los dos primeros componentes, coloreadas por grupo, y **publícalo en el tablero** con una interpretación para el cliente en lenguaje claro, sin exagerar ni esconder la incertidumbre. Sigue los lineamientos de diseño ya usados por el tablero y valida que se vea bien y sea accesible (contraste, texto alternativo).
6. Documento `docs/E3/analisis-multivariado.md` con método, supuestos, resultados, limitaciones y cómo reproducirlo (un solo comando). Todas las cifras del texto deben salir del script, no escribirse a mano.

Criterios de aceptación: el script corre de cero con un comando y reproduce las mismas cifras; las pruebas pasan; el mapa aparece en el tablero; los supuestos fallidos están declarados.

## Parte B · Calidad (temas 4.3 a 4.7)

Crea `docs/E3/calidad/` con un documento por punto (o uno integrado con secciones claras):

1. **Cierre de la auditoría.** Con el reporte real en la mano, una tabla: hallazgo, severidad, acción correctiva, evidencia (commit, archivo, prueba o medición) y estado. **Ningún hallazgo crítico puede quedar abierto.** Si no puedes cerrar uno con evidencia, márcalo abierto y dilo; no lo cierres en el papel. Implementa las correcciones que correspondan, con pruebas.
2. **Autoevaluación MoProSoft (NMX-I-059-NYCE) y CMMI.** Evalúa solo las áreas de práctica que aplican a un equipo de dos personas. Para cada una: nivel que alcanzan, evidencia concreta en el repo y lo que falta. Incluye la **tabla comparativa** ISO 9001, MoProSoft, SPICE (ISO/IEC 15504, hoy ISO/IEC 33000), CMMI y PSP/TSP (alcance, enfoque, niveles, certificable o no, cuándo conviene cada uno).
3. **Retrospectiva PSP con sus datos reales.** Calcula, desde `calidad/tiempo-*.csv` y `calidad/defectos-*.csv`: exactitud de las estimaciones de tiempo, defectos inyectados y eliminados por fase, rendimiento de las revisiones, y cómo cambiaron de E0 a E3. Si faltan columnas (fase de inyección, fase de eliminación, tiempo estimado), **pídelas a la persona usuaria; no las inventes**, y propón el formato mínimo para registrarlas.
4. **Tendencia actual** (una página) aplicada al observatorio: elige DataOps, observabilidad de datos, DevSecOps o gobierno de IA con ISO/IEC 42001, y conéctala con algo que el repo ya hace o debería hacer, citando archivos concretos.

## Parte C · Solicitud del Sello TDL

Crea `docs/E3/sello-tdl.md` con una fila por criterio, el umbral, la **medición real**, el comando que la produjo, la fecha y el veredicto (cumple / no cumple). Mide, no estimes:

| Criterio | Umbral | Cómo medirlo |
| --- | --- | --- |
| Disponibilidad medida de la captura | 95 % en los últimos 14 días | Ejecuciones programadas de `captura-bronce.yml` en los últimos 14 días (`gh run list` / `gh api`), éxito sobre ejecuciones esperadas. Explica cómo contaste las esperadas. |
| Completitud de la capa oro (ISO/IEC 25012) | 95 % | Proporción de campos obligatorios no vacíos del contrato Oro (`src/contrato_oro.py`) sobre `oro_inventario.csv`, por columna y global. Define qué campos cuentan y por qué (las filas ISSSTE no llevan precio por diseño). |
| Cobertura de pruebas automáticas | 60 % | `coverage run -m unittest discover -s tests` y `coverage report`, sobre `src/` y `scripts/`. Declara qué se excluyó. Si la cobertura está por debajo, escribe las pruebas que falten antes de solicitar el sello. |
| Secretos expuestos en el repositorio | 0 | Escaneo de secretos sobre todo el historial git (por ejemplo `gitleaks` o `trufflehog`; si no están instalados, dilo y usa una alternativa documentada). Nunca imprimas el valor de un secreto: reporta archivo y commit. |
| Hallazgos críticos de auditoría abiertos | 0 | La tabla de la Parte B. |
| Reproducibilidad | Un tercero clona y obtiene los mismos resultados | Clona el repo en una carpeta temporal limpia, instala desde los requirements y corre el flujo documentado; compara las salidas con las publicadas (huellas SHA-256). Registra el resultado y las diferencias. |

Si algún criterio no llega al umbral, la solicitud lo declara tal cual y el plan para alcanzarlo; solo pide el sello como concedido si todos cumplen con evidencia.

## Parte D · Relatorías y declaración de IA

1. Agrega a `docs/relatoria-E1.md`, `docs/relatoria-E2.md` y `docs/relatoria-E3.md` una sección breve «Herramientas de IA» que diga qué herramienta se usó y para qué, con las respuestas de la persona usuaria. Para la E3 ya conoces los hechos de esta etapa: Claude Code ayudó a perfilar y optimizar el pipeline, a escribir pruebas, scripts, la datasheet y los documentos; las decisiones y la revisión son del equipo. Cada relatoría debe seguir en **máximo dos páginas**.
2. Si esta sesión agrega trabajo a la E3 (análisis, calidad, sello), amplía `docs/relatoria-E3.md` y `docs/E3/ENTREGA.md` con ese trabajo y enlaza los documentos nuevos, sin pasar de dos páginas la relatoría.

## Verificación antes de abrir el PR

- `.venv/Scripts/python.exe -m unittest discover -s tests` sin fallas, y la cobertura medida.
- El flujo completo corre de cero con los comandos documentados.
- Sin secretos ni rutas personales (`git grep` sobre lo nuevo).
- Revisión de tu propio diff con un subagente revisor antes de empujar; corrige lo que sea real.
- Cada afirmación numérica de los documentos coincide con la salida del script que la produjo.

## Entrega

1. Empuja la rama y abre el PR contra `main` con `gh pr create`. El cuerpo resume lo construido, lista las cifras clave con su origen, declara lo que **no** cumple o queda abierto, y enumera lo pendiente para la persona usuaria (revisar, fusionar, decidir si el tag `e3` debe moverse, registrar el enlace en el formulario oficial, completar sus tiempos reales).
2. Tras abrir el PR, consulta su estado con las herramientas de PR de la app (no sondees CI con comandos) y ofrece activar Auto-fix.
3. No hagas merge. Cierra con un resumen honesto: qué cumple, qué no y por qué.
