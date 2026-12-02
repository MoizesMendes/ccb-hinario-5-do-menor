# Hinário nº 5 CCB em Dó — versão em tom menor (flauta, clarinete, oboé, fagote, trompete, trombone, bombardino e tuba)

Versão experimental do Hinário nº 5 da CCB para instrumentos afinados em Dó com **todos os hinos convertidos do modo maior para o menor paralelo** (menor harmônica: 3ª e 6ª abaixadas, sensível preservada), mantendo a tônica original de cada hino.

Derivado do projeto [ccb-hinario-5-do](https://github.com/eneiasramos/ccb-hinario-5-do) de Enéias Ramos de Melo.

## Download

* **[Baixe o hinário completo em tom menor (PDF, 694 páginas)](https://raw.githubusercontent.com/MoizesMendes/ccb-hinario-5-do-menor/master/do/pdf/final.pdf)**
* PDFs individuais por hino em [`do/pdf/`](do/pdf/)

## Regras da conversão

* Cada hino em tonalidade maior foi convertido para sua **menor paralela** (ex.: Mi♭ maior → Mi♭ menor), no modo **menor harmônica** — a sensível (7º grau) permanece elevada, preservando os acordes de dominante.
* Tonalidades que resultariam em armaduras de 7 ou mais bemóis foram enharmonizadas: Ré♭ maior → Dó♯ menor (4♯) e Lá♭ maior → Sol♯ menor (5♯).
* As partituras MuseScore (formato 2.x) estão em `do/musescore/xml/`.
* Os PDFs (um por hino + `final.pdf` com o hinário completo) estão em `do/pdf/`. A capa foi mantida da versão original.

## Como funciona a conversão

Toda a conversão é automatizada em Python puro (`tools/transpose_minor.py`), operando diretamente sobre o XML dos arquivos MuseScore 2 — sem abrir o editor. O ponto central é que o formato `.mscx` grava cada nota com dois campos:

* `<pitch>` — altura sonora absoluta (número MIDI);
* `<tpc>` — *tonal pitch class*, que codifica a **grafia** da nota no ciclo de quintas (Dó = 14, e cada quinta acima soma 1: Sol = 15, Ré = 16…; cada bemol subtrai 7). É o que distingue Sol♯ de Lá♭.

Isso torna a transformação maior → menor uma operação aritmética exata, sem ambiguidade enharmônica:

1. **Detecção de modo** — a tônica é inferida pela armadura e confirmada pela nota mais grave do acorde final do baixo (`tpc == 14 + k` → modo maior). Os 486 arquivos foram confirmados como maiores.
2. **Armadura** — `k → k − 3` no ciclo de quintas (Mi♭ maior, 3♭ → Mi♭ menor, 6♭). Nos 55 hinos em Dó maior, que não têm elemento `<KeySig>` no XML, a armadura de Dó menor é inserida nas duas pautas.
3. **Notas** — sendo `T` o tpc da tônica, apenas dois graus da escala mudam na menor harmônica:
   * 3ª maior (`tpc == T+4`) → 3ª menor: `tpc −= 7`, `pitch −= 1`;
   * 6ª maior (`tpc == T+3`) → 6ª menor: `tpc −= 7`, `pitch −= 1`;
   * a sensível (`T+5`) e todas as demais notas — cromatismos, dominantes secundárias — ficam intactas, pois a regra é por grafia (tpc), não por classe de altura.
4. **Enharmonia** — quando a nova armadura passaria de 6♭, soma-se 12 ao tpc de todas as notas (mesma altura sonora, grafia no lado dos sustenidos) e a armadura espelha: Ré♭ maior → Dó♯ menor, Lá♭ maior → Sol♯ menor.
5. **Acidentes visuais** — os elementos `<Accidental>` das notas alteradas são removidos; o MuseScore recalcula bequadros e bemóis de exibição a partir de tpc × armadura (os bequadros nas sensíveis surgem sozinhos).

A validação em massa compara cada arquivo convertido com o original: mesma contagem de notas, armaduras consistentes nas duas pautas, tpc dentro da faixa válida, coerência altura↔grafia (`(pitch − ((tpc−14)·7 mod 12)) mod 12 == 0`) e variação de altura restrita a {0, −1} semitom por nota. Resultado: 137.027 notas processadas, 27.998 abaixadas, zero erros.

## Ferramentas

* `tools/transpose_minor.py` — conversão maior → menor dos arquivos `.mscx` (Python puro, sem dependências)
* `tools/build_pdfs.sh` — renderização dos PDFs com MuseScore 3 headless e montagem do `final.pdf` com pikepdf (requer `musescore3`, `ghostscript` e `pikepdf`)

## Status

* Hinos Oficiais: 1 a 430
* Hinos para Jovens e Menores: 431 a 480
* Coros: 1 a 6

---

Trabalho original: Copyright © 2016 - 2024 Enéias Ramos de Melo. Todos os direitos reservados.

**ATENÇÃO: Esse projeto não tem nenhum tipo de vínculo com a CCB.**
