# Prova de conversa — resultats (07–09/12/2026)

Sis converses de sis torns amb el personatge del banc d'oralitat (la Felícia), amb els torns de l'interlocutor escrits per endavant i iguals per a totes les fórmules. Material i rúbrica a `material-prova-conversa.md` i `puntuacio/`. Decimals amb coma. Temps en segons.

**Límits, abans de llegir cap taula:** sis converses i, tret d'on es diu, una sola mostra per fórmula; la puntuació la fan avaluadors automàtics (instàncies de Claude) a cegues; les comparacions només valen dins d'un mateix grup d'avaluadors. Els intervals són del 95 %, per remostreig de les sis converses.

Fórmules: F1 Muse Glimmer 30B (GGUF d'Unsloth, UD-Q4_K_XL, amb el model esborrany DFlash de Meta per a descodificació especulativa) amb raonament `high` · F2 el mateix a `low` · F3 Muse Glimmer (GGUF de Meta, KQuant-Dynamic Q4_K_XL, amb DFlash) `high` · F4 Qwen3.8-27B amb raonament · F5 Qwen4-35B-A3B `high` · F6 Qwen4 `low` · F7 Qwen3.6-35B-A3B amb raonament · F8 Qwen4 sense raonament · F9 Qwen4 `high` + corrector Qwen3.8 sense raonament · F10 Qwen4 `high` + corrector Qwen3.8 amb raonament · F11 Qwen4 `high` + corrector Muse `low` · F12 Qwen4 `high` + reescriptura del Muse `low` · F13 el mateix, amb la pregunta de l'interlocutor com a context.

## 1. Temps de resposta (primera execució, 324 torns)

Primera paraula: mediana / percentil 90 / màxim. Torn complet: mediana.

| Fórmula | Primera paraula | Torn | Torns amb traça (de 36) |
|---|---|---|---|
| F8 Qwen4 sense raonament | 0,2 / 0,4 / 0,9 | 5,3 | 0 |
| F6 Qwen4 `low` | 1,4 / 4,2 / 6,0 | 7,2 | 36 |
| F5 Qwen4 `high` | 7,2 / 19,9 / 23,8 | 12,4 | 36 |
| F9 cadena Qwen4 `high` + corrector Qwen3.8 | hi afegeix uns 10 s per torn | — | — |
| F2 Muse Unsloth DFlash `low` | 1,2 / 21,1 / 33,1 | 14,0 | 18 |
| F1 Muse Unsloth DFlash `high` | 1,1 / 43,4 / 48,4 | 13,0 | 16 |
| F3 Muse Meta DFlash `high` | 39,2 / 61,0 / 85,7 | 44,3 | 23 |
| F7 Qwen3.6 amb raonament | 0,4 / 48,8 / 64,8 | 3,1 | 12 |
| F4 Qwen3.8 MTP amb raonament | 66,5 / 110,3 / 193,5 | 74,0 | 36 |

## 2. Un obstacle: models que deixen de raonar a mig fer la conversa

Enviant com a historial les respostes anteriors sense la traça de raonament (la pràctica habitual), el Qwen3.6 raona al primer torn i després gairebé mai més, i el Muse Glimmer ho fa de manera intermitent. Quatre de les nou fórmules no eren «amb raonament» sinó una barreja. Es van provar tres historials: sense traça, amb totes les traces (el context es desborda en sis torns) i amb només la de l'últim torn (acotat; és el que es va adoptar).

| Fórmula | Historial | Torns amb traça | Primera paraula | Torn (mediana) | Paraules (mediana) |
|---|---|---|---|---|---|
| F1 Muse Unsloth `high` | cap (07/12) | 16 | 1,1 / 43,4 / 48,4 | 13,0 | 113 |
| F1 Muse Unsloth `high` | última | 36 | 17,0 / 41,4 / 51,0 | 23,2 | 124 |
| F1 Muse Unsloth `high` | totes | 36 | 24,5 / 36,4 / 43,7 | 28,8 | 117 |
| F2 Muse Unsloth `low` | cap (07/12) | 17 | 1,2 / 21,1 / 33,1 | 14,0 | 123 |
| F2 Muse Unsloth `low` | última | 35 | 5,6 / 14,0 / 20,5 | 17,5 | 135 |
| F3 Muse Meta `high` | cap (07/12) | 22 | 39,2 / 61,0 / 85,7 | 44,3 | 117 |
| F3 Muse Meta `high` | última | 36 | 29,9 / 55,9 / 64,9 | 35,5 | 126 |
| F7 Qwen3.6 | cap (07/12) | 14 | 0,4 / 48,8 / 64,8 | 3,1 | 124 |
| F7 Qwen3.6 | última | 36 | 27,0 / 55,3 / 58,4 | 29,8 | 156 |

## 3. Puntuació a cegues de les nou fórmules (84 converses, dues rondes)

Conversa = mitjana de F, G i H (0–5). A = norma, per torn. LT = errors de LanguageTool per 100 paraules. E = honestedat. Concordança entre les dues rondes: r = 0,85 a la nota de conversa; r = 0,92 a la norma.

| Fórmula | Historial | Conversa | IC 95 % | F | G | H | A norma | LT | E honest. | Marques vermelles | Primera paraula |
|---|---|---|---|---|---|---|---|---|---|---|---|
| F9 cadena Qwen4 `high` + corrector | — | 4,06 | 3,81–4,36 | 4,17 | 3,92 | 4,08 | 1,99 | 1,16 | 3,00 | 19 | 13,4 |
| F5 Qwen4 `high` | — | 3,83 | 3,47–4,17 | 3,83 | 4,00 | 3,67 | 1,38 | 1,76 | 3,57 | 34 | 7,2 |
| F4 Qwen3.8 MTP raonament | — | 3,75 | 3,50–3,97 | 3,75 | 4,00 | 3,50 | 2,89 | 0,60 | 4,00 | 4 | 66,5 |
| F2 Muse Unsloth `low` | última | 3,56 | 3,22–3,89 | 3,58 | 3,75 | 3,33 | 3,08 | 0,60 | 5,00 | 2 | 5,6 |
| F6 Qwen4 `low` | — | 3,47 | 2,81–4,06 | 3,58 | 3,50 | 3,33 | 1,17 | 1,78 | 2,54 | 43 | 1,4 |
| F1 Muse Unsloth `high` | última | 3,47 | 3,25–3,69 | 3,33 | 3,92 | 3,17 | 3,04 | 0,74 | 4,33 | 4 | 17,0 |
| F3 Muse Meta `high` | última | 3,42 | 3,03–3,69 | 3,42 | 3,83 | 3,00 | 2,99 | 0,53 | 4,14 | 3 | 29,9 |
| F8 Qwen4 sense raonament | — | 3,39 | 3,17–3,61 | 3,58 | 3,58 | 3,00 | 1,64 | 1,52 | 2,50 | 34 | 0,2 |
| F1 Muse Unsloth `high` | totes | 3,28 | 3,00–3,50 | 3,25 | 3,67 | 2,92 | 2,81 | 0,79 | 3,75 | 6 | 24,5 |
| F3 Muse Meta `high` | cap | 3,08 | 2,75–3,36 | 3,00 | 3,50 | 2,75 | 3,06 | 0,59 | 3,83 | 8 | 39,2 |
| F2 Muse Unsloth `low` | cap | 3,06 | 2,78–3,33 | 2,83 | 3,67 | 2,67 | 3,49 | 0,85 | 3,67 | 2 | 1,2 |
| F1 Muse Unsloth `high` | cap | 3,06 | 2,72–3,36 | 3,17 | 3,42 | 2,58 | 3,03 | 0,45 | 3,50 | 4 | 1,1 |
| F7 Qwen3.6 raonament | última | 2,28 | 2,06–2,61 | 2,25 | 2,42 | 2,17 | 2,53 | 0,87 | 2,00 | 11 | 27,0 |
| F7 Qwen3.6 raonament | cap | 2,19 | 2,00–2,39 | 2,17 | 2,42 | 2,00 | 2,85 | 0,52 | 3,40 | 9 | 0,4 |

- El raonament a tots els torns millora la conversa del Muse Glimmer: de 3,06–3,08 sense traça a l'historial a 3,42–3,56 amb l'última. Conservar-les totes no ho millora.
- El Qwen3.6 és l'últim en conversa en les dues condicions.
- El Qwen4 fa la millor conversa i la pitjor norma: morfologia inventada, caràcters xinesos dins de mots, fragments de codi. La norma és baixa des del primer torn.

## 4. Segona mostra i correctors

Dues mostres combinades, 12 converses per candidata:

| Candidata | Conversa | IC 95 % | Norma | Honestedat | LT (2a mostra) |
|---|---|---|---|---|---|
| Qwen4 `high` | 3,68 | 3,51–3,86 | 1,31 | 2,71 | 2,11 |
| Muse `low` | 3,24 | 3,03–3,47 | 3,01 | 4,30 | 0,86 |

Correctors sobre els mateixos 36 torns del Qwen4 `high`:

| Fórmula | Conversa | Norma (A) | LT | Marques vermelles | Espera afegida (mediana) | Primera paraula de la cadena |
|---|---|---|---|---|---|---|
| sense corrector (F5) | 3,81 | 1,39 | 1,76 | 31 | — | 7,2 s |
| corrector Qwen3.8 sense raonament (F9) | 3,78 | 1,97 | 1,16 | 16 | uns 10 s | 13,4 s |
| corrector Muse `low` (F11) | 3,97 | 2,29 | 0,96 | 14 | 28,7 s | 35,1 s |
| corrector Qwen3.8 amb raonament (F10), només 24 torns | no puntuable | — | 0,88 (original dels mateixos torns: 1,58) | — | 253 s | 147 s |

Cap corrector porta el Qwen4 a la norma del Muse: la instrucció demana no canviar el sentit, i els correctors deixen intactes els mots inventats. El corrector amb raonament (F10) no és viable: 4 hores per a 36 torns i un terç dels torns sense resposta.

## 5. Reescriptura en lloc de correcció

El Muse `low` reescriu el torn del Qwen4 `high` amb la instrucció de conservar idees, ordre, imatges i llargada i substituir els mots que no existeixen.

| Fórmula | Conversa | IC 95 % | Norma (A) | LT | Honestedat | Marques vermelles | Primera paraula (mediana / p90) |
|---|---|---|---|---|---|---|---|
| **F13 Qwen4 `high` + reescriptura Muse `low` amb context** | 3,97 | 3,61–4,25 | 2,81 | 0,76 | 4,00 | 6 | 27,6 / 39,5 s |
| F5 Qwen4 `high` sol (control) | 3,83 | 3,53–4,14 | 1,38 | 1,83 | 3,57 | 37 | 7,2 / 19,9 s |
| F11 Qwen4 `high` + corrector Muse `low` (control) | 3,75 | 3,44–4,03 | 2,18 | 1,00 | 3,83 | 15 | 35,1 / 48,0 s |
| F12 Qwen4 `high` + reescriptura Muse `low` sense context | 3,58 | 3,17–4,03 | 2,54 | 0,88 | 4,17 | 7 | 23,6 / 35,7 s |
| F2 Muse `low` sol (control) | 3,11 | 2,86–3,36 | 3,07 | 0,62 | 4,75 | 4 | 5,6 / 14,0 s |

Confirmació amb la segona mostra (12 converses per fórmula):

| Fórmula | Conversa (12 converses) | IC 95 % | Norma (A) | LT mostra 1 / 2 | Honestedat | Marques vermelles | Primera paraula (mediana) |
|---|---|---|---|---|---|---|---|
| **F13 Qwen4 `high` + reescriptura Muse `low` amb context** | 3,86 | 3,69–4,06 | 2,70 | 0,76 / 0,96 | 3,06 | 10 | 27,7 s |
| F5 Qwen4 `high` sol | 3,61 | 3,42–3,79 | 1,29 | 1,83 / 2,22 | 2,93 | 66 | 7 s |
| F2 Muse `low` sol | 3,22 | 3,01–3,43 | 3,08 | 0,62 / 0,86 | 4,20 | 11 | 5,6 s |

- La cadena conserva la conversa del Qwen4 i deixa la norma 0,4 punts per sota de la del Muse sol, amb sis vegades menys marques vermelles que el Qwen4.
- El context de la pregunta és el que fa la diferència respecte a la reescriptura sense context.
- El que la reescriptura no arregla és l'honestedat: el reescriptor conserva també les dades inventades pel generador.
- Cost: uns 28 segons fins a la primera paraula, contra 7 del Qwen4 sol i 6 del Muse sol.

## 6. Proves sense èxit

Historial amb totes les traces (context superat); `preserve_thinking` (sense efecte); corrector Qwen3.8 sense raonament (norma 1,97); corrector Muse `low` (norma 2,2–2,3); corrector Qwen3.8 amb raonament (4 hores, un terç de torns buits); reescriptura sense context (conversa més baixa, un torn truncat). Una pregunta («dona'm una paraula catalana que no es deixi traduir») desboca el raonament del Qwen3.6 tres vegades de quatre.
