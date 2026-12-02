import Link from "next/link";
import { ArrowLeft } from "lucide-react";
import { requireSession } from "@/lib/sesion";
import { Tarjeta, TarjetaContenido, TarjetaTitulo } from "@/components/ui/tarjeta";
import { SegundoFactor } from "./segundo-factor";

export const metadata = { title: "Seguridad · Consultorio" };

export default async function PaginaSeguridad() {
  const sesion = await requireSession();
  const activo = sesion.user.twoFactorEnabled === true;
  return (
    <div className="flex flex-col gap-6">
      <div className="flex flex-col gap-2">
        <Link href="/mas" className="inline-flex min-h-11 items-center gap-2 text-primary underline underline-offset-4">
          <ArrowLeft aria-hidden="true" className="size-4" />
          Más
        </Link>
        <h1 className="text-2xl font-semibold">Seguridad de la cuenta</h1>
      </div>

      <Tarjeta>
        <TarjetaTitulo>Verificación en dos pasos</TarjetaTitulo>
        <TarjetaContenido className="flex flex-col gap-4">
          <p className="text-base text-muted-foreground">
            Además de la contraseña, al entrar se pide un código de 6 dígitos de una app autenticadora del celular (por ejemplo, Google
            Authenticator o Microsoft Authenticator). Si alguien obtiene tu contraseña, no puede entrar sin tu celular.
          </p>
          <SegundoFactor activo={activo} />
        </TarjetaContenido>
      </Tarjeta>
    </div>
  );
}
