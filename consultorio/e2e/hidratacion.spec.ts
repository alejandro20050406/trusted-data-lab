import { expect, test } from "@playwright/test";
import { entrar } from "./ayuda";

test("las pantallas hidratan sin diferencias entre servidor y cliente", async ({ page }) => {
  const errores: string[] = [];
  page.on("console", (mensaje) => {
    if (mensaje.type() === "error") errores.push(mensaje.text());
  });
  page.on("pageerror", (error) => errores.push(error.message));
  await entrar(page);
  for (const ruta of ["/", "/inventario", "/pacientes"]) {
    await page.goto(ruta);
    await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
    if (ruta === "/inventario") {
      const busqueda = page.getByRole("searchbox", { name: "Buscar insumo" });
      await busqueda.fill("texto sin coincidencias");
      await page.getByRole("button", { name: "Limpiar búsqueda" }).click();
      await expect(busqueda).toHaveValue("");
    }
  }
  expect(errores.filter((mensaje) => /hydrat|server rendered html/i.test(mensaje))).toEqual([]);
});
