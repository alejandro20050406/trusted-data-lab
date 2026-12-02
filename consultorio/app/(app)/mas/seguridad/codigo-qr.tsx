"use client";

import { useMemo } from "react";
import { encode } from "uqr";

/**
 * Código QR dibujado como SVG en React a partir de la matriz de `uqr`, sin
 * innerHTML. Negro sobre blanco y con borde, como lo esperan los lectores.
 */
export function CodigoQr({ texto, etiqueta }: { texto: string; etiqueta: string }) {
  const { size, d } = useMemo(() => {
    const qr = encode(texto, { ecc: "M", border: 2 });
    let ruta = "";
    qr.data.forEach((fila, y) =>
      fila.forEach((negro, x) => {
        if (negro) ruta += `M${x} ${y}h1v1h-1z`;
      }),
    );
    return { size: qr.size, d: ruta };
  }, [texto]);
  return (
    <svg
      role="img"
      aria-label={etiqueta}
      viewBox={`0 0 ${size} ${size}`}
      className="size-56 rounded-lg border border-border bg-white"
      shapeRendering="crispEdges"
    >
      <rect width={size} height={size} fill="#FFFFFF" />
      <path d={d} fill="#000000" />
    </svg>
  );
}
