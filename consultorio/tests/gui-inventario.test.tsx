// @vitest-environment jsdom
import { afterEach, describe, expect, it, vi } from "vitest";
import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { ListaInventario, type ItemLista } from "../app/(app)/inventario/lista-inventario";
import { ProveedorConfirmacion } from "../components/ui/confirmacion";
import ErrorConsultorio from "../app/(app)/error";

vi.mock("../app/(app)/inventario/acciones", () => ({
  descontarAccion: vi.fn(),
  deshacerConsumoAccion: vi.fn(),
}));

afterEach(cleanup);

function mostrar(items: ItemLista[]) {
  return render(<ProveedorConfirmacion><ListaInventario items={items} /></ProveedorConfirmacion>);
}

const insumo: ItemLista = {
  id: 1, nombre: "Guantes", unidad: "caja", cantidad: 4, minimoReserva: 1, tipoVariante: null, variantes: [],
};

describe("estados de inventario", () => {
  it("distingue inventario vacío de búsqueda sin resultados y permite limpiar", () => {
    const vista = mostrar([]);
    expect(screen.getByText("Todavía no hay insumos en el inventario.")).toBeTruthy();
    expect(screen.getByRole("link", { name: "Registrar compra" }).getAttribute("href")).toBe("/inventario/compra");
    vista.unmount();

    mostrar([insumo]);
    fireEvent.change(screen.getByRole("searchbox"), { target: { value: "inexistente" } });
    expect(screen.getByText("No hay insumos con ese nombre.")).toBeTruthy();
    fireEvent.click(screen.getByRole("button", { name: "Limpiar búsqueda" }));
    expect(screen.getByRole("link", { name: "Guantes" })).toBeTruthy();
  });

  it("asocia el error al campo de cantidad visible", () => {
    mostrar([insumo]);
    fireEvent.click(screen.getByRole("button", { name: "Descontar varios de Guantes" }));
    const cantidad = screen.getByLabelText("Cantidad a descontar de Guantes");
    fireEvent.click(screen.getByRole("button", { name: "Descontar cantidad de Guantes" }));
    const error = screen.getByRole("alert");
    expect(cantidad.getAttribute("aria-invalid")).toBe("true");
    expect(cantidad.getAttribute("aria-describedby")).toBe(error.id);
    expect(error.textContent).toContain("número entero mayor que cero");
  });
});

it("permite reintentar después de un error de pantalla", () => {
  const retry = vi.fn();
  render(<ErrorConsultorio error={new Error("fallo")} retry={retry} />);
  fireEvent.click(screen.getByRole("button", { name: "Intentar de nuevo" }));
  expect(retry).toHaveBeenCalledOnce();
});
