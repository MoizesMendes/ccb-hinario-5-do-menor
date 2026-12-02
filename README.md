# Hinário nº 5 CCB em Dó — versão em tom menor (flauta, clarinete, oboé, fagote, trompete, trombone, bombardino e tuba)

Versão experimental do Hinário nº 5 da CCB para instrumentos afinados em Dó com **todos os hinos convertidos do modo maior para o menor paralelo** (menor harmônica: 3ª e 6ª abaixadas, sensível preservada), mantendo a tônica original de cada hino.

Derivado do projeto [ccb-hinario-5-do](https://github.com/eneiasramos/ccb-hinario-5-do) de Enéias Ramos de Melo.

## Regras da conversão

* Cada hino em tonalidade maior foi convertido para sua **menor paralela** (ex.: Mi♭ maior → Mi♭ menor), no modo **menor harmônica** — a sensível (7º grau) permanece elevada, preservando os acordes de dominante.
* Tonalidades que resultariam em armaduras de 7 ou mais bemóis foram enharmonizadas: Ré♭ maior → Dó♯ menor (4♯) e Lá♭ maior → Sol♯ menor (5♯).
* As partituras MuseScore (formato 2.x) estão em `do/musescore/xml/`.
* Os PDFs (um por hino + `final.pdf` com o hinário completo) estão em `do/pdf/`. A capa foi mantida da versão original.

## Ferramentas

* `tools/transpose_minor.py` — conversão maior → menor dos arquivos `.mscx`
* `tools/build_pdfs.sh` — renderização dos PDFs (requer `musescore3` e `ghostscript`)

## Status

* Hinos Oficiais: 1 a 430
* Hinos para Jovens e Menores: 431 a 480
* Coros: 1 a 6

---

Trabalho original: Copyright © 2016 - 2024 Enéias Ramos de Melo. Todos os direitos reservados.

**ATENÇÃO: Esse projeto não tem nenhum tipo de vínculo com a CCB.**
