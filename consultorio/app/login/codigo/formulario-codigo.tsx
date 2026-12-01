"use client";

import { useActionState, useState } from "react";
import Link from "next/link";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { verificarCodigo, type EstadoCodigo } from "../acciones";

const inicial: EstadoCodigo = { error: null, tipo: "totp" };

export function FormularioCodigo() {
  const [estado, accion, pendiente] = useActionState(verificarCodigo, inicial);
  const [tipo, setTipo] = useState<"totp" | "respaldo">("totp");
  const respaldo = tipo === "respaldo";
  return (
    <div className="flex flex-col gap-4">
      <form action={accion} className="flex flex-col gap-4" noValidate>
        <input type="hidden" name="tipo" value={tipo} />
        <div className="flex flex-col gap-2">
          <Label htmlFor="codigo">{respaldo ? "Código de respaldo" : "Código de 6 dígitos"}</Label>
          <Input
            key={tipo}
            id="codigo"
            name="codigo"
            type="text"
            inputMode={respaldo ? "text" : "numeric"}
            pattern={respaldo ? undefined : "[0-9]*"}
            autoComplete="one-time-code"
            autoCapitalize="off"
            spellCheck={false}
            maxLength={respaldo ? 32 : 6}
            autoFocus
            required
            className="text-lg tracking-widest"
          />
          {respaldo ? <p className="text-base text-muted-foreground">Cada código de respaldo sirve una sola vez.</p> : null}
        </div>
        {estado.error ? (
          <p role="alert" className="text-base font-medium text-destructive">
            {estado.error}
          </p>
        ) : null}
        <Button type="submit" disabled={pendiente}>
          {pendiente ? "Verificando…" : "Verificar"}
        </Button>
      </form>
      <Button type="button" variant="outline" onClick={() => setTipo(respaldo ? "totp" : "respaldo")}>
        {respaldo ? "Usar la app autenticadora" : "Usar un código de respaldo"}
      </Button>
      <Link href="/login" className="inline-flex min-h-11 items-center justify-center text-primary underline underline-offset-4">
        Volver a escribir correo y contraseña
      </Link>
    </div>
  );
}
