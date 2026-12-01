import { describe, expect, it } from "vitest";
import nextConfig from "../next.config";
import { config as configProxy, proxy } from "../proxy";
import { construirCsp, generarNonce, origenR2, PERMISSIONS_POLICY } from "@/lib/seguridad/encabezados";
import { NextRequest } from "next/server";

/** Punto 1 de la revisión de seguridad: encabezados en todas las respuestas. */

const directivas = (csp: string) => new Map(csp.split(";").map((d) => d.trim().split(/\s+/)).map(([nombre, ...valores]) => [nombre!, valores]));

describe("next.config.ts headers()", () => {
  it("aplica los encabezados fijos a todas las rutas", async () => {
    const reglas = await nextConfig.headers!();
    const todas = reglas.find((r) => r.source === "/:path*");
    expect(todas).toBeDefined();
    const mapa = Object.fromEntries(todas!.headers.map((h) => [h.key, h.value]));
    expect(mapa["X-Frame-Options"]).toBe("DENY");
    expect(mapa["X-Content-Type-Options"]).toBe("nosniff");
    expect(mapa["Referrer-Policy"]).toBe("strict-origin-when-cross-origin");
    expect(mapa["Permissions-Policy"]).toBe(PERMISSIONS_POLICY);
  });

  it("la cámara solo se permite para el propio origen", () => {
    expect(PERMISSIONS_POLICY).toContain("camera=(self)");
    expect(PERMISSIONS_POLICY).toContain("microphone=()");
    expect(PERMISSIONS_POLICY).toContain("geolocation=()");
  });
});

describe("construirCsp", () => {
  const r2 = "https://abc123.r2.cloudflarestorage.com";

  it("en producción no permite eval ni scripts en línea sin nonce", () => {
    const d = directivas(construirCsp({ nonce: "Tk9OQ0U=", desarrollo: false, r2 }));
    expect(d.get("script-src")).toEqual(["'self'", "'nonce-Tk9OQ0U='", "'strict-dynamic'"]);
    expect(d.get("script-src")).not.toContain("'unsafe-eval'");
    expect(d.get("script-src")).not.toContain("'unsafe-inline'");
    expect(d.get("connect-src")).not.toContain("ws:");
  });

  it("en desarrollo agrega solo lo que pide Next (eval y WebSocket)", () => {
    const d = directivas(construirCsp({ nonce: "x", desarrollo: true, r2: null }));
    expect(d.get("script-src")).toContain("'unsafe-eval'");
    expect(d.get("connect-src")).toEqual(["'self'", "ws:"]);
  });

  it("bloquea marcos, plugins y cambios de base", () => {
    const d = directivas(construirCsp({ nonce: "x", desarrollo: false, r2: null }));
    expect(d.get("frame-ancestors")).toEqual(["'none'"]);
    expect(d.get("object-src")).toEqual(["'none'"]);
    expect(d.get("base-uri")).toEqual(["'self'"]);
    expect(d.get("form-action")).toEqual(["'self'"]);
    expect(d.get("default-src")).toEqual(["'self'"]);
  });

  it("permite R2 solo para imágenes y subidas", () => {
    const d = directivas(construirCsp({ nonce: "x", desarrollo: false, r2 }));
    expect(d.get("img-src")).toEqual(["'self'", "data:", r2]);
    expect(d.get("connect-src")).toEqual(["'self'", r2]);
    expect(d.get("script-src")).not.toContain(r2);
  });
});

describe("origenR2", () => {
  it("arma el origen con una cuenta válida", () => {
    expect(origenR2("ABC123")).toBe("https://abc123.r2.cloudflarestorage.com");
  });

  it("rechaza valores vacíos o con caracteres que romperían el encabezado", () => {
    expect(origenR2(undefined)).toBeNull();
    expect(origenR2("")).toBeNull();
    expect(origenR2("abc; script-src *")).toBeNull();
    expect(origenR2("abc.evil.com/")).toBeNull();
  });
});

describe("proxy.ts", () => {
  it("cada petición recibe un nonce nuevo y la CSP lo incluye", () => {
    const a = proxy(new NextRequest("http://localhost/login"));
    const b = proxy(new NextRequest("http://localhost/login"));
    const cspA = a.headers.get("content-security-policy")!;
    const cspB = b.headers.get("content-security-policy")!;
    const nonceA = /'nonce-([^']+)'/.exec(cspA)?.[1];
    const nonceB = /'nonce-([^']+)'/.exec(cspB)?.[1];
    expect(nonceA).toBeTruthy();
    expect(nonceA).not.toBe(nonceB);
    expect(a.headers.get("x-middleware-request-x-nonce")).toBe(nonceA);
  });

  it("generarNonce da 128 bits en base64", () => {
    expect(Buffer.from(generarNonce(), "base64")).toHaveLength(16);
  });

  it("no corre en rutas de API ni en archivos estáticos", () => {
    const fuente = configProxy.matcher[0]!.source;
    const re = new RegExp(`^${fuente}$`);
    for (const ruta of ["/login", "/observatorio", "/estilo", "/", "/pacientes/3", "/apix", "/iconosfoo", "/sw.jsx"]) expect(re.test(ruta), ruta).toBe(true);
    for (const ruta of ["/api/auth/sign-in/email", "/api", "/_next/static/chunks/a.js", "/sw.js", "/iconos/icono-192.png", "/manifest.webmanifest", "/favicon.ico"]) {
      expect(re.test(ruta), ruta).toBe(false);
    }
  });
});
