"use client";

import { Button } from "@/components/ui/button";
import { Estado } from "@/components/ui/estado";

export default function ErrorConsultorio({ retry }: { error: Error & { digest?: string }; retry: () => void }) {
  return (
    <div className="flex flex-col items-start gap-4" role="alert">
      <h1 className="text-2xl font-semibold">No se pudo cargar la información</h1>
      <Estado tipo="alerta" texto="Comprueba tu conexión e inténtalo de nuevo." />
      <Button type="button" onClick={retry}>Intentar de nuevo</Button>
    </div>
  );
}
