"use client";

import { useState, useTransition } from "react";
import { useRouter } from "next/navigation";
import { Copy, ExternalLink } from "lucide-react";
import { BotonPrimario } from "@/components/ui/boton-primario";
import { Button } from "@/components/ui/button";
import { Estado } from "@/components/ui/estado";
import { CampoFormulario } from "@/components/ui/formulario-corto";
import { CodigoQr } from "./codigo-qr";
import { confirmarActivacion, desactivarSegundoFactor, iniciarActivacion, nuevosCodigosRespaldo } from "./acciones";

type Paso =
  | { tipo: "inicio" }
  | { tipo: "escanear"; uri: string; clave: string; codigos: string[] }
  | { tipo: "codigos"; codigos: string[]; titulo: string };

/** Clave en grupos de 4 para copiarla a mano sin perderse. */
const agrupar = (clave: string) => clave.replace(/(.{4})/g, "$1 ").trim();

export function SegundoFactor({ activo }: { activo: boolean }) {
  const [paso, setPaso] = useState<Paso>({ tipo: "inicio" });
  const [error, setError] = useState<string | null>(null);
  const [pendiente, iniciar] = useTransition();
  const router = useRouter();

  function ejecutar(fn: () => Promise<void>) {
    setError(null);
    iniciar(fn);
  }

  if (paso.tipo === "codigos") {
    return <CodigosRespaldo codigos={paso.codigos} titulo={paso.titulo} alTerminar={() => (setPaso({ tipo: "inicio" }), router.refresh())} />;
  }

  if (paso.tipo === "escanear") {
    return (
      <div className="flex flex-col gap-4">
        <ol className="ml-6 list-decimal text-base">
          <li>Abre tu app autenticadora y agrega una cuenta nueva.</li>
          <li>Escanea el código o escribe la clave.</li>
          <li>Escribe aquí el código de 6 dígitos que muestra la app.</li>
        </ol>
        <div className="flex flex-col items-center gap-3">
          <CodigoQr texto={paso.uri} etiqueta="Código QR para la app autenticadora" />
          <Button asChild variant="outline" className="w-full md:w-auto">
            <a href={paso.uri}>
              <ExternalLink aria-hidden="true" />
              Abrir en la app de este celular
            </a>
          </Button>
        </div>
        <div className="flex flex-col gap-1">
          <p className="text-base font-medium">Clave para escribir a mano</p>
          <p data-clave-totp className="rounded-lg bg-muted px-3 py-2 font-mono text-lg break-all select-all">
            {agrupar(paso.clave)}
          </p>
        </div>
        <form
          className="flex flex-col gap-4"
          action={(f) =>
            ejecutar(async () => {
              const r = await confirmarActivacion(String(f.get("codigo") ?? ""));
              if (!r.ok) return setError(r.error);
              setPaso({
                tipo: "codigos",
                codigos: paso.codigos,
                titulo: "Verificación en dos pasos activada. Se cerraron las sesiones de otros equipos.",
              });
            })
          }
        >
          <CampoFormulario
            etiqueta="Código de 6 dígitos"
            nombre="codigo"
            inputMode="numeric"
            pattern="[0-9]*"
            autoComplete="one-time-code"
            maxLength={7}
            required
            error={error}
            className="text-lg"
          />
          <BotonPrimario type="submit" pendiente={pendiente} textoPendiente="Verificando…">
            Confirmar y activar
          </BotonPrimario>
        </form>
        <Button variant="ghost" onClick={() => (setError(null), setPaso({ tipo: "inicio" }))}>
          Cancelar
        </Button>
      </div>
    );
  }

  if (!activo) {
    return (
      <form
        className="flex flex-col gap-4"
        action={(f) =>
          ejecutar(async () => {
            const r = await iniciarActivacion(String(f.get("password") ?? ""));
            if (!r.ok) return setError(r.error);
            setPaso({ tipo: "escanear", uri: r.uri, clave: r.clave, codigos: r.codigos });
          })
        }
      >
        <Estado tipo="advertencia" texto="Desactivada: basta la contraseña para entrar." />
        <CampoFormulario etiqueta="Tu contraseña" nombre="password" tipo="password" autoComplete="current-password" required error={error} />
        <BotonPrimario type="submit" pendiente={pendiente} textoPendiente="Preparando…">
          Activar verificación en dos pasos
        </BotonPrimario>
      </form>
    );
  }

  return (
    <div className="flex flex-col gap-6">
      <Estado tipo="correcto" texto="Activada: al entrar se pide el código de tu celular." />
      <form
        className="flex flex-col gap-4"
        action={(f) =>
          ejecutar(async () => {
            const accion = f.get("accion");
            const password = String(f.get("password") ?? "");
            if (accion === "codigos") {
              const r = await nuevosCodigosRespaldo(password);
              if (!r.ok) return setError(r.error);
              setPaso({ tipo: "codigos", codigos: r.codigos, titulo: "Códigos de respaldo nuevos" });
            } else {
              if (!window.confirm("¿Desactivar la verificación en dos pasos? Bastará la contraseña para entrar.")) return;
              const r = await desactivarSegundoFactor(password);
              if (!r.ok) return setError(r.error);
              router.refresh();
            }
          })
        }
      >
        <CampoFormulario etiqueta="Tu contraseña" nombre="password" tipo="password" autoComplete="current-password" required error={error} />
        <div className="flex flex-col gap-2 md:flex-row">
          <BotonPrimario type="submit" name="accion" value="codigos" pendiente={pendiente} textoPendiente="Generando…">
            Generar códigos de respaldo nuevos
          </BotonPrimario>
          <Button type="submit" name="accion" value="desactivar" variant="outline" disabled={pendiente}>
            Desactivar
          </Button>
        </div>
      </form>
    </div>
  );
}

function CodigosRespaldo({ codigos, titulo, alTerminar }: { codigos: string[]; titulo: string; alTerminar: () => void }) {
  const [copiado, setCopiado] = useState(false);
  return (
    <div className="flex flex-col gap-4">
      <Estado tipo="correcto" texto={titulo} />
      <p className="text-base">
        Guarda estos códigos de respaldo fuera del celular (en papel, en un lugar seguro del consultorio). Sirven para entrar si pierdes el
        celular; cada uno se usa una sola vez. <strong>No se volverán a mostrar.</strong>
      </p>
      <ul data-codigos-respaldo className="grid grid-cols-2 gap-2 rounded-lg bg-muted p-3 font-mono text-lg">
        {codigos.map((c) => (
          <li key={c}>{c}</li>
        ))}
      </ul>
      <Button
        variant="outline"
        onClick={async () => {
          await navigator.clipboard.writeText(codigos.join("\n"));
          setCopiado(true);
        }}
      >
        <Copy aria-hidden="true" />
        {copiado ? "Copiados" : "Copiar códigos"}
      </Button>
      <BotonPrimario onClick={alTerminar}>Ya los guardé</BotonPrimario>
    </div>
  );
}
