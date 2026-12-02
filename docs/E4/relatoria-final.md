# Relatoría final · Observatorio de Abastecimiento Inteligente Colima

## 1. Qué nos propusimos

El equipo pasó de observar precios de canasta básica a estudiar señales de abastecimiento para un consultorio dental en Colima. Definió tres preguntas comunes a las materias. Cómo se obtienen y validan los datos, qué decisiones permiten los resultados y cómo un tercero comprueba el sistema. [Propuesta y cambio de alcance](../E0/propuesta.md) · [Etiquetas originales](../referencias-entrega-E0-E3.md)

## 2. Qué hicimos

| Etapa | Trabajo registrado | Evidencia de proceso |
| --- | --- | --- |
| E0 · 2–6 nov. | Propuesta inicial y etiquetas posteriores. La propuesta dental, la entrevista reportada y la serie de salud se incorporaron después. | [Ficha E0](../E0/ENTREGA.md) |
| E1 · 2–13 nov. | Captura, puerta Pandera, capas y pronóstico. Se registró el alcance de la primera bitácora y se reconstruyeron resultados con evidencia existente. | [Relatoría E1](../relatoria-E1.md) |
| E2 · 17–23 nov. | Integración geoespacial y diseño del experimento de ingeniería. La ejecución conservada y la evaluación ISO ampliaron la entrega después de la etiqueta. | [Relatoría E2](../relatoria-E2.md) |
| E3 · 23–30 nov. | Optimización, mapa descriptivo y preparación de la evidencia del Sello. Los resultados del corte y el dictamen actual abarcan trabajo posterior. | [Relatoría E3](../relatoria-E3.md) |
| E4 · 2–4 dic. | Expediente, reporte, guion, modelo comercial, verificación y preparación de la entrega. | [Ficha E4](ENTREGA.md) |

Las horas y defectos atribuibles se consultan en los registros contemporáneos vinculados por etapa. El expediente conserva los faltantes de estimaciones y fases PSP. [Retrospectiva PSP](../E3/calidad/retrospectiva-psp.md)

## 3. Qué decidimos y por qué

- Se mantuvo el IPC Salud como referencia de presupuesto nacional debido a su serie larga y verificable.
- Se usó un experimento de ingeniería reproducible sobre un lote archivado para que el resultado incluyera tiempos, errores y equivalencia de contenido.
- El mapa E3 se comunica como descripción de las fichas observadas. El desbalance, la heterogeneidad y la posible dependencia limitan el contraste entre tiendas.

## 4. Qué salió mal y cómo lo corregimos

Los resultados y defectos históricos se conservan en las relatorías. El cierre hace explícitos el alcance de los contactos detectados en Bronce, los permisos pendientes y las diferencias de metadatos en la reproducción interna. El estado y la evidencia de cada corrección se siguen en la [matriz](matriz.md).

## 5. Qué aprendimos

En Ingeniería de Datos, una huella, el manifiesto y los motivos de cuarentena permiten explicar el estado de una fila. En Análisis Estadístico, separar alcance comercial, macroeconómico y geográfico determina qué recomendación resiste una revisión. En Calidad, el denominador y la ventana de medición condicionan cuándo se puede hacer una afirmación operativa.

### Adrián · borrador para revisión personal

En Ingeniería de Datos me quedo con la decisión de conservar el identificador, la fecha y la huella del archivo de origen al preparar Oro. En la unión OSM, ese linaje permite volver de las cinco filas del mapa al archivo Bronce y repetir el cálculo. En Estadística, la distancia euclidiana me obligó a precisar lo que comunicamos. La cifra depende de las vías incluidas en el recorte y expresa proximidad geométrica. Para responder una pregunta de accesibilidad necesitaría trayectos y una red vial con cobertura comprobada. En Calidad me parece decisivo verificar la huella del archivo regenerado y dejar registrado el universo comprobado. El CSV de la unión coincidió byte por byte con el de referencia. Ese control sería parte de mi revisión antes de promover otra versión del mapa. [Evidencia de la unión y su reproducción](estadistica-y-psp.md#e2--diseños-geoespacial-y-calidad)

### Ángel · borrador para revisión personal

En Ingeniería de Datos, la separación entre Plata y cuarentena me ayuda a explicar por qué un registro sin precio queda fuera del análisis y cómo se puede revisar su rechazo. En el ensayo sintético, esa decisión se ve en 132 entradas y un registro en cuarentena. En Estadística, el desbalance de 791, 46 y 1,250 fichas entre tiendas y la posible dependencia entre productos del mismo surtido cambiaron lo que presentaría a un comprador. Usaría los dos ejes del mapa para orientar qué comparar y revisaría la equivalencia de los productos antes de usar el resultado en una compra. En Calidad, aprendí a declarar el denominador y el propósito de cada control. La completitud de Oro evalúa campos obligatorios de las filas admitidas y la cuarentena mide un problema distinto. Conservaría ambas cifras junto al corte para que un lector pueda interpretar la pérdida de cobertura. [Mapa y supuestos](../E3/analisis-multivariado.md) · [Ensayo y puerta](operacion-y-privacidad.md)

Ambos textos son borradores redactados con apoyo de Codex. La versión final se incorpora después de que cada integrante confirme o corrija su reflexión y quede registrada la fecha de revisión.

## 6. Evidencias

[Entrega y referencias](ENTREGA.md) · [Verificación](verificacion.md) · [Reporte técnico](reporte-tecnico.md) · [Auditoría y pendientes](matriz.md)

## Uso de IA generativa

Codex se usó para preparar y verificar el cierre documental y técnico, organizar las fuentes versionadas y producir los materiales editoriales de E4. Las cifras se atribuyen a las evidencias de cada etapa. Los borradores de reflexión requieren revisión y aprobación individual.
