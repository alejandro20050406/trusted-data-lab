# Relatoría de etapa E1

Se amplió la captura de Bronce a cuatro tiendas mexicanas de Imdent y se homologaron sus tarjetas con las fichas individuales ya disponibles. Se respetan `robots.txt` y pausas, y se conservan HTML, manifiestos y hashes. Se recuperó la oferta principal individual de la ficha Dentalink cuando la estructura permite identificar vendedor y precio: la ficha de referencia muestra $1,199 MXN y advierte que no hay existencias. El rango de otras ofertas no se usa como ese precio.

Se implementó una puerta Pandera por tipo de fuente. Las ofertas inválidas y las filas institucionales rechazadas mantienen sus razones en cuarentenas separadas. ISSSTE se valida sin inventar precios; una clave con dos niveles de atención se conserva para ambos niveles. Las cuatro claves institucionales en notación científica se rechazan porque sus dígitos originales no pueden confirmarse.

Se añadieron categorías textuales, bandas, escalas por tienda/categoría/día e IQR con tratamiento exploratorio sin alterar el precio observado. La reducción selecciona la última oferta válida por URL en Oro y conserva la historia en Plata. Oro integra en un esquema común ofertas e insumos institucionales, con tipos explícitos y sin atribuir precios a ISSSTE; las correspondencias exactas requieren revisión humana y hashes vigentes.

Para los precios faltantes se priorizó una observación anterior de la misma ficha y, si no existe, una mediana del grupo; las estimaciones permanecen separadas de la cuarentena. En la ejecución local se obtuvieron 14 estimaciones por mediana y 128 pruebas ocultas, con MAPE aproximado de 137.6 %. La validación temporal de 2,088 pares dio 0 % de error en capturas cercanas sin cambios, pero no demuestra precisión futura. Las estimaciones no son cotizaciones ni deben usarse para decisiones de compra; se requieren más variables y validación.

La ejecución local de referencia procesó 4,356 observaciones comerciales, con 4,178 válidas y 178 en cuarentena; 1,579 entradas ISSSTE válidas y 4 rechazadas; y 3,667 filas en Oro. Las filas comerciales incluyen capturas repetidas en distintos momentos. La evidencia y comandos están en [ENTREGA.md](E1/ENTREGA.md). La [ejecución remota final](https://github.com/alejandro20050406/trusted-data-lab/actions/runs/43375811695) terminó correctamente y generó Plata, Oro y ambas cuarentenas. La entrega requiere el tag `e1` sobre el commit final. El formulario oficial todavía no existe según la información proporcionada; el enlace se registrará cuando esté disponible. Los integrantes deben documentar sus tiempos y defectos reales.

## Herramientas de IA

Se usó Claude Code para escribir y depurar el código del pipeline (captura, validación Pandera, Plata y Oro), las pruebas automatizadas y la redacción de la ficha de entrega y de esta relatoría. Las decisiones de diseño, la elección de fuentes y la revisión de resultados fueron del equipo.
