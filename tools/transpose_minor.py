#!/usr/bin/env python3
"""
Converte hinos do Hinário 5 CCB (MuseScore 2 .mscx) do modo maior para o
menor paralelo (menor harmônica: abaixa 3ª e 6ª, mantém a sensível).

Regras:
- Armadura: k -> k-3. Se k-3 <= -7, enharmoniza (k-3+12, tpc de todas as
  notas +12): Réb maior -> Dó# menor, Láb maior -> Sol# menor.
- Notas (tpc relativo à tônica T da tonalidade maior original):
    tpc == T+4 (3ª maior) -> tpc-7, pitch-1
    tpc == T+3 (6ª maior) -> tpc-7, pitch-1
    demais notas inalteradas (menor harmônica preserva a sensível T+5)
- <Accidental> explícito é removido das notas alteradas (o MuseScore
  recalcula a exibição a partir de tpc x armadura).
- Hinos detectados como já em tom menor são copiados sem alteração.

Uso: transpose_minor.py [--detect-only] SRC_DIR DST_DIR [arquivos...]
"""
import re
import sys
import os
import json

KEYSIG_RE = re.compile(r'(<KeySig>\s*<accidental>)(-?\d+)(</accidental>)')
NOTE_RE = re.compile(r'<Note>.*?</Note>', re.S)
PITCH_RE = re.compile(r'(<pitch>)(-?\d+)(</pitch>)')
TPC_RE = re.compile(r'(<tpc>)(-?\d+)(</tpc>)')
ACC_RE = re.compile(r'\s*<Accidental>.*?</Accidental>', re.S)
BODY_STAFF_RE = re.compile(r'^    <Staff id="(\d+)">$', re.M)
CHORD_RE = re.compile(r'<Chord>.*?\n          </Chord>', re.S)
MEASURE1_RE = re.compile(r'<Measure number="1"[^>]*>')
TIMESIG_RE = re.compile(r'<TimeSig>')

KEYSIG_TEMPLATE = '<KeySig>\n          <accidental>{k}</accidental>\n          </KeySig>\n        '


def get_keysig(txt):
    ks = KEYSIG_RE.findall(txt)
    vals = {int(v) for _, v, _ in ks}
    if len(vals) > 1:
        raise ValueError(f'múltiplas armaduras: {vals}')
    return (vals.pop() if vals else 0), bool(ks)


def final_bass_note(txt):
    """(pitch, tpc) da nota mais grave do último acorde do último pentagrama."""
    starts = [m.start() for m in BODY_STAFF_RE.finditer(txt)]
    if not starts:
        raise ValueError('nenhum pentagrama no corpo')
    last_staff = txt[starts[-1]:]
    chords = CHORD_RE.findall(last_staff)
    if not chords:
        raise ValueError('nenhum acorde no último pentagrama')
    notes = []
    for n in NOTE_RE.findall(chords[-1]):
        p = PITCH_RE.search(n)
        t = TPC_RE.search(n)
        if p and t:
            notes.append((int(p.group(2)), int(t.group(2))))
    if not notes:
        raise ValueError('acorde final sem notas')
    return min(notes)


def detect_mode(txt):
    """'major' | 'minor' | 'unknown:<detalhe>'"""
    k, _ = get_keysig(txt)
    try:
        pitch, tpc = final_bass_note(txt)
    except ValueError as e:
        return f'unknown:{e}'
    if tpc == 14 + k:
        return 'major'
    if tpc == 17 + k:
        return 'minor'
    return f'unknown:baixo final tpc={tpc}, k={k}'


def convert(txt):
    """Retorna (novo_txt, stats)."""
    k, has_keysig = get_keysig(txt)
    T = 14 + k                      # tpc da tônica (maior)
    new_k = k - 3                   # menor paralela
    enh = new_k <= -7               # enharmonizar p/ lado dos sustenidos
    if enh:
        new_k += 12
    stats = {'k': k, 'new_k': new_k, 'enharmonic': enh,
             'notes': 0, 'lowered': 0, 'keysig_inserted': 0}

    def fix_note(m):
        block = m.group(0)
        stats['notes'] += 1
        t = int(TPC_RE.search(block).group(2))
        changed = False
        if t in (T + 4, T + 3):     # 3ª maior ou 6ª maior
            t -= 7
            block = PITCH_RE.sub(lambda p: f'{p.group(1)}{int(p.group(2)) - 1}{p.group(3)}', block, count=1)
            changed = True
            stats['lowered'] += 1
        if enh:
            t += 12
            changed = True
        if changed:
            block = TPC_RE.sub(lambda x: f'{x.group(1)}{t}{x.group(3)}', block, count=1)
            block = ACC_RE.sub('', block)
        return block

    txt = NOTE_RE.sub(fix_note, txt)

    if has_keysig:
        txt = KEYSIG_RE.sub(lambda m: f'{m.group(1)}{new_k}{m.group(3)}', txt)
    else:
        # inserir KeySig antes do primeiro <TimeSig> após cada <Measure number="1">
        out, pos, ins = [], 0, 0
        for m1 in MEASURE1_RE.finditer(txt):
            ts = TIMESIG_RE.search(txt, m1.end())
            if not ts:
                raise ValueError('Measure 1 sem TimeSig')
            out.append(txt[pos:ts.start()])
            out.append(KEYSIG_TEMPLATE.format(k=new_k))
            pos = ts.start()
            ins += 1
        out.append(txt[pos:])
        txt = ''.join(out)
        stats['keysig_inserted'] = ins
    return txt, stats


def main():
    args = sys.argv[1:]
    detect_only = '--detect-only' in args
    args = [a for a in args if a != '--detect-only']
    src, dst = args[0], args[1]
    files = args[2:] or sorted(os.listdir(src))
    files = [f for f in files if f.endswith('.mscx')]
    os.makedirs(dst, exist_ok=True)

    report = {'converted': [], 'kept_minor': [], 'unknown': [], 'errors': []}
    for f in files:
        txt = open(os.path.join(src, f), encoding='utf-8').read()
        try:
            mode = detect_mode(txt)
            if detect_only:
                report.setdefault('detect', {})[f] = mode
                continue
            if mode == 'minor':
                out = txt
                report['kept_minor'].append(f)
            else:
                # 'major' e 'unknown' convertem; unknown é logado p/ revisão
                out, stats = convert(txt)
                report['converted'].append({'file': f, **stats})
                if mode.startswith('unknown'):
                    report['unknown'].append({'file': f, 'why': mode})
            with open(os.path.join(dst, f), 'w', encoding='utf-8') as fh:
                fh.write(out)
        except Exception as e:
            report['errors'].append({'file': f, 'error': str(e)})
    print(json.dumps(report, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
