import datos from "./mapa-pca.json";

/** Datos del mapa de componentes principales que genera `scripts/analisis_multivariado_e3.py`. */
export interface PuntoMapa {
  x: number;
  y: number;
  g: string;
  n: string;
  p: number;
}

export interface GrupoMapa {
  nombre: string;
  color: string;
  forma: "circulo" | "cuadrado" | "triangulo";
  n: number;
  centro: [number, number];
  precio_mediano: number;
}

export interface DatosMapa {
  sha256_entrada: string;
  fecha_corte_datos: string;
  n_unidades: number;
  componentes: { id: string; nombre: string; varianza_explicada: number }[];
  varianza_acumulada_2: number;
  grupos: GrupoMapa[];
  manova: { pillai: number; p_permutacion: number; permutaciones: number };
  supuestos: { normalidad_rechazada: boolean; covarianzas_rechazadas: boolean | null };
  lectura_ejes: { precio_aumenta_x: boolean; detalle_aumenta_y: boolean };
  puntos: PuntoMapa[];
}

export const mapaPca = datos as unknown as DatosMapa;

/** Escala lineal de un dominio a un rango de pantalla. */
export function escala(dominio: [number, number], rango: [number, number]) {
  const [d0, d1] = dominio;
  const [r0, r1] = rango;
  const ancho = d1 - d0 || 1;
  return (v: number) => r0 + ((v - d0) / ancho) * (r1 - r0);
}

/** Límites con margen y redondeados a entero para que las marcas del eje sean limpias. */
export function limites(valores: number[], margen = 0.5): [number, number] {
  let min = Infinity;
  let max = -Infinity;
  for (const v of valores) {
    if (v < min) min = v;
    if (v > max) max = v;
  }
  return [Math.floor(min - margen), Math.ceil(max + margen)];
}

/** Marcas enteras del eje, con un paso que deja como máximo `maximo` marcas. */
export function marcas([a, b]: [number, number], maximo = 8): number[] {
  const paso = Math.max(1, Math.ceil((b - a) / maximo));
  const salida: number[] = [];
  for (let v = Math.ceil(a / paso) * paso; v <= b; v += paso) salida.push(v);
  return salida;
}

/** Trazo SVG de la forma de cada grupo, centrada en (cx, cy). */
export function trazoForma(forma: GrupoMapa["forma"], cx: number, cy: number, r: number): string {
  if (forma === "cuadrado") {
    return `M${cx - r},${cy - r}h${2 * r}v${2 * r}h${-2 * r}Z`;
  }
  if (forma === "triangulo") {
    const h = r * 1.15;
    return `M${cx},${cy - h}L${cx + h},${cy + h * 0.8}L${cx - h},${cy + h * 0.8}Z`;
  }
  return `M${cx - r},${cy}a${r},${r} 0 1,0 ${2 * r},0a${r},${r} 0 1,0 ${-2 * r},0`;
}

export const porcentaje = (v: number) =>
  new Intl.NumberFormat("es-MX", { style: "percent", maximumFractionDigits: 0 }).format(v);
