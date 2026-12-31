import type { CapstoneFileInput, HiddenTest } from "./types";

/**
 * Trozos de Python donde buscar los paquetes que hay que cargar antes de los
 * tests de un proyecto. Van por separado: Pyodide no encuentra ningun import
 * si el texto no es Python valido, y un proyecto puede llevar `.md` o `.csv`, o
 * un archivo que el alumno dejo con un error de sintaxis.
 */
export function codigoConImports(
  files: Pick<CapstoneFileInput, "path" | "content">[],
  tests: Pick<HiddenTest, "code">[],
): string[] {
  return [
    ...files.filter((f) => f.path.endsWith(".py")).map((f) => f.content),
    ...tests.map((t) => t.code),
  ];
}
