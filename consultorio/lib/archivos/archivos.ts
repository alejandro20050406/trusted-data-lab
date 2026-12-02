/**
 * Archivos de pacientes (D-05 y D-06). La subida va directo del navegador al
 * bucket con una URL firmada; después se confirma: el servidor lee los
 * primeros bytes, verifica el tipo real y el tamaño, y solo entonces guarda
 * los metadatos en `archivo_paciente`.
 */
import "server-only";
import { and, count, desc, eq, ne } from "drizzle-orm";
import { getDb } from "@/lib/db";
import { accesoArchivo, archivoPaciente, paciente } from "@/lib/db/schema";
import { hoyLocal } from "@/lib/inventario/estado";
import { getAlmacen } from "./almacen";
import {
  ArchivoInvalido,
  TAMANO_MAXIMO,
  crearBoleto,
  generarLlave,
  leerBoleto,
  nombreAutomatico,
  type TipoArchivo,
  validarDeclaracion,
  validarSubido,
} from "./validacion";

/** Segundos que vale la URL firmada de subida. */
export const SEGUNDOS_SUBIDA = 300;
/** Segundos que vale la URL firmada de descarga. */
export const SEGUNDOS_DESCARGA = 60;

export interface SubidaPreparada {
  boleto: string;
  url: string;
  headers: Record<string, string>;
}

export async function prepararSubida(pacienteId: number, tipoContenido: string, tamano: number): Promise<SubidaPreparada> {
  validarDeclaracion(tipoContenido, tamano);
  const [p] = await getDb().select({ id: paciente.id }).from(paciente).where(eq(paciente.id, pacienteId));
  if (!p) throw new ArchivoInvalido("El paciente no existe.");
  const llave = generarLlave();
  const { url, headers } = await getAlmacen().urlSubida(llave, tipoContenido, SEGUNDOS_SUBIDA);
  const boleto = crearBoleto({ llave, pacienteId, tipoContenido, tamano, exp: Date.now() + SEGUNDOS_SUBIDA * 1000 });
  return { boleto, url, headers };
}

export interface ArchivoGuardado {
  id: number;
  pacienteId: number;
  nombre: string;
  tipo: TipoArchivo;
  tipoContenido: string;
  tamanoBytes: number;
  fecha: string;
  creadoEn: Date;
}

/**
 * Valida una instantánea acotada y la guarda bajo otra llave que ninguna URL
 * de subida puede modificar. La creación condicional impide su sobrescritura.
 */
export async function confirmarSubida(boleto: string, tipo: TipoArchivo, userId: string | null, fecha = hoyLocal()): Promise<ArchivoGuardado> {
  const datos = leerBoleto(boleto);
  const llaveConfirmada = datos.llave.replace(/^archivos\//, "confirmados/");
  if (llaveConfirmada === datos.llave) throw new ArchivoInvalido("La subida no es válida.");
  const db = getDb();
  const [existente] = await db.select({ id: archivoPaciente.id }).from(archivoPaciente).where(eq(archivoPaciente.llave, llaveConfirmada));
  if (existente) throw new ArchivoInvalido("Este archivo ya se había guardado.");
  const almacen = getAlmacen();
  const contenido = await almacen.leerCompleto(datos.llave, TAMANO_MAXIMO);
  if (!contenido) throw new ArchivoInvalido("No se encontró el archivo subido; vuelve a intentarlo.");
  const tipoReal = validarSubido(datos.tipoContenido, contenido, contenido.length);
  if (contenido.length !== datos.tamano) throw new ArchivoInvalido("El tamaño del archivo no coincide con el declarado.");
  if (!await almacen.guardarSiAusente(llaveConfirmada, contenido, tipoReal)) {
    throw new ArchivoInvalido("Este archivo ya se había guardado o está pendiente de revisión.");
  }

  const [{ n }] = await db
    .select({ n: count() })
    .from(archivoPaciente)
    .where(and(eq(archivoPaciente.pacienteId, datos.pacienteId), eq(archivoPaciente.tipo, tipo), eq(archivoPaciente.fecha, fecha)));
  const [fila] = await db
    .insert(archivoPaciente)
    .values({
      pacienteId: datos.pacienteId,
      tipo,
      nombre: nombreAutomatico(tipo, fecha, Number(n)),
      llave: llaveConfirmada,
      tipoContenido: tipoReal,
      tamanoBytes: contenido.length,
      fecha,
      subidoPor: userId,
    })
    .onConflictDoNothing({ target: archivoPaciente.llave })
    .returning();
  if (!fila) throw new ArchivoInvalido("Este archivo ya se había guardado.");
  return fila;
}

/** Archivos escaneados del paciente (sin las fotos de brackets), del más reciente al más antiguo. */
export async function listarArchivos(pacienteId: number): Promise<ArchivoGuardado[]> {
  return getDb()
    .select({
      id: archivoPaciente.id,
      pacienteId: archivoPaciente.pacienteId,
      nombre: archivoPaciente.nombre,
      tipo: archivoPaciente.tipo,
      tipoContenido: archivoPaciente.tipoContenido,
      tamanoBytes: archivoPaciente.tamanoBytes,
      fecha: archivoPaciente.fecha,
      creadoEn: archivoPaciente.creadoEn,
    })
    .from(archivoPaciente)
    .where(and(eq(archivoPaciente.pacienteId, pacienteId), ne(archivoPaciente.tipo, "foto_bracket")))
    .orderBy(desc(archivoPaciente.fecha), desc(archivoPaciente.id));
}

/**
 * Registra el acceso y devuelve una URL firmada de 60 segundos. Devuelve null
 * si el archivo no existe. Quien llama ya verificó la sesión.
 */
export async function abrirArchivo(id: number, userId: string, accion = "ver"): Promise<string | null> {
  const db = getDb();
  const [a] = await db.select({ llave: archivoPaciente.llave }).from(archivoPaciente).where(eq(archivoPaciente.id, id));
  if (!a) return null;
  const url = await getAlmacen().urlDescarga(a.llave, SEGUNDOS_DESCARGA);
  await db.insert(accesoArchivo).values({ archivoId: id, userId, accion });
  return url;
}

/** Últimos accesos a un archivo (quién y cuándo). */
export async function accesosDeArchivo(id: number) {
  return getDb().select().from(accesoArchivo).where(eq(accesoArchivo.archivoId, id)).orderBy(desc(accesoArchivo.fecha));
}

export function tamanoLegible(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${Math.round(bytes / 1024)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}
