#!/usr/bin/env bash
# Renderiza todos os .mscx em tom menor para PDF (1 por hino) e monta o
# final.pdf (capa + hinos 1-480 + divisória de coros + coros 1-6).
# Requer: musescore3 (apt install musescore3) e ghostscript.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
XML="$ROOT/do/musescore/xml"
PDF="$ROOT/do/pdf"
LOG="$ROOT/tools/render.log"

MSCORE=$(command -v mscore3 || command -v musescore3 || command -v mscore) || {
  echo "musescore3 não encontrado. Instale com: sudo apt-get install -y musescore3" >&2
  exit 1
}

render() {
  local in="$1" out="$2"
  QT_QPA_PLATFORM=offscreen "$MSCORE" -o "$out" "$in" >/dev/null 2>&1 && return 0
  xvfb-run -a "$MSCORE" -o "$out" "$in" >/dev/null 2>&1
}
export -f render
export MSCORE

: > "$LOG"
echo "Renderizando $(ls "$XML"/*.mscx | wc -l) partituras com $MSCORE ..."
ls "$XML"/*.mscx | xargs -P 4 -I{} bash -c '
  in="{}"; base=$(basename "$in" .mscx)
  out="'"$PDF"'/$base.pdf"
  if render "$in" "$out"; then echo "OK $base"; else echo "FALHOU $base"; fi
' >> "$LOG" 2>&1

falhas=$(grep -c '^FALHOU' "$LOG" || true)
echo "Renderização concluída. Falhas: $falhas (ver $LOG)"
[ "$falhas" -gt 0 ] && grep '^FALHOU' "$LOG"

# ---- final.pdf (junção lossless com pikepdf: preserva as fontes) ----
python3 - "$PDF" <<'EOF'
import pikepdf, os, sys
pdf_dir = sys.argv[1]
os.chdir(pdf_dir)
ordem = ['hino-0.pdf', 'hino-0-1.pdf']
ordem += [f'hino-{i}.pdf' for i in range(1, 481) if os.path.exists(f'hino-{i}.pdf')]
ordem += ['coro-0.pdf'] + [f'coro-{i}.pdf' for i in range(1, 7) if os.path.exists(f'coro-{i}.pdf')]
out = pikepdf.Pdf.new()
for f in ordem:
    with pikepdf.open(f) as src:
        out.pages.extend(src.pages)
out.save('final.pdf')
print(f'final.pdf: {len(ordem)} arquivos, {len(out.pages)} páginas')
EOF
