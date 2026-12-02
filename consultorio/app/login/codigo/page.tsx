import { cookies } from "next/headers";
import { redirect } from "next/navigation";
import { obtenerSesion } from "@/lib/sesion";
import { FormularioCodigo } from "./formulario-codigo";

export const metadata = { title: "Código de verificación · Consultorio" };

export default async function PaginaCodigo() {
  if (await obtenerSesion()) redirect("/");
  // Sin la cookie del primer paso no hay nada que verificar.
  const pendiente = (await cookies()).getAll().some((c) => c.name.endsWith("better-auth.two_factor"));
  if (!pendiente) redirect("/login");
  return (
    <main className="mx-auto flex min-h-dvh w-full max-w-sm flex-col justify-center gap-6 p-6">
      <div className="flex flex-col gap-2">
        <h1 className="text-2xl font-semibold">Código de verificación</h1>
        <p className="text-base text-muted-foreground">Abre tu app autenticadora y escribe el código de 6 dígitos de «Consultorio».</p>
      </div>
      <FormularioCodigo />
    </main>
  );
}
