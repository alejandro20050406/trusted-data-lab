import type { Metadata } from "next";
import { Estado } from "@/components/ui/estado";
import { pesos } from "@/lib/inventario/formato";
import { escala, limites, mapaPca, marcas, porcentaje, trazoForma } from "@/lib/observatorio/mapa";

export const metadata: Metadata = { title: "Mapa de tiendas · Observatorio" };

const ANCHO = 720;
const ALTO = 520;
const MARGEN = { arriba: 16, derecha: 16, abajo: 56, izquierda: 56 };

/** La primera etiqueta va a la izquierda, la última a la derecha y las de en medio arriba, para que no se encimen. */
function posicionEtiqueta(i: number, total: number): { dx: number; dy: number; ancla: "start" | "middle" | "end" } {
  if (i === 0) return { dx: -14, dy: -10, ancla: "end" };
  if (i === total - 1) return { dx: 14, dy: 18, ancla: "start" };
  return { dx: 0, dy: -16, ancla: "middle" };
}

const fecha = (iso: string) =>
  new Intl.DateTimeFormat("es-MX", { dateStyle: "long", timeZone: "UTC" }).format(new Date(`${iso}T00:00:00Z`));

/**
 * Tablero público del observatorio: mapa de componentes principales de E3.
 * No requiere sesión. Los datos salen de `lib/observatorio/mapa-pca.json`.
 */
export default function MapaObservatorio() {
  const { puntos, grupos, componentes, manova, supuestos, lectura_ejes } = mapaPca;
  const [cp1, cp2] = componentes;
  const dominioX = limites(puntos.map((p) => p.x));
  const dominioY = limites(puntos.map((p) => p.y));
  const x = escala(dominioX, [MARGEN.izquierda, ANCHO - MARGEN.derecha]);
  const y = escala(dominioY, [ALTO - MARGEN.abajo, MARGEN.arriba]);
  const porGrupo = new Map(grupos.map((g) => [g.nombre, g]));
  const ordenados = [...grupos].sort((a, b) => a.centro[0] - b.centro[0]);
  const porMediana = [...grupos].sort((a, b) => a.precio_mediano - b.precio_mediano);
  const masBarata = porMediana[0];
  const masCara = porMediana[porMediana.length - 1];
  const menor = [...grupos].sort((a, b) => a.n - b.n)[0];
  const permutaciones = manova.permutaciones.toLocaleString("es-MX");
  const pTexto = manova.p_permutacion.toFixed(3);
  const ningunaMayor = manova.p_permutacion <= 1 / (manova.permutaciones + 1) + 1e-9;
  const textoPrueba =
    manova.p_permutacion >= 0.05
      ? `El contraste exploratorio por permutación (${permutaciones} permutaciones, p = ${pTexto}) no detectó diferencias entre las tiendas de este corte.`
      : ningunaMayor
        ? `En el contraste exploratorio MANOVA, ninguna de las ${permutaciones} permutaciones al azar alcanzó el resultado observado (p = ${pTexto}).`
        : `El contraste exploratorio MANOVA detectó diferencias en este corte (${permutaciones} permutaciones, p = ${pTexto}).`;
  const descripcion =
    `Gráfica de dispersión con ${puntos.length.toLocaleString("es-MX")} productos. ` +
    `Eje horizontal: ${cp1.nombre}; eje vertical: ${cp2.nombre}. ` +
    grupos.map((g) => `${g.nombre}, ${g.n} productos, forma ${g.forma}`).join("; ") +
    `. ${masBarata.nombre} tiene la mediana de precio más baja y ${masCara.nombre} la más alta.`;

  return (
    <main className="mx-auto flex w-full max-w-4xl flex-col gap-6 px-4 py-8">
      <header className="flex flex-col gap-2">
        <p className="text-sm font-medium text-muted-foreground">Observatorio de insumos dentales · Etapa 3</p>
        <h1 className="text-2xl font-semibold">Mapa de tiendas: precio y detalle de sus productos</h1>
        <p className="text-muted-foreground">
          Datos de {puntos.length.toLocaleString("es-MX")} productos con precio publicados por tres tiendas de Imdent,
          capturados hasta el {fecha(mapaPca.fecha_corte_datos)}.
        </p>
      </header>

      <section aria-labelledby="lectura" className="flex flex-col gap-3">
        <h2 id="lectura" className="text-xl font-semibold">
          Qué muestra
        </h2>
        <ul className="flex list-disc flex-col gap-2 pl-5">
          {lectura_ejes.precio_aumenta_x && (
            <li><strong>Hacia la derecha</strong> suelen estar los productos más caros, incluso frente a otros de su tipo.</li>
          )}
          {lectura_ejes.detalle_aumenta_y && (
            <li><strong>Hacia arriba</strong> suelen estar las fichas que detallan medidas, tonos o presentaciones en su nombre.</li>
          )}
          <li>
            {masBarata.nombre} concentra los precios más bajos (mediana {pesos(masBarata.precio_mediano)}) y {masCara.nombre}{" "}
            los más altos (mediana {pesos(masCara.precio_mediano)}). {textoPrueba}
          </li>
        </ul>
        <Estado
          tipo="advertencia"
          texto={`Las nubes se traslapan: en cada tienda hay productos caros y baratos. Este mapa resume ${porcentaje(
            mapaPca.varianza_acumulada_2,
          )} de la información y no sustituye comparar marca y presentación de un producto concreto.`}
        />
      </section>

      <figure className="flex flex-col gap-3">
        <ul aria-label="Leyenda" className="flex flex-wrap gap-4 text-sm">
          {grupos.map((g) => (
            <li key={g.nombre} className="flex items-center gap-2">
              <svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true">
                <path d={trazoForma(g.forma, 8, 8, 5)} fill={g.color} />
              </svg>
              {g.nombre} ({g.n.toLocaleString("es-MX")} productos)
            </li>
          ))}
        </ul>
        <div className="overflow-hidden rounded-xl border border-border bg-background">
          <svg
            viewBox={`0 0 ${ANCHO} ${ALTO}`}
            className="h-auto w-full"
            role="img"
            aria-labelledby="mapa-titulo mapa-desc"
          >
            <title id="mapa-titulo">Mapa de componentes principales por tienda</title>
            <desc id="mapa-desc">{descripcion}</desc>
            {marcas(dominioX).map((v) => (
              <g key={`x${v}`}>
                <line x1={x(v)} x2={x(v)} y1={MARGEN.arriba} y2={ALTO - MARGEN.abajo} stroke={v === 0 ? "#94A3B8" : "#E2E8F0"} />
                <text x={x(v)} y={ALTO - MARGEN.abajo + 18} textAnchor="middle" fontSize="12" fill="#475569">
                  {v}
                </text>
              </g>
            ))}
            {marcas(dominioY).map((v) => (
              <g key={`y${v}`}>
                <line x1={MARGEN.izquierda} x2={ANCHO - MARGEN.derecha} y1={y(v)} y2={y(v)} stroke={v === 0 ? "#94A3B8" : "#E2E8F0"} />
                <text x={MARGEN.izquierda - 8} y={y(v) + 4} textAnchor="end" fontSize="12" fill="#475569">
                  {v}
                </text>
              </g>
            ))}
            <text x={(ANCHO + MARGEN.izquierda) / 2} y={ALTO - 12} textAnchor="middle" fontSize="13" fill="#0F2A5C">
              {cp1.nombre} ({porcentaje(cp1.varianza_explicada)})
            </text>
            <text
              transform={`translate(16 ${(ALTO - MARGEN.abajo) / 2}) rotate(-90)`}
              textAnchor="middle"
              fontSize="13"
              fill="#0F2A5C"
            >
              {cp2.nombre} ({porcentaje(cp2.varianza_explicada)})
            </text>
            <g aria-hidden="true">
              {puntos.map((p, i) => {
                const g = porGrupo.get(p.g)!;
                return (
                  <path key={i} d={trazoForma(g.forma, x(p.x), y(p.y), 2.6)} fill={g.color} fillOpacity={0.8}>
                    <title>{`${p.n} · ${pesos(p.p)} · ${p.g}`}</title>
                  </path>
                );
              })}
              {ordenados.map((g, i) => {
                const etiqueta = posicionEtiqueta(i, ordenados.length);
                return (
                <g key={`c${g.nombre}`}>
                  <path
                    d={trazoForma(g.forma, x(g.centro[0]), y(g.centro[1]), 8)}
                    fill={g.color}
                    stroke="#0F172A"
                    strokeWidth={2}
                  />
                  <text
                    x={x(g.centro[0]) + etiqueta.dx}
                    y={y(g.centro[1]) + etiqueta.dy}
                    textAnchor={etiqueta.ancla}
                    fontSize="12"
                    fontWeight={600}
                    fill="#0F172A"
                    stroke="#FFFFFF"
                    strokeWidth={4}
                    paintOrder="stroke"
                  >
                    Centro {g.nombre}
                  </text>
                </g>
                );
              })}
            </g>
          </svg>
        </div>
        <figcaption className="text-sm text-muted-foreground">
          Cada figura pequeña representa un producto. La figura grande con borde muestra el centro de una tienda.
          En computadora, pasa el cursor sobre un punto para consultar el producto y su precio.
        </figcaption>
      </figure>

      <section aria-labelledby="tabla-tiendas" className="flex flex-col gap-3">
        <h2 id="tabla-tiendas" className="text-xl font-semibold">
          Resumen por tienda
        </h2>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead>
              <tr className="border-b border-border">
                <th scope="col" className="py-2 pr-4">Tienda</th>
                <th scope="col" className="py-2 pr-4">Productos</th>
                <th scope="col" className="py-2 pr-4">Precio mediano</th>
                <th scope="col" className="py-2 pr-4">Centro en CP1</th>
                <th scope="col" className="py-2">Centro en CP2</th>
              </tr>
            </thead>
            <tbody>
              {ordenados.map((g) => (
                <tr key={g.nombre} className="border-b border-border">
                  <th scope="row" className="py-2 pr-4 font-medium">{g.nombre}</th>
                  <td className="py-2 pr-4">{g.n.toLocaleString("es-MX")}</td>
                  <td className="py-2 pr-4">{pesos(g.precio_mediano)}</td>
                  <td className="py-2 pr-4">{g.centro[0].toFixed(2)}</td>
                  <td className="py-2">{g.centro[1].toFixed(2)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <section aria-labelledby="limites" className="flex flex-col gap-2">
        <h2 id="limites" className="text-xl font-semibold">
          Límites
        </h2>
        <ul className="flex list-disc flex-col gap-2 pl-5 text-muted-foreground">
          <li>Son tiendas en línea con sede fuera de Colima; el mapa no describe el mercado local.</li>
          <li>Los precios son los publicados el día de la captura, sin envío; no son cotizaciones ni garantizan existencias.</li>
          <li>No se comprobó que productos de tiendas distintas sean equivalentes.</li>
          <li>
            Normalidad multivariada {supuestos.normalidad_rechazada ? "rechazada" : "sin rechazo"}.
            Igualdad de covarianzas {supuestos.covarianzas_rechazadas === null ? "sin diagnóstico" :
              supuestos.covarianzas_rechazadas ? "rechazada" : "sin rechazo"}.
            Los grupos pueden tener tamaños distintos y las fichas de una tienda comparten su surtido.
            El contraste se interpreta como exploratorio.
          </li>
          <li>
            {menor.nombre} tiene {menor.n} productos, así que su centro es el menos preciso.
          </li>
        </ul>
        <p className="text-sm text-muted-foreground">
          Fuente Imdent, con procesamiento de Trusted Data Lab. El método y las cifras del corte original están en el{" "}
          <a className="text-primary underline"
            href="https://github.com/alejandro20050406/trusted-data-lab/blob/main/docs/E3/analisis-multivariado.md">
            informe de análisis multivariado
          </a>.
        </p>
      </section>
    </main>
  );
}
