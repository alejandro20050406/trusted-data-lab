import { expect, test, type Page } from "@playwright/test";
import { entrar } from "./ayuda";

/**
 * Punto 1 de la revisión de seguridad: las páginas públicas responden con los
 * encabezados de seguridad y la app sigue funcionando con la CSP puesta
 * (inicio de sesión, inventario y subida de archivo) sin violaciones de CSP.
 */

const JPEG = Buffer.from([0xff, 0xd8, 0xff, 0xe0, 0, 0x10, 0x4a, 0x46, 0x49, 0x46, 0, 1, 1, 0, 0, 1, 0, 1, 0, 0, 0xff, 0xd9]);

/** Junta las violaciones de CSP que reporta el navegador en la página. */
async function vigilarCsp(page: Page) {
  const violaciones: string[] = [];
  page.on("console", (m) => {
    if (/Content Security Policy/i.test(m.text())) violaciones.push(m.text());
  });
  await page.addInitScript(() => {
    document.addEventListener("securitypolicyviolation", (e) => {
      console.error(`Content Security Policy: ${e.violatedDirective} bloqueó ${e.blockedURI}`);
    });
  });
  return violaciones;
}

for (const ruta of ["/login", "/observatorio", "/estilo"]) {
  test(`${ruta} abre sin sesión y trae los encabezados de seguridad`, async ({ page }) => {
    const violaciones = await vigilarCsp(page);
    const respuesta = await page.goto(ruta);
    expect(respuesta?.status()).toBe(200);
    await expect(page).toHaveURL(new RegExp(`${ruta}$`));
    const h = respuesta!.headers();
    const csp = h["content-security-policy"];
    expect(csp).toMatch(/script-src 'self' 'nonce-[A-Za-z0-9+/=]+' 'strict-dynamic'/);
    expect(csp).toContain("frame-ancestors 'none'");
    expect(csp).toContain("object-src 'none'");
    expect(h["x-frame-options"]).toBe("DENY");
    expect(h["x-content-type-options"]).toBe("nosniff");
    expect(h["referrer-policy"]).toBe("strict-origin-when-cross-origin");
    expect(h["permissions-policy"]).toContain("camera=(self)");
    // Cada <script> del HTML que manda el servidor lleva el nonce de su CSP.
    // (Los que Next inserta después, ya en el navegador, los permite
    // 'strict-dynamic'.)
    const nonce = /'nonce-([^']+)'/.exec(csp)![1];
    const html = await respuesta!.text();
    const etiquetas = html.match(/<script\b[^>]*>/g) ?? [];
    expect(etiquetas.length).toBeGreaterThan(0);
    expect(etiquetas.filter((t) => !t.includes(`nonce="${nonce}"`))).toEqual([]);
    await page.waitForLoadState("networkidle");
    expect(violaciones).toEqual([]);
  });
}

test("el nonce cambia en cada petición", async ({ request }) => {
  const a = (await request.get("/login")).headers()["content-security-policy"];
  const b = (await request.get("/login")).headers()["content-security-policy"];
  expect(/'nonce-([^']+)'/.exec(a)![1]).not.toBe(/'nonce-([^']+)'/.exec(b)![1]);
});

test("con la CSP puesta: inicio de sesión, inventario y subida de archivo funcionan", async ({ page }, info) => {
  const violaciones = await vigilarCsp(page);
  await entrar(page);

  await page.goto("/inventario");
  await expect(page.getByRole("heading", { level: 1 })).toBeVisible();

  await page.goto("/pacientes/nuevo");
  const main = page.getByRole("main");
  await main.getByLabel("Nombre").fill(`Paciente Ficticio CSP ${info.project.name}`);
  await main.getByRole("button", { name: "Guardar paciente" }).click();
  await expect(page).toHaveURL(/\/pacientes\/\d+$/);
  await main.getByText("Receta", { exact: true }).click();
  const selector = page.waitForEvent("filechooser");
  await main.getByRole("button", { name: "Elegir archivos", exact: true }).click();
  await (await selector).setFiles({ name: "hoja.jpg", mimeType: "image/jpeg", buffer: JPEG });
  await expect(main.getByText(/Guardado: Receta/)).toBeVisible();

  expect(violaciones).toEqual([]);
});
