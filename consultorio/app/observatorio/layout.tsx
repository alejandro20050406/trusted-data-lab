import Link from "next/link";
import type { ReactNode } from "react";

export default function ObservatorioLayout({ children }: { children: ReactNode }) {
  return (
    <>
      <nav aria-label="Vistas del observatorio" className="mx-auto flex max-w-4xl flex-wrap gap-4 px-4 pt-6 text-sm">
        <Link className="text-primary underline" href="/observatorio">Mapa de tiendas</Link>
        <Link className="text-primary underline" href="/observatorio/pronostico">Pronóstico de salud</Link>
        <Link className="text-primary underline" href="/observatorio/mapa-colima">Mapa de Colima</Link>
      </nav>
      {children}
    </>
  );
}
