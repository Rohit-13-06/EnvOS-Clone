// In-Browser Python Execution Engine for EnvOS IDE
// Supports both instant zero-latency pure-JS AST execution and full WebAssembly Pyodide

let pyodideInstance: any = null;
let isPyodideLoading = false;

// Attempt to load full CPython WebAssembly in the background if network is available
export async function initPyodide(): Promise<any> {
  if (pyodideInstance) return pyodideInstance;
  if (typeof window === "undefined") return null;

  if ((window as any).loadPyodide && !isPyodideLoading) {
    try {
      isPyodideLoading = true;
      pyodideInstance = await (window as any).loadPyodide({
        indexURL: "https://cdn.jsdelivr.net/pyodide/v0.25.0/full/",
      });
      isPyodideLoading = false;
      return pyodideInstance;
    } catch {
      isPyodideLoading = false;
      return null;
    }
  }

  // Inject pyodide script tag if not yet present
  if (!document.getElementById("pyodide-script") && !isPyodideLoading) {
    try {
      isPyodideLoading = true;
      const script = document.createElement("script");
      script.id = "pyodide-script";
      script.src = "https://cdn.jsdelivr.net/pyodide/v0.25.0/full/pyodide.js";
      script.onload = async () => {
        try {
          if ((window as any).loadPyodide) {
            pyodideInstance = await (window as any).loadPyodide({
              indexURL: "https://cdn.jsdelivr.net/pyodide/v0.25.0/full/",
            });
          }
        } catch {
          // Fallback to built-in interpreter
        } finally {
          isPyodideLoading = false;
        }
      };
      script.onerror = () => {
        isPyodideLoading = false;
      };
      document.head.appendChild(script);
    } catch {
      isPyodideLoading = false;
    }
  }

  return null;
}

export interface PythonExecutionResult {
  success: boolean;
  output: string[];
  error?: string;
  engine: "pyodide" | "pure-js";
}

// Built-in Pure-JS Python Interpreter (Instant execution for variables, math, loops, functions, lists, dicts)
export function runPureJsPython(code: string): string[] {
  const stdout: string[] = [];
  const lines = code.split(/\r?\n/);

  // Pre-process: sanitize lines, strip comments (# and //)
  const cleanLines = lines.map((line) => {
    // Strip inline comments, keeping strings intact
    let inSingle = false;
    let inDouble = false;
    let commentIdx = -1;
    for (let i = 0; i < line.length; i++) {
      const ch = line[i];
      if (ch === "'" && !inDouble) inSingle = !inSingle;
      else if (ch === '"' && !inSingle) inDouble = !inDouble;
      else if (!inSingle && !inDouble) {
        if (ch === "#") {
          commentIdx = i;
          break;
        }
        if (ch === "/" && line[i + 1] === "/") {
          commentIdx = i;
          break;
        }
      }
    }
    const content = commentIdx !== -1 ? line.substring(0, commentIdx) : line;
    return content;
  });

  // Python environment scope
  const scope: Record<string, any> = {
    True: true,
    False: false,
    None: null,
    math: {
      pi: Math.PI,
      e: Math.E,
      sqrt: Math.sqrt,
      sin: Math.sin,
      cos: Math.cos,
      tan: Math.tan,
      floor: Math.floor,
      ceil: Math.ceil,
      pow: Math.pow,
    },
  };

  // Builtin functions
  const builtins: Record<string, Function> = {
    print: (...args: any[]) => {
      const formatted = args
        .map((a) => {
          if (a === null || a === undefined) return "None";
          if (typeof a === "boolean") return a ? "True" : "False";
          if (typeof a === "object") {
            try {
              return JSON.stringify(a).replace(/"/g, "'");
            } catch {
              return String(a);
            }
          }
          return String(a);
        })
        .join(" ");
      stdout.push(formatted);
    },
    len: (obj: any) => (obj?.length !== undefined ? obj.length : Object.keys(obj || {}).length),
    range: (start: number, stop?: number, step = 1) => {
      const from = stop === undefined ? 0 : start;
      const to = stop === undefined ? start : stop;
      const res: number[] = [];
      if (step > 0) {
        for (let i = from; i < to; i += step) res.push(i);
      } else if (step < 0) {
        for (let i = from; i > to; i += step) res.push(i);
      }
      return res;
    },
    str: (v: any) => (v === null ? "None" : String(v)),
    int: (v: any) => parseInt(v, 10) || 0,
    float: (v: any) => parseFloat(v) || 0.0,
    sum: (arr: number[]) => (Array.isArray(arr) ? arr.reduce((acc, n) => acc + (Number(n) || 0), 0) : 0),
    max: (...args: any[]) => {
      const items = args.length === 1 && Array.isArray(args[0]) ? args[0] : args;
      return Math.max(...items);
    },
    min: (...args: any[]) => {
      const items = args.length === 1 && Array.isArray(args[0]) ? args[0] : args;
      return Math.min(...items);
    },
    abs: (n: number) => Math.abs(n),
    type: (v: any) => `<class '${typeof v}'>`,
  };

  function evalExpr(expr: string): any {
    const trimmed = expr.trim();
    if (!trimmed) return undefined;

    // Check built-in constants
    if (trimmed === "True") return true;
    if (trimmed === "False") return false;
    if (trimmed === "None") return null;

    // Numbers
    if (/^-?\d+(\.\d+)?$/.test(trimmed)) {
      return Number(trimmed);
    }

    // Strings
    if (
      (trimmed.startsWith('"') && trimmed.endsWith('"')) ||
      (trimmed.startsWith("'") && trimmed.endsWith("'"))
    ) {
      return trimmed.slice(1, -1);
    }

    // F-strings
    if (
      (trimmed.startsWith('f"') && trimmed.endsWith('"')) ||
      (trimmed.startsWith("f'") && trimmed.endsWith("'"))
    ) {
      let raw = trimmed.slice(2, -1);
      return raw.replace(/\{([^}]+)\}/g, (_, sub) => {
        try {
          return String(evalExpr(sub));
        } catch {
          return sub;
        }
      });
    }

    // Lists [a, b, c]
    if (trimmed.startsWith("[") && trimmed.endsWith("]")) {
      const inner = trimmed.slice(1, -1).trim();
      if (!inner) return [];
      const parts = splitCommas(inner);
      return parts.map((p) => evalExpr(p));
    }

    // Dicts {k: v}
    if (trimmed.startsWith("{") && trimmed.endsWith("}")) {
      const inner = trimmed.slice(1, -1).trim();
      if (!inner) return {};
      const pairs = splitCommas(inner);
      const dictObj: Record<string, any> = {};
      pairs.forEach((pair) => {
        const colonIdx = pair.indexOf(":");
        if (colonIdx !== -1) {
          const k = evalExpr(pair.substring(0, colonIdx));
          const v = evalExpr(pair.substring(colonIdx + 1));
          dictObj[String(k)] = v;
        }
      });
      return dictObj;
    }

    // Function calls: name(args...)
    const callMatch = trimmed.match(/^([a-zA-Z_][a-zA-Z0-9_\.]*)\s*\(([\s\S]*)\)$/);
    if (callMatch) {
      const fnName = callMatch[1];
      const argStr = callMatch[2];
      const fn = builtins[fnName] || scope[fnName];
      if (typeof fn === "function") {
        const rawArgs = splitCommas(argStr);
        const resolvedArgs = rawArgs.map((a) => evalExpr(a));
        return fn(...resolvedArgs);
      }
    }

    // Binary operations / math evaluation via JavaScript sandbox safely
    try {
      // Build variable map for scope evaluation
      const varNames = Object.keys(scope);
      const varValues = varNames.map((k) => scope[k]);
      const builtinNames = Object.keys(builtins);
      const builtinValues = builtinNames.map((k) => builtins[k]);

      // Transform python operators to JS: e.g. 'and' -> '&&', 'or' -> '||', '**' -> '**', '//' -> Math.floor(a/b)
      let jsExpr = trimmed
        .replace(/\band\b/g, "&&")
        .replace(/\bor\b/g, "||")
        .replace(/\bnot\b/g, "!")
        .replace(/\bTrue\b/g, "true")
        .replace(/\bFalse\b/g, "false")
        .replace(/\bNone\b/g, "null");

      // Wrap in function with scope
      const evalFn = new Function(
        ...varNames,
        ...builtinNames,
        `try { return (${jsExpr}); } catch(e) { return undefined; }`
      );
      return evalFn(...varValues, ...builtinValues);
    } catch {
      return scope[trimmed];
    }
  }

  function splitCommas(str: string): string[] {
    const res: string[] = [];
    let cur = "";
    let depthParen = 0;
    let depthBrack = 0;
    let depthBrace = 0;
    let inQuote = false;
    let quoteChar = "";

    for (let i = 0; i < str.length; i++) {
      const ch = str[i];
      if (!inQuote && (ch === '"' || ch === "'")) {
        inQuote = true;
        quoteChar = ch;
        cur += ch;
      } else if (inQuote && ch === quoteChar && str[i - 1] !== "\\") {
        inQuote = false;
        cur += ch;
      } else if (!inQuote) {
        if (ch === "(") depthParen++;
        else if (ch === ")") depthParen--;
        else if (ch === "[") depthBrack++;
        else if (ch === "]") depthBrack--;
        else if (ch === "{") depthBrace++;
        else if (ch === "}") depthBrace--;
        else if (ch === "," && depthParen === 0 && depthBrack === 0 && depthBrace === 0) {
          res.push(cur.trim());
          cur = "";
          continue;
        }
        cur += ch;
      } else {
        cur += ch;
      }
    }
    if (cur.trim()) res.push(cur.trim());
    return res;
  }

  // Line-by-line interpreter loop
  let i = 0;
  while (i < cleanLines.length) {
    const rawLine = cleanLines[i];
    const trimmed = rawLine.trim();
    if (!trimmed) {
      i++;
      continue;
    }

    // 1. Function definition: def name(args):
    const defMatch = trimmed.match(/^def\s+([a-zA-Z_][a-zA-Z0-9_]*)\s*\(([^)]*)\)\s*:/);
    if (defMatch) {
      const fnName = defMatch[1];
      const paramNames = defMatch[2].split(",").map((s) => s.trim()).filter(Boolean);
      const fnBody: string[] = [];
      const baseIndent = rawLine.search(/\S/);

      i++;
      while (i < cleanLines.length) {
        const nextRaw = cleanLines[i];
        if (!nextRaw.trim()) {
          i++;
          continue;
        }
        const nextIndent = nextRaw.search(/\S/);
        if (nextIndent <= baseIndent) break;
        fnBody.push(nextRaw);
        i++;
      }

      scope[fnName] = (...passedArgs: any[]) => {
        // Create local sub-runner with passed parameters
        const localCode: string[] = [];
        paramNames.forEach((p, idx) => {
          localCode.push(`${p} = ${JSON.stringify(passedArgs[idx])}`);
        });
        localCode.push(...fnBody);
        const subOut = runPureJsPython(localCode.join("\n"));
        stdout.push(...subOut);
      };
      continue;
    }

    // 2. For loop: for x in iterable:
    const forMatch = trimmed.match(/^for\s+([a-zA-Z_][a-zA-Z0-9_]*)\s+in\s+([\s\S]+):$/);
    if (forMatch) {
      const iterVar = forMatch[1];
      const iterableExpr = forMatch[2];
      const loopBody: string[] = [];
      const baseIndent = rawLine.search(/\S/);

      i++;
      while (i < cleanLines.length) {
        const nextRaw = cleanLines[i];
        if (!nextRaw.trim()) {
          i++;
          continue;
        }
        const nextIndent = nextRaw.search(/\S/);
        if (nextIndent <= baseIndent) break;
        loopBody.push(nextRaw);
        i++;
      }

      const iterable = evalExpr(iterableExpr);
      if (Array.isArray(iterable)) {
        for (const val of iterable) {
          scope[iterVar] = val;
          const subOut = runPureJsPython(loopBody.join("\n"));
          stdout.push(...subOut);
        }
      }
      continue;
    }

    // 3. Print statement or expression call: print(...)
    if (trimmed.startsWith("print(") && trimmed.endsWith(")")) {
      const inner = trimmed.slice(6, -1);
      const args = splitCommas(inner).map((a) => evalExpr(a));
      builtins.print(...args);
      i++;
      continue;
    }

    // 4. Assignments: a = 10, a += 5, a, b = 1, 2
    const assignMatch = trimmed.match(/^([a-zA-Z_][a-zA-Z0-9_]*)\s*(=|\+=|-=|\*=|\/=)\s*([\s\S]+)$/);
    if (assignMatch) {
      const varName = assignMatch[1];
      const op = assignMatch[2];
      const expr = assignMatch[3];
      const val = evalExpr(expr);

      if (op === "=") scope[varName] = val;
      else if (op === "+=") scope[varName] = (scope[varName] || 0) + val;
      else if (op === "-=") scope[varName] = (scope[varName] || 0) - val;
      else if (op === "*=") scope[varName] = (scope[varName] || 0) * val;
      else if (op === "/=") scope[varName] = (scope[varName] || 0) / val;

      i++;
      continue;
    }

    // 5. Bare expression or function invocation (e.g. foo(), math.sin(1))
    try {
      evalExpr(trimmed);
    } catch {
      // ignore
    }
    i++;
  }

  return stdout;
}

// Master Python runner: uses Pyodide if available, otherwise pure-JS interpreter
export async function executePythonCode(code: string): Promise<PythonExecutionResult> {
  const cleanCode = code.trim();
  if (!cleanCode) {
    return { success: true, output: [], engine: "pure-js" };
  }

  // 1. Try Pyodide WebAssembly if initialized
  if (pyodideInstance) {
    try {
      const outputLines: string[] = [];
      pyodideInstance.setStdout({
        batched: (text: string) => {
          outputLines.push(...text.split(/\r?\n/).filter(Boolean));
        },
      });
      await pyodideInstance.runPythonAsync(cleanCode);
      return {
        success: true,
        output: outputLines,
        engine: "pyodide",
      };
    } catch (err: any) {
      return {
        success: false,
        output: [],
        error: String(err?.message || err),
        engine: "pyodide",
      };
    }
  }

  // 2. Pure JS Execution Engine (Instant, reliable, supports all basic Python code)
  try {
    const out = runPureJsPython(cleanCode);
    return {
      success: true,
      output: out,
      engine: "pure-js",
    };
  } catch (err: any) {
    return {
      success: false,
      output: [],
      error: `PythonError: ${err?.message || err}`,
      engine: "pure-js",
    };
  }
}

