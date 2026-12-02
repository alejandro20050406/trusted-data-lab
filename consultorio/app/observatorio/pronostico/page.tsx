import type { Metadata } from "next";
import { escala } from "@/lib/observatorio/mapa";
import datos from "@/lib/observatorio/pronostico.json";

export const metadata: Metadata = { title: "Pronóstico de precios de salud · Observatorio" };

const decimal = new Intl.NumberFormat("es-MX", { maximumFractionDigits: 2 });
const mes = new Intl.DateTimeFormat("es-MX", { month: "long", year: "numeric", timeZone: "UTC" });
const fechaMes = (periodo: string) => mes.format(new Date(`${periodo}-01T00:00:00Z`));

function Grafica() {
  const historico = datos.serie;
  const previsto = datos.pronostico;
  const ultimo = historico[historico.length - 1].salud;
  const valores = [...historico.map((fila) => fila.salud), ...previsto.flatMap((fila) =>
    [fila.limite_inferior_95, fila.pronostico, fila.limite_superior_95])];
  const minimo = Math.floor(Math.min(...valores) / 10) * 10;
  const maximo = Math.ceil(Math.max(...valores) / 10) * 10;
  const x = escala([0, historico.length + previsto.length - 1], [50, 678]);
  const y = escala([minimo, maximo], [230, 18]);
  const puntos = (serie: number[], inicio = 0) =>
    serie.map((valor, i) => `${x(i + inicio)},${y(valor)}`).join(" ");
  const cortesY = Array.from({ length: 5 }, (_, i) => minimo + ((maximo - minimo) * i) / 4);
  const inicioPrevisto = historico.length;
  const anchoBanda = previsto.map((fila, i) => `${x(i + inicioPrevisto)},${y(fila.limite_inferior_95)}`)
    .concat(previsto.map((fila, i) => `${x(i + inicioPrevisto)},${y(fila.limite_superior_95)}`).reverse())
    .join(" ");

  return (
    <figure className="flex flex-col gap-2">
      <svg viewBox="0 0 700 258" className="h-auto w-full rounded-lg border border-border bg-background"
        role="img" aria-labelledby="grafica-salud">
        <title id="grafica-salud">Serie mensual del índice nacional de salud y, si está disponible, su pronóstico</title>
        {cortesY.map((valor) => (
          <g key={valor}>
            <line x1="50" x2="678" y1={y(valor)} y2={y(valor)} stroke="currentColor" opacity=".18" />
            <text x="43" y={y(valor) + 4} textAnchor="end" fontSize="12" fill="currentColor">{decimal.format(valor)}</text>
          </g>
        ))}
        {[0, Math.floor(historico.length / 2), historico.length - 1].map((i) => (
          <text key={i} x={x(i)} y="249" textAnchor={i === 0 ? "start" : "end"} fontSize="12" fill="currentColor">
            {historico[i].fecha}
          </text>
        ))}
        <polyline points={puntos(historico.map((fila) => fila.salud))} fill="none" stroke="currentColor" strokeWidth="2" />
        {previsto.length > 0 && <>
          <polygon points={anchoBanda} fill="#1c8d90" opacity=".32" />
          <polyline points={puntos([ultimo, ...previsto.map((fila) => fila.pronostico)], inicioPrevisto - 1)}
            fill="none" stroke="#158486" strokeWidth="3" strokeDasharray="6 4" />
        </>}
      </svg>
      <figcaption className="text-sm text-muted-foreground">
        La línea continua muestra el índice observado. La línea discontinua muestra la estimación y la franja representa
        el intervalo de predicción del 95 %. Valores en puntos de índice.
      </figcaption>
    </figure>
  );
}

export default function Pronostico() {
  const corte = datos.serie[datos.serie.length - 1];
  const horizonte = datos.pronostico[datos.pronostico.length - 1];
  const variacion = (indice: number) => decimal.format((indice / corte.salud - 1) * 100);
  return (
    <main className="mx-auto flex w-full max-w-4xl flex-col gap-6 px-4 py-8">
      <header className="flex flex-col gap-2">
        <h1 className="text-2xl font-semibold">Pronóstico del índice de precios de salud en México</h1>
        <p className="text-muted-foreground">
          {datos.serie.length} observaciones mensuales hasta {fechaMes(corte.fecha)}. {datos.base_indice}.
        </p>
        <p>
          Fuente OCDE, con datos del INPC del INEGI. Consulta del {datos.consultado_utc.slice(0, 10)} (UTC).{" "}
          <a className="text-primary underline" href={datos.url}>Serie original de la OCDE (CSV)</a>
        </p>
      </header>
      <section aria-labelledby="lectura-pronostico" className="flex flex-col gap-2">
        <h2 id="lectura-pronostico" className="text-xl font-semibold">Qué significa para el consultorio</h2>
        {horizonte ? (
          <p>
            Para {fechaMes(horizonte.fecha)}, {datos.modelo} estima una variación de {variacion(horizonte.pronostico)} %
            frente a {fechaMes(corte.fecha)}. Los límites de predicción equivalen a
            {" "}{variacion(horizonte.limite_inferior_95)} % y {variacion(horizonte.limite_superior_95)} %.
            Es un intervalo nominal del modelo. Su cobertura puede variar si cambia la volatilidad del índice.
          </p>
        ) : <p>Los modelos evaluados no superaron el diagnóstico de residuos. La vista muestra la serie observada.</p>}
        <p className="text-muted-foreground">
          El índice resume productos y servicios de salud de hogares en México. Úsalo como referencia económica para
          el presupuesto. Los precios de insumos dentales en Colima dependen de la canasta y sus proveedores.
        </p>
      </section>
      <Grafica />
      {datos.metricas_prueba && datos.metricas_origenes && (
        <section aria-labelledby="validacion-pronostico" className="flex flex-col gap-2">
          <h2 id="validacion-pronostico" className="text-xl font-semibold">Validación de {datos.modelo}</h2>
          <p>
            En la prueba de {fechaMes(datos.periodo_prueba.inicio)} a {fechaMes(datos.periodo_prueba.fin)}, el error
            absoluto medio fue {decimal.format(datos.metricas_prueba.MAE)} puntos, el RMSE fue
            {" "}{decimal.format(datos.metricas_prueba.RMSE)} puntos y el MAPE fue
            {" "}{decimal.format(datos.metricas_prueba.MAPE)} %.
          </p>
          <p>
            Al repetir la validación desde varios cortes, el RMSE medio fue
            {" "}{decimal.format(datos.metricas_origenes.RMSE)} puntos. El modelo elegido tuvo el menor RMSE de prueba
            entre los que superaron el control de autocorrelación residual de Ljung-Box.
          </p>
        </section>
      )}
      {datos.pronostico.length > 0 && (
        <section aria-labelledby="tabla-pronostico" className="flex flex-col gap-2">
          <h2 id="tabla-pronostico" className="text-xl font-semibold">Pronóstico mensual e intervalo del 95 %</h2>
          <div className="max-w-full overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead>
                <tr className="border-b border-border">
                  <th scope="col" className="p-2">Mes</th><th scope="col" className="p-2">Estimación</th>
                  <th scope="col" className="p-2">Límite inferior</th><th scope="col" className="p-2">Límite superior</th>
                </tr>
              </thead>
              <tbody>
                {datos.pronostico.map((fila) => (
                  <tr key={fila.fecha} className="border-b border-border">
                    <th scope="row" className="p-2 font-medium">{fechaMes(fila.fecha)}</th>
                    <td className="p-2">{decimal.format(fila.pronostico)}</td>
                    <td className="p-2">{decimal.format(fila.limite_inferior_95)}</td>
                    <td className="p-2">{decimal.format(fila.limite_superior_95)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      )}
    </main>
  );
}
