import { NextResponse, type NextRequest } from "next/server";
import { construirCsp, generarNonce, origenR2 } from "@/lib/seguridad/encabezados";

/**
 * Pone la Content-Security-Policy con un nonce nuevo en cada página (guía de
 * CSP de Next 16: node_modules/next/dist/docs/01-app/02-guides/content-security-policy.md).
 * Next lee el nonce del encabezado de la petición y lo agrega a sus scripts.
 * No revisa la sesión: eso lo hace cada página con `requireSession()`.
 */
export function proxy(request: NextRequest) {
  const nonce = generarNonce();
  const csp = construirCsp({
    nonce,
    desarrollo: process.env.NODE_ENV === "development",
    r2: origenR2(process.env.R2_ACCOUNT_ID),
  });

  const cabeceras = new Headers(request.headers);
  cabeceras.set("x-nonce", nonce);
  cabeceras.set("Content-Security-Policy", csp);

  const respuesta = NextResponse.next({ request: { headers: cabeceras } });
  respuesta.headers.set("Content-Security-Policy", csp);
  return respuesta;
}

export const config = {
  matcher: [
    {
      // Todo menos rutas de API (responden JSON o redirecciones), archivos
      // estáticos de Next, íconos y el service worker (que trae su propia CSP).
      // Cada prefijo excluido termina en "/" o en el fin de la ruta: /apix sí lleva CSP.
      source: "/((?!(?:api|_next/static|_next/image|favicon\\.ico|iconos|apple-icon|sw\\.js|manifest\\.webmanifest)(?:/|$)).*)",
      missing: [
        { type: "header", key: "next-router-prefetch" },
        { type: "header", key: "purpose", value: "prefetch" },
      ],
    },
  ],
};
