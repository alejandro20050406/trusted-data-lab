import { describe, expect, it } from "vitest";
import { colores } from "@/lib/diseno/colores";
import { razonContraste } from "@/lib/diseno/contraste";
import { escala, limites, mapaPca, marcas, trazoForma } from "@/lib/observatorio/mapa";

describe("E3 mapa de componentes principales", () => {
  it("escala lineal, incluso invertida para el eje vertical", () => {
    const y = escala([-2, 2], [100, 0]);
    expect(y(-2)).toBe(100);
    expect(y(0)).toBe(50);
    expect(y(2)).toBe(0);
  });

  it("límites con margen y marcas enteras sin pasar el máximo", () => {
    expect(limites([-3.2, 4.1])).toEqual([-4, 5]);
    expect(marcas([-4, 5])).toEqual([-4, -2, 0, 2, 4]);
    expect(marcas([-2, 3])).toEqual([-2, -1, 0, 1, 2, 3]);
    expect(marcas([-10, 30]).length).toBeLessThanOrEqual(9);
  });

  it("cada grupo tiene una forma distinta (el color no va solo)", () => {
    const formas = new Set(mapaPca.grupos.map((g) => g.forma));
    expect(formas.size).toBe(mapaPca.grupos.length);
    expect(trazoForma("cuadrado", 0, 0, 1)).toBe("M-1,-1h2v2h-2Z");
  });

  it("los datos del script son coherentes", () => {
    expect(mapaPca.puntos).toHaveLength(mapaPca.n_unidades);
    expect(mapaPca.grupos.reduce((s, g) => s + g.n, 0)).toBe(mapaPca.n_unidades);
    const nombres = new Set(mapaPca.grupos.map((g) => g.nombre));
    expect(mapaPca.puntos.every((p) => nombres.has(p.g))).toBe(true);
    expect(mapaPca.componentes.map((c) => c.nombre)).not.toContain("sin nombre de negocio");
  });

  it("el color de cada grupo tiene contraste de al menos 3:1 sobre blanco (WCAG 1.4.11)", () => {
    for (const g of mapaPca.grupos) {
      expect(razonContraste(g.color, colores.fondo)).toBeGreaterThanOrEqual(3);
    }
  });

  it("los textos del gráfico cumplen contraste AA sobre fondo blanco", () => {
    for (const tinta of ["#475569", "#0F2A5C", "#0F172A"]) {
      expect(razonContraste(tinta, colores.fondo)).toBeGreaterThanOrEqual(4.5);
    }
  });
});
