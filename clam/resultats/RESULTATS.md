# Resultats CLAM — 8 models, execució local (17/09/2026)

Agregació feta amb el codi de [Softcatala/ai-eval-catalan](https://github.com/Softcatala/ai-eval-catalan) (`summarize_results.py`, versió del 13/09/2026), sense tocar-ne cap fórmula: cada tasca es normalitza a 0–1 amb `(valor − línia base) / (1 − línia base)` i el CLAM és la mitjana × 100. Els JSON crus d'aquesta carpeta són tal com els escriu el harness.

## Validació d'àncores

Tres models re-executats aquí coincideixen amb la taula publicada de Softcatalà (versió del 06/09/2026) malgrat el maquinari, el backend i, en un cas, la quantització diferents:

| Àncora | CLAM publicat | CLAM local | Diferència |
|---|---|---|---|
| Qwen3.8-27B | 62,9 | 62,8 | −0,1 |
| Muse Glimmer 30B (quant idèntica) | 60,0 | 59,8 | −0,2 |
| Gemma 4 26B | 58,5 | 58,7 | +0,2 |

Marge d'error implícit de la comparació: **±0,3 punts de CLAM** (i ±0,02 per mètrica individual, verificat durant el calibratge).

## Taula agregada

Components normalitzats 0–1; CLAM sobre 100.

| Model (quantització) | CLAM | STS | CatCoLA | CLUB | CaSum | Traducció | IFEval | Mantinc |
|---|---|---|---|---|---|---|---|---|
| Qwen3.8-27B (UD-Q4_K_XL) | **62,8** | 0,76 | 0,41 | 0,75 | 0,46 | 0,42 | 0,76 | 0,83 |
| Qwen3.6-35B-A3B (Q4_K_M) | **61,2** | 0,73 | 0,33 | 0,73 | 0,43 | 0,43 | 0,80 | 0,84 |
| Muse Glimmer 30B (UD-Q4_K_XL) | 59,8 | 0,73 | 0,31 | 0,66 | 0,36 | 0,42 | 0,86 | 0,84 |
| Gemma 4 26B-A4B (UD-Q4_K_M) | 58,7 | 0,72 | 0,27 | 0,78 | 0,43 | 0,39 | 0,70 | 0,82 |
| gpt-oss-120b (MXFP4) * | 56,4 | 0,66 | 0,38 | 0,65 | 0,37 | 0,40 | 0,71 | 0,79 |
| Mistral Small 4 (UD-Q4_K_M) | 48,5 | 0,53 | 0,25 | 0,60 | 0,37 | 0,41 | 0,58 | 0,65 |
| ALIA-40b-2601 (Q8_0) | 47,1 | 0,46 | 0,43 | 0,38 | 0,33 | 0,41 | 0,34 | 0,93 |
| ALIA-40b-**2605** (Q8_0) † | 57,0 | 0,47 | 0,47 | 0,74 | 0,49 | 0,43 | 0,62 | 0,77 |
| Apertus-8B-2509 (Q8_0) | 45,7 | 0,23 | 0,24 | 0,71 | 0,42 | 0,31 | 0,55 | 0,74 |

\* **gpt-oss-120b, tractament excepcional**: vegeu `../gpt-oss-excepcio.md`. El format Harmony del model no té mode sense raonament, de manera que va córrer amb l'esforç de raonament al mínim (`low`) en lloc de la condició comuna de raonament desactivat, i amb el marge de tokens ampliat perquè la resposta capiga darrere del segment de raonament. El seu número no és estrictament comparable als altres set.

## Actualitzacions

† **ALIA-40b-instruct-2605** (afegida l'1/10/2026): la revisió del BSC posterior a la nostra tanda, mesurada aquí en Q8_0 — quantització que la taula de Softcatalà no cobreix (ells publiquen la Q4_K_M de mradermacher, CLAM 58,0; la nostra Q8 dona 57,0, amb tots els components a ±0,03: validació creuada un cop més). Comparada amb la 2601 en les mateixes condicions i quantització, el salt és del model, no de l'entorn: IFEval 0,34 → 0,62, CLUB F1 0,38 → 0,74, respostes invàlides del 9,2% a zero — l'obediència era el seu taló d'Aquil·les i l'han arreglada — amb un peatge mesurable: el Mantinc baixa de 0,93 a 0,77. La fila de la 2601 es conserva com a referència històrica de la versió que vam avaluar originalment.

## Lectures destacades

- **Qwen3.8-27B, primer**, a un pas de gpt-5.4-mini (63,4) de la taula de núvol de Softcatalà. Amb el nostre banc d'oralitat (vegeu `../../banc-oralitat/`), que corona Muse Glimmer–Qwen3.8 en empat tècnic, els dos mètodes assenyalen la mateixa parella de caps de cartell.
- **ALIA-40b, el perfil més extrem de la taula**: el millor Mantinc (0,93) i el millor CatCoLA (0,43) — el model més estable en la llengua i el millor jutge d'acceptabilitat — coexistint amb el pitjor IFEval (0,34) i un CLUB enfonsat per verbositat (troba la resposta: EM 0,83; l'enterra: F1 0,38). En una frase: el model que més sap de català i el que menys obeeix. El banc d'oralitat hi convergeix per una via independent (norma alta, disciplina de forma nul·la).
- **gpt-oss-120b**: disciplinat (IFEval 0,71) i contingut, però amb el taló d'Aquil·les croslingüístic que el banc també va veure — 21% de fallades de llengua al Mantinc, el pitjor resultat croslingüístic bàsic (0,65) i traça de raonament en anglès.
- **La mida no mana**: els dos MoE grossos (gpt-oss 120B, Small 4 119B) queden per sota de densos i MoE de 27–35B en un compost de català.
