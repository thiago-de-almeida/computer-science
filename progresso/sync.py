#!/usr/bin/env python3
"""Marca no README.md o status de cada curso vindo da página Grade OSSU.

Uso: python3 progresso/sync.py <progress.json>
  progress.json = documento progress/main do banco da página (só o campo "status" é lido).

Só o status vai para o repositório (que é público). Notas, sessões e provas nunca saem da página.
Idempotente: remove as marcas antigas antes de aplicar as novas.
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
MARK = {"done": "✅", "doing": "🚧", "skip": "⏭️"}
ANY_MARK = "(?:✅|🚧|⏭️)"


def main(progress_path):
    status = json.loads(pathlib.Path(progress_path).read_text(encoding="utf-8")).get("status") or {}
    courses = json.loads((ROOT / "progresso" / "courses.json").read_text(encoding="utf-8"))["courses"]
    readme = ROOT / "README.md"
    lines = readme.read_text(encoding="utf-8").split("\n")

    missing, counts = [], {k: 0 for k in MARK}
    for c in courses:
        pat = re.compile(r"^(?:" + ANY_MARK + r" )?(\[" + re.escape(c["name"]) + r"\]\()")
        hits = [i for i, l in enumerate(lines) if pat.match(l)]
        if not hits:
            missing.append(c["name"])
            continue
        st = status.get(c["id"])
        prefix = MARK[st] + " " if st in MARK else ""
        if st in MARK:
            counts[st] += 1
        for i in hits:
            lines[i] = pat.sub(lambda m: prefix + m.group(1), lines[i], count=1)

    readme.write_text("\n".join(lines), encoding="utf-8")
    summary = f"{counts['done']} feitos, {counts['doing']} fazendo, {counts['skip']} dispensados"
    if missing:
        summary += f"; {len(missing)} curso(s) não encontrados no README: " + ", ".join(missing[:5])
    print(summary)
    return 2 if missing else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
