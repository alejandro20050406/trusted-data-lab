export default function CargandoConsultorio() {
  return (
    <div role="status" className="flex flex-col gap-3" aria-live="polite">
      <p className="text-lg font-medium">Cargando información del consultorio…</p>
      <p className="text-muted-foreground">Espera un momento.</p>
    </div>
  );
}
