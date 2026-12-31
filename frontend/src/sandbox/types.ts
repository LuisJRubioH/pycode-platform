export type RunStatus = "idle" | "loading" | "running" | "ready" | "error";

export interface RunResult {
  ok: boolean;
  stdout: string;
  stderr: string;
  durationMs: number;
  timedOut: boolean;
  error?: string;
  /**
   * Imagenes PNG capturadas durante el run (base64). Producidas por
   * matplotlib.pyplot.show() via el hook del worker. Vacio si el codigo
   * no genera ningun plot. El stdout devuelto NO contiene los markers.
   */
  images: string[];
}

/** Una celda de cuaderno: ademas de lo impreso, el valor de su ultima linea. */
export interface CellResult extends RunResult {
  valor?: string;
  /** Tabla de pandas. Es HTML que produce el codigo: hay que sanearlo. */
  valorHtml?: string;
}

export interface RunRequest {
  code: string;
  timeoutMs?: number;
}

export interface KernelInfo {
  ready: boolean;
  pyodideVersion?: string;
}

export interface HiddenTest {
  name: string;
  code: string;
}

export interface TestVerdict {
  name: string;
  passed: boolean;
  errorMessage?: string;
}

export interface RunTestsRequest {
  studentCode: string;
  tests: HiddenTest[];
  timeoutMs?: number;
}

export interface RunTestsResult {
  total: number;
  passed: number;
  verdicts: TestVerdict[];
  durationMs: number;
}

export interface CapstoneFileInput {
  path: string;
  content: string;
}

export interface RunCapstoneTestsRequest {
  files: CapstoneFileInput[];
  tests: HiddenTest[];
  timeoutMs?: number;
}
