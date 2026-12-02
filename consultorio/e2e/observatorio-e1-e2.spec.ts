import { expect, test } from "@playwright/test";
import osm from "../lib/observatorio/mapa-osm.json";
import salud from "../lib/observatorio/pronostico.json";

test("pronóstico público coincide con la serie calculada", async ({ page }) => {
  await page.goto("/observatorio");
  await page.getByRole("link", { name: "Pronóstico de salud" }).click();
  await expect(page.getByRole("heading", { level: 1, name: /índice de precios de salud/ })).toBeVisible();
  await expect(page.getByRole("img", { name: /serie mensual/i })).toBeVisible();
  await expect(page.getByText(new RegExp(`${salud.serie.length} observaciones mensuales`))).toBeVisible();
  await expect(page.getByRole("link", { name: /serie original/i })).toHaveAttribute("href", salud.url);
  if (salud.pronostico.length) {
    const tabla = page.getByRole("table");
    await expect(tabla.getByRole("row")).toHaveCount(salud.pronostico.length + 1);
    const ultimo = salud.pronostico[salud.pronostico.length - 1];
    const formato = new Intl.NumberFormat("es-MX", { maximumFractionDigits: 2 });
    await expect(tabla.getByRole("row").last().getByRole("cell").nth(0)).toHaveText(formato.format(ultimo.pronostico));
    await expect(tabla.getByRole("row").last().getByRole("cell").nth(1)).toHaveText(formato.format(ultimo.limite_inferior_95));
    await expect(tabla.getByRole("row").last().getByRole("cell").nth(2)).toHaveText(formato.format(ultimo.limite_superior_95));
  } else {
    await expect(page.getByText(/muestra la serie observada/)).toBeVisible();
  }
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(page.viewportSize()!.width);
});

test("mapa público carga la imagen y la unión espacial correspondiente", async ({ page }) => {
  await page.goto("/observatorio/mapa-colima");
  await expect(page.getByRole("heading", { level: 1, name: /consultorios dentales mapeados/i })).toBeVisible();
  const mapa = page.getByRole("img", { name: /mapa del área de estudio/i });
  await expect(mapa).toBeVisible();
  await expect.poll(() => mapa.evaluate((elemento: HTMLImageElement) => elemento.naturalWidth)).toBeGreaterThan(0);
  await expect(page.getByRole("link", { name: /colaboradores de OpenStreetMap/i })).toBeVisible();
  const tabla = page.getByRole("table");
  await expect(tabla.getByRole("row")).toHaveCount(osm.filas.length + 1);
  await expect(tabla.getByRole("rowheader", { name: osm.filas[0].nodo })).toBeVisible();
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(page.viewportSize()!.width);
});
