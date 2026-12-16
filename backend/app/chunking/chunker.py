"""Step 3 - Chunking: split a file into meaningful pieces (one per function/class/component) + leftover code."""
SYMBOL_WINDOW, LEFTOVER_WINDOW, OVERLAP = 100, 60, 10

def _windows(s: int, e: int, size: int) -> list[tuple[int, int]]:
    if e - s + 1 <= size:
        return [(s, e)]
    out, cur = [], s
    while cur <= e:
        end = min(cur + size - 1, e)
        out.append((cur, end))
        if end == e:
            break
        cur = end - OVERLAP + 1
    return out

def chunk_file(path: str, content: str, symbols: list[dict]) -> list[dict]:
    lines = content.splitlines()
    n = len(lines)
    covered = [False] * (n + 2)
    chunks = []

    def add(s, e, symbol, kind, calls):
        text = "\n".join(lines[s - 1:e])
        if text.strip():
            chunks.append({"file": path, "start_line": s, "end_line": e, "symbol": symbol, "kind": kind, "calls": calls, "text": text})

    for sym in symbols:
        s, e = max(sym["start_line"], 1), min(sym["end_line"], n)
        if e < s:
            continue
        if sym["kind"] == "class" and sym.get("has_children"):
            e = min(s + 11, e)                      # class header only; its methods are chunked on their own
            add(s, e, sym["name"], "class", [])
        else:
            for ws, we in _windows(s, e, SYMBOL_WINDOW):
                add(ws, we, sym["name"], sym["kind"], sym["calls"])
        for i in range(s, e + 1):
            covered[i] = True

    name = path.rsplit("/", 1)[-1]
    i = 1
    while i <= n:                                   # everything not inside a symbol (imports, config, plain files)
        if covered[i]:
            i += 1
            continue
        j = i
        while j + 1 <= n and not covered[j + 1]:
            j += 1
        for ws, we in _windows(i, j, LEFTOVER_WINDOW):
            add(ws, we, "(module)" if symbols else name, "module" if symbols else "file", [])
        i = j + 1
    return chunks
