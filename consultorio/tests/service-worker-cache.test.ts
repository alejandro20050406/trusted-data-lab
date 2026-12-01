import { runInNewContext } from "node:vm";
import { describe, expect, it, vi } from "vitest";
import { CODIGO_SW, VERSION_SW } from "@/lib/pwa/service-worker";

function iniciarWorker() {
  const eventos = new Map<string, (event: never) => void>();
  const borrar = vi.fn(async () => true);
  const self = {
    location: { origin: "http://localhost:3000" },
    addEventListener: (nombre: string, callback: (event: never) => void) => eventos.set(nombre, callback),
    clients: { claim: vi.fn(async () => {}) },
  };
  runInNewContext(CODIGO_SW, {
    self, URL, Response,
    caches: { keys: async () => ["consultorio-v1", VERSION_SW], delete: borrar },
  });
  return { eventos, borrar };
}

describe("caché del service worker", () => {
  it("no intercepta los archivos de Next durante desarrollo", () => {
    const { eventos } = iniciarWorker();
    const responder = vi.fn();
    eventos.get("fetch")!({ request: { method: "GET", url: "http://localhost:3000/_next/static/chunks/app.js", mode: "no-cors" }, respondWith: responder } as never);
    expect(responder).not.toHaveBeenCalled();
  });

  it("retira la caché anterior al activar la nueva versión", async () => {
    const { eventos, borrar } = iniciarWorker();
    let activacion: Promise<void> | undefined;
    eventos.get("activate")!({ waitUntil: (promesa: Promise<void>) => { activacion = promesa; } } as never);
    await activacion;
    expect(borrar).toHaveBeenCalledWith("consultorio-v1");
    expect(borrar).not.toHaveBeenCalledWith(VERSION_SW);
  });
});
