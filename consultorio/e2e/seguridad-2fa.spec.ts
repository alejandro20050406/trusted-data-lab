import { expect, test, type Page } from "@playwright/test";
import { E2E_DENTISTA } from "../playwright.config";
import { entrar, revisarTamanoToque } from "./ayuda";
import { codigoInvalido, codigoTotp } from "../tests/ayuda-totp";

/**
 * Punto 3 de la revisión de seguridad: activar el segundo factor en Más,
 * entrar con el código de la app autenticadora y con un código de respaldo.
 * Todas las pruebas comparten la cuenta del seed, así que al final se
 * desactiva para dejarla como estaba (sin 2FA).
 */

const principal = (page: Page) => page.getByRole("main");

async function contrasena(page: Page) {
  await page.goto("/login");
  await page.getByLabel("Correo").fill(E2E_DENTISTA.email);
  await page.getByLabel("Contraseña").fill(E2E_DENTISTA.password);
  await page.getByRole("button", { name: "Entrar" }).click();
}

async function salir(page: Page) {
  await page.goto("/mas");
  await principal(page).getByRole("button", { name: "Cerrar sesión" }).click();
  await expect(page).toHaveURL(/\/login$/);
}

test("activar 2FA, entrar con código y con código de respaldo, y desactivarlo", async ({ page }) => {
  await entrar(page);
  await page.goto("/mas");
  await principal(page).getByRole("link", { name: /Seguridad: verificación en dos pasos/ }).click();
  await expect(page).toHaveURL(/\/mas\/seguridad$/);
  await expect(principal(page).getByText("Desactivada: basta la contraseña para entrar.")).toBeVisible();

  let uri = "";
  let fallo: unknown = null;
  try {
    // Activar: contraseña, QR y primer código.
    await principal(page).getByLabel("Tu contraseña").fill(E2E_DENTISTA.password);
    await principal(page).getByRole("button", { name: "Activar verificación en dos pasos" }).click();
    await expect(principal(page).getByRole("img", { name: "Código QR para la app autenticadora" })).toBeVisible();
    uri = (await principal(page).getByRole("link", { name: "Abrir en la app de este celular" }).getAttribute("href"))!;
    expect(uri).toMatch(/^otpauth:\/\/totp\//);
    await revisarTamanoToque(page);

    await principal(page).getByLabel("Código de 6 dígitos").fill(codigoInvalido(uri));
    await principal(page).getByRole("button", { name: "Confirmar y activar" }).click();
    await expect(principal(page).getByText("El código no es válido. Revisa que sea el más reciente.")).toBeVisible();

    await principal(page).getByLabel("Código de 6 dígitos").fill(codigoTotp(uri));
    await principal(page).getByRole("button", { name: "Confirmar y activar" }).click();
    await expect(principal(page).getByText("Verificación en dos pasos activada")).toBeVisible();
    const codigos = (await principal(page).locator("[data-codigos-respaldo] li").allTextContents()).map((c) => c.trim());
    expect(codigos).toHaveLength(10);
    await principal(page).getByRole("button", { name: "Ya los guardé" }).click();
    await expect(principal(page).getByText("Activada: al entrar se pide el código de tu celular.")).toBeVisible();
    // Los códigos ya no se muestran al volver.
    await page.reload();
    await expect(principal(page).locator("[data-codigos-respaldo]")).toHaveCount(0);

    // Entrar con la app autenticadora.
    await salir(page);
    await contrasena(page);
    await expect(page).toHaveURL(/\/login\/codigo$/);
    await revisarTamanoToque(page);
    await page.getByLabel("Código de 6 dígitos").fill(codigoInvalido(uri));
    await page.getByRole("button", { name: "Verificar" }).click();
    await expect(principal(page).getByRole("alert")).toHaveText("El código no es válido. Revisa que sea el más reciente.");
    await page.getByLabel("Código de 6 dígitos").fill(codigoTotp(uri));
    await page.getByRole("button", { name: "Verificar" }).click();
    await expect(page).not.toHaveURL(/\/login/);

    // Entrar con un código de respaldo: sirve una sola vez.
    for (const vez of [1, 2]) {
      await salir(page);
      await contrasena(page);
      await expect(page).toHaveURL(/\/login\/codigo$/);
      await page.getByRole("button", { name: "Usar un código de respaldo" }).click();
      await page.getByLabel("Código de respaldo").fill(codigos[0]!);
      await page.getByRole("button", { name: "Verificar" }).click();
      if (vez === 1) {
        await expect(page).not.toHaveURL(/\/login/);
      } else {
        await expect(principal(page).getByRole("alert")).toHaveText("El código no es válido. Revisa que sea el más reciente.");
        await page.getByLabel("Código de respaldo").fill(codigos[1]!);
        await page.getByRole("button", { name: "Verificar" }).click();
        await expect(page).not.toHaveURL(/\/login/);
      }
    }
  } catch (e) {
    fallo = e;
  }

  // Deja la cuenta de prueba sin 2FA para las demás pruebas, pase lo que pase.
  await page.goto("/mas/seguridad");
  if (page.url().includes("/login") && uri) {
    await contrasena(page);
    if (page.url().includes("/login/codigo") || (await page.waitForURL(/\/login\/codigo$|\/$/).then(() => page.url().includes("codigo")))) {
      await page.getByLabel("Código de 6 dígitos").fill(codigoTotp(uri));
      await page.getByRole("button", { name: "Verificar" }).click();
      await expect(page).not.toHaveURL(/\/login/);
    }
    await page.goto("/mas/seguridad");
  }
  await expect(principal(page).getByText(/^(Activada|Desactivada):/)).toBeVisible();
  if (await principal(page).getByRole("button", { name: "Desactivar" }).isVisible()) {
    page.once("dialog", (d) => d.accept());
    await principal(page).getByLabel("Tu contraseña").fill(E2E_DENTISTA.password);
    await principal(page).getByRole("button", { name: "Desactivar" }).click();
    await expect(principal(page).getByText("Desactivada: basta la contraseña para entrar.")).toBeVisible();
  }
  if (fallo) throw fallo;

  // Sin 2FA, la contraseña basta otra vez.
  await salir(page);
  await entrar(page);
});

test("/login/codigo sin el primer paso regresa a /login", async ({ page }) => {
  await page.goto("/login/codigo");
  await expect(page).toHaveURL(/\/login$/);
});
