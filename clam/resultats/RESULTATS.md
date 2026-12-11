# Resultats CLAM — 16 execucions, 14 models, maquinari local (17/09/2026, actualitzat 11/12/2026)

> **Correcció de l'11/12/2026.** La traducció de l'Inkling 2 Mini publicada aquí des de finals de novembre (component 0,48; «la millor traducció de la taula, COMET en-ca 0,900») estava calculada sobre 74–168 frases de 400 per direcció: la versió del harness del 30/09 treia de COMET les respostes buides, i aquest model en donava a la majoria de frases perquè la generació s'aturava dins de la seva traça de raonament. La mesura s'ha repetit sobre les 400 frases. **El component de traducció passa de 0,48 a 0,41 i el CLAM de 62,9 a 62,0**: l'Inkling deixa d'empatar al capdamunt i queda per sota de les dues execucions del Qwen3.8 i del Gemma 4 31B. Explicació a `../excepcions-harness.md`, apartat 5. Cap altre model canvia: al gpt-oss, al Muse Glimmer i al Mistral Small 4 els falta una frase en una o dues direccions, sense efecte en la taula.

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
| Qwen3.8-27B (UD-Q4_K_XL, quant **UD3.1** del 11/11) ‡ | **63,2** | 0,77 | 0,42 | 0,76 | 0,46 | 0,43 | 0,76 | 0,84 |
| Gemma 4 31B (UD-Q4_K_XL) § | **63,2** | 0,77 | 0,40 | 0,78 | 0,44 | 0,42 | 0,83 | 0,79 |
| Qwen3.8-27B (UD-Q4_K_XL, quant de setembre) | **62,8** | 0,76 | 0,41 | 0,75 | 0,46 | 0,42 | 0,76 | 0,83 |
| Inkling 2 Mini (UD-Q4_K_XL) *‡ ¶ | **62,0** | 0,73 | 0,25 | 0,81 | 0,41 | 0,41 | 0,81 | 0,91 |
| Qwen3.6-35B-A3B (Q4_K_M) | **61,2** | 0,73 | 0,33 | 0,73 | 0,43 | 0,43 | 0,80 | 0,84 |
| Qwen4-35B-A3B (UD-Q4_K_XL) § | 60,3 | 0,78 | 0,32 | 0,75 | 0,44 | 0,40 | 0,69 | 0,84 |
| Muse Glimmer 30B (UD-Q4_K_XL) | 59,8 | 0,73 | 0,31 | 0,66 | 0,36 | 0,42 | 0,86 | 0,84 |
| Gemma 4 26B-A4B (UD-Q4_K_M) | 58,7 | 0,72 | 0,27 | 0,78 | 0,43 | 0,39 | 0,70 | 0,82 |
| gpt-oss-120b (MXFP4) * | 56,4 | 0,66 | 0,38 | 0,65 | 0,37 | 0,40 | 0,71 | 0,79 |
| Mistral Small 4 (UD-Q4_K_M) | 48,5 | 0,53 | 0,25 | 0,60 | 0,37 | 0,41 | 0,58 | 0,65 |
| ALIA-40b-2601 (Q8_0) | 47,1 | 0,46 | 0,43 | 0,38 | 0,33 | 0,41 | 0,34 | 0,93 |
| ALIA-40b-**2605** (Q8_0) † | 57,0 | 0,47 | 0,47 | 0,74 | 0,49 | 0,43 | 0,62 | 0,77 |
| Qwen3.5-4B (Q4_K_M) ‡ | 56,8 | 0,71 | 0,21 | 0,70 | 0,40 | 0,38 | 0,67 | 0,91 |
| ALIA-40b-**2606** (Q8_0) ‡ | 54,0 | 0,54 | 0,48 | 0,61 | 0,38 | 0,44 | 0,72 | 0,62 |
| Apertus v1.5 8B (Q8_0, GGUF propi) § | 55,6 | 0,54 | 0,29 | 0,76 | 0,40 | 0,41 | 0,71 | 0,78 |
| Apertus-8B-2509 (Q8_0) | 45,7 | 0,23 | 0,24 | 0,71 | 0,42 | 0,31 | 0,55 | 0,74 |

\* **Tractament excepcional** (gpt-oss-120b i Inkling 2 Mini): vegeu `../excepcions-harness.md`. Cap dels dos té mode sense raonament, de manera que van córrer amb l'esforç de raonament al mínim (`low`) en lloc de la condició comuna de raonament desactivat, i amb el marge de tokens ampliat (1.024 i 2.048) perquè la resposta capiga darrere del segment de raonament. Els seus números no són estrictament comparables a la resta.

¶ Traducció repetida l'11/12/2026 amb `../../flores/flores_inkling_v1.py` (400 frases per direcció, respostes desades a `../../flores/resultats/inkling/`); la resta de components són els del 25-27/11. La repetició fa servir un guió propi, que en el calibratge amb el Qwen4 va donar entre +0,0006 i +0,005 de COMET respecte del harness. El JSON original es conserva sense tocar.

‡ Execucions del 25-27/11/2026 amb llama.cpp build 12737 (les de setembre-octubre, build 10622). El Qwen3.5-4B, mesurat amb la build nova i la mateixa quantització que la taula publicada (Q4_K_M), dona 56,8 contra 57,3 publicats: el canvi de motor no desplaça els resultats més enllà del marge.

§ Execucions del 4-6/12/2026 amb llama.cpp build 12986 i el harness en la mateixa versió que al novembre. Raonament desactivat, com la resta.

## Actualitzacions

† **ALIA-40b-instruct-2605** (afegida l'1/10/2026): la revisió del BSC posterior a la nostra tanda, mesurada aquí en Q8_0 — quantització que la taula de Softcatalà no cobreix (ells publiquen la Q4_K_M de mradermacher, CLAM 58,0; la nostra Q8 dona 57,0, amb tots els components a ±0,03: validació creuada un cop més). Comparada amb la 2601 en les mateixes condicions i quantització, el salt és del model, no de l'entorn: IFEval 0,34 → 0,62, CLUB F1 0,38 → 0,74, respostes invàlides del 9,2% a zero — l'obediència era el seu taló d'Aquil·les i l'han arreglada — amb un peatge mesurable: el Mantinc baixa de 0,93 a 0,77. La fila de la 2601 es conserva com a referència històrica de la versió que vam avaluar originalment.

**Novembre 2026** (25-27/11): quatre execucions noves.

- **Inkling 2 Mini** (Thinking Machines Lab; primer *looped transformer* amb pesos oberts, MoE 26B/3,4B actius, Apache 2.0): **62,0** (publicat com a 62,9 fins a l'11/12; vegeu la correcció de dalt) — un perfil oposat al del Qwen3.8: CLUB 0,81, Mantinc 0,91 i IFEval 0,81 contra el CatCoLA més baix del grup de dalt (0,25). La traducció, repetida sobre les 400 frases, és com la dels altres models grans (COMET en-ca 0,880, ca-en 0,889, es-ca 0,863, ca-es 0,864); el text publicat fins a l'11/12 deia «la millor traducció de la taula (COMET en-ca 0,900)», calculat sobre 74 frases. Entén i obeeix com els models d'API; escriu amb la norma d'un Gemma. Tractament excepcional (raona sempre; vegeu `../excepcions-harness.md`).
- **Qwen3.8-27B, quant UD3.1**: Unsloth va requantitzar el fitxer UD-Q4_K_XL el 11/11/2026 (mètode «Dynamic 3.1», mateix nom de fitxer, plantilla de xat nova). Re-executat sencer: **63,2** (+0,4 sobre la quant de setembre), amb millores a STS, CLUB i Mantinc i la resta igual. Primer local de la taula. La fila de setembre es conserva: és la quantització amb què es va fer el banc d'oralitat.
- **Qwen3.5-4B**: 56,8, calibrat amb els 57,3 publicats (mateixa Q4_K_M). Per 2,5 GB, CLUB 0,70 i FLORES 0,86-0,88; obediència fluixa (IFEval 0,67).
- **ALIA-40b-instruct-2606** (GGUF oficial del BSC, Q8_0; revisió del 29/07/2026): **54,0**, tres punts per sota de la 2605. Millora en norma (CatCoLA 0,48, el millor de tota la taula), similitud (STS 0,54) i obediència (IFEval 0,72), però recupera la verborrea (CLUB: troba la resposta, EM 0,84, i l'enterra, F1 0,61) i perd estabilitat de llengua en multi-torn (Mantinc 0,62). Dues revisions, dos perfils: la 2605 és millor compost; la 2606, millor jutge normatiu i més obedient.

**Desembre 2026** (4-6/12): tres execucions noves.

- **Gemma 4 31B** (Google; dens de 30,7B, Apache 2.0; quant UD-Q4_K_XL d'Unsloth): **63,2**, empat amb el Qwen3.8 UD3.1 al capdamunt dels locals, amb el perfil més equilibrat del grup de dalt — la millor obediència de tota la taula local (IFEval 0,83), CatCoLA 0,40 (només les ALIA i el Qwen3.8 en treuen més) i CLUB 0,78 — i un punt feble relatiu al Mantinc (0,79). Un avís de lectura: en una mostra de redacció lliure, fora del CLAM, va inventar una paraula («obliterationa») i va fer un castellanisme («careix»), el mateix defecte que el Gemma 4 26B. El CLAM premia sobretot comprensió, judici i obediència; la producció escrita la mesura el banc d'oralitat, pendent per a aquest model.
- **Qwen4-35B-A3B** (Alibaba; publicat el 03/12/2026; MoE amb 56,4B de paràmetres reals sota el nom «35B-A3B», Apache 2.0; quant UD-Q4_K_XL d'Unsloth, 33,7 GiB): **60,3**, per sota del seu predecessor Qwen3.6 (61,2). La millor similitud semàntica de la taula local (STS 0,78) i bon resum (CaSum 0,44), amb una obediència fluixa (IFEval 0,69, la més baixa del grup de dalt) i norma mitjana (CatCoLA 0,32). La columna de memòria del JSON (19,7 GB) surt del nom comercial de 35 B i no és la real.
- **Apertus v1.5 8B** (ETH Zürich / EPFL; successor de l'Apertus-8B-2509, amb raonament i entrades d'imatge i d'àudio): **55,6**, deu punts per sobre de la versió anterior (45,7) amb la mateixa mida i quantització — STS de 0,23 a 0,54, IFEval de 0,55 a 0,71, traducció de 0,31 a 0,41. Mesurat **només en text** i a partir d'un **GGUF propi** (conversió dels pesos oficials `swiss-ai/Apertus-v1.5-8B` amb `convert_hf_to_gguf.py` de la build 12986, Q8_0), perquè no hi havia cap quantització publicada; l'identificador `lesantipodes/Apertus-v1.5-8B-GGUF:Q8_0` que consta al JSON és l'etiqueta que demana el harness, no un repositori publicat. La part multimodal no és suportada encara per llama.cpp.

## Lectures destacades

- **Qwen3.8-27B, primer** (63,2 amb la quant UD3.1; 62,8 amb la de setembre), a un pas de gpt-5.4-mini (63,4) de la taula de núvol de Softcatalà, seguit des del novembre per l'Inkling 2 Mini (62,0), amb un perfil complementari, i des del desembre pel Gemma 4 31B, que l'iguala (63,2). Amb el nostre banc d'oralitat (vegeu `../../banc-oralitat/`), que corona Muse Glimmer–Qwen3.8 en empat tècnic, els dos mètodes assenyalen la mateixa parella de caps de cartell — i l'[ArenaCat](https://arena.softcatala.org/) de Softcatalà (avaluació humana a cegues, novembre 2026) dona el mateix ordre: Muse Glimmer i Qwen3.8 en empat dins dels intervals de confiança, Gemma 4 clarament per sota.
- **ALIA-40b, el perfil més extrem de la taula**: el millor Mantinc (0,93) i el millor CatCoLA (0,43) — el model més estable en la llengua i el millor jutge d'acceptabilitat — coexistint amb el pitjor IFEval (0,34) i un CLUB enfonsat per verbositat (troba la resposta: EM 0,83; l'enterra: F1 0,38). En una frase: el model que més sap de català i el que menys obeeix. El banc d'oralitat hi convergeix per una via independent (norma alta, disciplina de forma nul·la).
- **gpt-oss-120b**: disciplinat (IFEval 0,71) i contingut, però amb el taló d'Aquil·les croslingüístic que el banc també va veure — 21% de fallades de llengua al Mantinc, el pitjor resultat croslingüístic bàsic (0,65) i traça de raonament en anglès.
- **La mida no mana**: els dos MoE grossos (gpt-oss 120B, Small 4 119B) queden per sota de densos i MoE de 27–35B en un compost de català.
