import { afterEach, describe, expect, it, vi } from "vitest";
import { almacenLocalPermitido, getAlmacen, usarAlmacen } from "@/lib/archivos/almacen";

/**
 * Punto 5 de la revisión de seguridad: el almacén local de archivos solo se
 * enciende con ALMACEN_LOCAL=1 y nunca en un build de producción, sin importar
 * el proveedor (antes dependía de que existiera VERCEL).
 */
const env = (valores: Record<string, string | undefined>) => valores as NodeJS.ProcessEnv;

describe("almacenLocalPermitido", () => {
  it("producción sin variable: apagado", () => {
    expect(almacenLocalPermitido(env({ NODE_ENV: "production" }))).toBe(false);
  });

  it("producción con variable: apagado", () => {
    expect(almacenLocalPermitido(env({ NODE_ENV: "production", ALMACEN_LOCAL: "1" }))).toBe(false);
  });

  it("producción fuera de Vercel con variable: apagado", () => {
    expect(almacenLocalPermitido(env({ NODE_ENV: "production", ALMACEN_LOCAL: "1", VERCEL: undefined }))).toBe(false);
  });

  it("desarrollo con variable: encendido", () => {
    expect(almacenLocalPermitido(env({ NODE_ENV: "development", ALMACEN_LOCAL: "1" }))).toBe(true);
  });

  it("desarrollo sin variable: apagado", () => {
    expect(almacenLocalPermitido(env({ NODE_ENV: "development" }))).toBe(false);
  });

  it("solo acepta el valor 1", () => {
    expect(almacenLocalPermitido(env({ NODE_ENV: "development", ALMACEN_LOCAL: "true" }))).toBe(false);
  });
});

describe("getAlmacen sin R2", () => {
  afterEach(() => {
    vi.unstubAllEnvs();
    usarAlmacen(undefined);
  });

  function sinR2() {
    for (const v of ["R2_ACCOUNT_ID", "R2_ACCESS_KEY_ID", "R2_SECRET_ACCESS_KEY", "R2_BUCKET"]) vi.stubEnv(v, "");
  }

  it("en producción falla con un error claro aunque ALMACEN_LOCAL=1", () => {
    sinR2();
    vi.stubEnv("NODE_ENV", "production");
    vi.stubEnv("ALMACEN_LOCAL", "1");
    usarAlmacen(undefined);
    expect(() => getAlmacen()).toThrow("Faltan las variables de R2");
  });

  it("en desarrollo con ALMACEN_LOCAL=1 usa la carpeta local", async () => {
    sinR2();
    vi.stubEnv("NODE_ENV", "development");
    vi.stubEnv("ALMACEN_LOCAL", "1");
    vi.stubEnv("BETTER_AUTH_SECRET", "secreto-de-prueba-solo-vitest-0123456789");
    usarAlmacen(undefined);
    const url = await getAlmacen().urlDescarga("archivo/00000000-0000-0000-0000-000000000000", 60);
    expect(url.startsWith("/api/almacen-local/")).toBe(true);
  });
});
