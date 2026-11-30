import { expect, test } from "@playwright/test";

test.describe("/observatorio (pública)", () => {
  test("muestra el mapa sin sesión, con texto alternativo, leyenda y tabla", async ({ page }) => {
    await page.goto("/observatorio");
    await expect(page).toHaveURL(/\/observatorio$/);
    await expect(page.getByRole("heading", { level: 1, name: /Mapa de tiendas/ })).toBeVisible();
    const mapa = page.getByRole("img", { name: /Mapa de componentes principales por tienda/ });
    await expect(mapa).toBeVisible();
    await expect(page.locator("#mapa-desc")).toContainText("Eje horizontal");
    await expect(page.getByRole("list", { name: "Leyenda" }).getByRole("listitem")).toHaveCount(3);
    await expect(page.getByRole("table").getByRole("row")).toHaveCount(4);
    await expect(page.getByText(/Las nubes se traslapan/)).toBeVisible();
  });

  test("sin scroll horizontal", async ({ page }) => {
    await page.goto("/observatorio");
    const { ancho, visible } = await page.evaluate(() => ({
      ancho: document.documentElement.scrollWidth,
      visible: window.innerWidth,
    }));
    expect(ancho).toBeLessThanOrEqual(visible);
  });
});
