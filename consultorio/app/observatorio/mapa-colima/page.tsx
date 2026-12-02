import Image from "next/image";
import type { Metadata } from "next";
import datos from "@/lib/observatorio/mapa-osm.json";

export const metadata: Metadata = { title: "Mapa de Colima · Observatorio" };

export default function MapaColima() {
  const corte = new Intl.DateTimeFormat("es-MX", {
    dateStyle: "long", timeZone: "America/Mexico_City",
  }).format(new Date(datos.consultado_utc));
  const distancia = new Intl.NumberFormat("es-MX", { maximumFractionDigits: 2 });
  return (
    <main className="mx-auto flex w-full max-w-4xl flex-col gap-6 px-4 py-8">
      <header className="flex flex-col gap-2">
        <h1 className="text-2xl font-semibold">Consultorios dentales mapeados en Colima y Villa de Álvarez</h1>
        <p className="text-muted-foreground">
          Corte del {corte}. El rectángulo de estudio contiene {datos.filas.length} nodos marcados como consultorio dental
          y {datos.total_vias.toLocaleString("es-MX")} vías o tramos de las categorías viales seleccionadas.
        </p>
      </header>
      <figure className="flex flex-col gap-2">
        <Image src="/observatorio/mapa-dentistas.png" width={1200} height={1050} className="h-auto w-full"
          loading="eager" sizes="(max-width: 896px) 100vw, 864px"
          alt="Mapa del área de estudio con puntos de consultorios registrados en OSM sobre trazos de las calles seleccionadas." />
        <figcaption className="text-sm text-muted-foreground">
          © <a className="text-primary underline" href="https://www.openstreetmap.org/copyright">Colaboradores de OpenStreetMap</a>.
          Datos bajo ODbL. El mapa muestra únicamente objetos registrados en OpenStreetMap dentro del rectángulo consultado.
        </figcaption>
      </figure>
      <section aria-labelledby="distancias-osm" className="flex flex-col gap-2">
        <h2 id="distancias-osm" className="text-xl font-semibold">Distancia a la vía mapeada más cercana</h2>
        <p>
          GeoPandas mide la distancia en línea recta desde cada punto hasta la geometría vial más cercana.
          Los resultados describen la proximidad geométrica a las vías de la muestra, con cobertura parcial.
        </p>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead>
              <tr className="border-b border-border">
                <th scope="col" className="p-2">Nodo OSM</th><th scope="col" className="p-2">Vía OSM</th>
                <th scope="col" className="p-2">Distancia (m)</th>
              </tr>
            </thead>
            <tbody>
              {datos.filas.map((fila) => (
                <tr key={fila.nodo} className="border-b border-border">
                  <th scope="row" className="p-2 font-medium">{fila.nodo}</th>
                  <td className="p-2">{fila.vias.join(", ") || "Sin vías en el lote"}</td>
                  <td className="p-2">{fila.distancia_m === null ? "Sin medición" : distancia.format(fila.distancia_m)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </main>
  );
}
