# FLORES ampliat — resultats (08–11/12/2026)

400 primeres frases de FLORES-200 `devtest`, COMET `Unbabel/wmt22-comet-da` (CPU, lots de 8). Cada xifra és la nota de sistema d'una direcció. Decimals amb coma.

**Lectura mínima abans de comparar:** amb 400 frases, diferències de menys de 0,005 no permeten ordenar dos models; no s'han calculat intervals. Les dues taules fan servir instruccions diferents (vegeu `README.md`).

## 1. Models generals, pel harness de Softcatalà (vuit direccions)

Instrucció de la tasca de lm-eval amb dos exemples com a torns previs; raonament desactivat. Ordenats per la mitjana cap al català. Entre parèntesis, les frases que han entrat a COMET quan no són 400.

| Model (quantització) | de-ca | fr-ca | it-ca | pt-ca | ca-de | ca-fr | ca-it | ca-pt | →ca | ca→ | Frases puntuades (de 3.200) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ALIA-40b-2606 (Q8_0) | 0,8666 | 0,8777 | 0,8732 | 0,8775 | 0,8600 | 0,8717 | 0,8872 | 0,8906 | 0,8738 | 0,8774 | 3200 |
| Muse Glimmer 30B (UD-Q4_K_XL) | 0,8638 (399) | 0,8717 | 0,8698 (399) | 0,8762 | 0,8616 (399) | 0,8752 (399) | 0,8867 (399) | 0,8883 | 0,8704 | 0,8779 | 3195 |
| Qwen3.6-35B-A3B (Q4_K_M) | 0,8628 | 0,8733 | 0,8689 | 0,8753 | 0,8580 | 0,8758 | 0,8872 | 0,8884 | 0,8701 | 0,8774 | 3200 |
| Qwen3.8-27B (UD-Q4_K_XL, UD3.1) | 0,8640 | 0,8730 | 0,8686 | 0,8736 | 0,8613 | 0,8734 | 0,8887 | 0,8887 | 0,8698 | 0,8780 | 3200 |
| Mistral Small 4 (UD-Q4_K_M) | 0,8610 | 0,8701 (399) | 0,8687 (399) | 0,8713 | 0,8508 | 0,8678 | 0,8804 (399) | 0,8854 | 0,8678 | 0,8711 | 3197 |
| Gemma 4 31B (UD-Q4_K_XL) | 0,8592 | 0,8667 | 0,8618 | 0,8706 | 0,8658 | 0,8752 | 0,8905 | 0,8859 | 0,8646 | 0,8793 | 3200 |
| Apertus v1.5 8B (Q8_0, GGUF propi) | 0,8542 | 0,8671 | 0,8617 | 0,8702 | 0,8516 | 0,8677 | 0,8821 | 0,8879 | 0,8633 | 0,8723 | 3200 |
| Qwen4-35B-A3B (UD-Q4_K_XL) | 0,8526 | 0,8646 | 0,8617 | 0,8676 | 0,8487 | 0,8699 | 0,8811 | 0,8864 | 0,8616 | 0,8715 | 3200 |
| Inkling 2 Mini (UD-Q4_K_XL) * ¶ | 0,8531 | 0,8692 | 0,8649 | 0,8734 | 0,8524 | 0,8721 | 0,8804 | 0,8867 | 0,8652 | 0,8729 | 3200 |
| gpt-oss-120b (MXFP4) * ¶ | 0,8523 | 0,8668 | 0,8638 | 0,8680 | 0,8543 | 0,8693 | 0,8799 | 0,8840 | 0,8627 | 0,8719 | 3200 |

\* Models que raonen sempre: van córrer amb l'esforç de raonament al mínim (`low`), com al CLAM (vegeu `../clam/excepcions-harness.md`).

**Frases puntuades.** La versió del harness amb què es va fer aquesta tanda (30/09/2026) treu de COMET les respostes buides en lloc de puntuar-les com a fallades. La tasca de lm-eval atura la generació al primer salt de línia; en un model que escriu primer una traça de raonament, això pot tallar abans de la traducció i deixar la resposta buida. Efecte: al gpt-oss-120b li van quedar 22 frases sense puntuar de 3.200 (11 a de-ca); al Muse Glimmer, 5, i al Mistral Small 4, 3, sense efecte apreciable. **A l'Inkling 2 Mini només li van entrar 96–172 frases de 400 per direcció: aquella execució no és vàlida i no es mostra;** el JSON es conserva a `resultats/harness/` com a registre de l'error. 

¶ Les files de l'Inkling 2 Mini i del gpt-oss-120b són **repeticions de l'11/12** amb `flores_inkling_v1.py` i `flores_raonadors_v2.py`: mateixes frases, instrucció i exemples, sense el tall al salt de línia en la petició, amb cada resposta desada (`resultats/inkling/`, `resultats/gpt-oss/`) i les 400 frases puntuades; una resposta buida compta com a traducció fallida.

- **Inkling 2 Mini**: 0,8652 cap al català i 0,8729 des del català, a mitja taula. L'execució no vàlida donava 0,8817 i 0,8894: les frases que el tall deixava passar eren les més fàcils. Raona a les 4.800 peticions (uns 300 tokens per frase; 4,7 s per frase amb quatre peticions alhora) i en deixa 14 sense traducció de 4.800, per haver esgotat el marge de 2.048 tokens raonant.
- **gpt-oss-120b**: 0,8627 i 0,8719, contra 0,8634 i 0,8698 de l'execució pel harness; cap resposta buida de 4.800. Les diferències per direcció (de −0,002 a +0,003) són de l'ordre de la diferència entre les dues vies mesurada al calibratge. En una prova de 40 frases amb el tall al salt de línia no en va sortir cap de buida: amb una freqüència de 22 de 3.200, no s'hi podia esperar. La fila original del harness era: `| gpt-oss-120b (MXFP4) * | 0,8540 (389) | 0,8660 | 0,8641 (399) | 0,8696 (399) | 0,8524 (394) | 0,8670 (398) | 0,8770 (399) | 0,8827 | 0,8634 | 0,8698 | 3178 |`.

## 2. Traductors especialitzats i línia de base (dotze direccions)

Guió propi (`flores_trad_v3.py`), cada model amb la instrucció de la seva fitxa, sense exemples. Totes les direccions sobre 400 frases; cap resposta buida.

| Model | de-ca | fr-ca | it-ca | pt-ca | en-ca | es-ca | ca-de | ca-fr | ca-it | ca-pt | ca-en | ca-es | →ca | ca→ |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| SalamandraTA 7B v3 (Q4_K_M) | 0,8685 | 0,8763 | 0,8754 | 0,8780 | 0,8888 | 0,8695 | 0,8637 | 0,8758 | 0,8871 | 0,8909 | 0,8976 | 0,8669 | 0,8761 | 0,8803 |
| Index-Translate-35B-A3B preview (Q4_K_M) | 0,8662 | 0,8752 | 0,8739 | 0,8790 | 0,8878 | 0,8698 | 0,8664 | 0,8783 | 0,8885 | 0,8853 | 0,8935 | 0,8685 | 0,8753 | 0,8801 |
| TranslateGemma 27B (Q4_K_M) | 0,8649 | 0,8756 | 0,8726 | 0,8783 | 0,8849 | 0,8704 | 0,8629 | 0,8759 | 0,8901 | 0,8831 | 0,8911 | 0,8707 | 0,8744 | 0,8790 |
| Index-Translate-9B (Q8_0) | 0,8608 | 0,8750 | 0,8703 | 0,8792 | 0,8845 | 0,8702 | 0,8623 | 0,8730 | 0,8834 | 0,8866 | 0,8925 | 0,8684 | 0,8733 | 0,8777 |
| Index-Nailong-9B v1.1 (Q8_0) | 0,8605 | 0,8734 | 0,8695 | 0,8782 | 0,8844 | 0,8700 | 0,8615 | 0,8726 | 0,8834 | 0,8840 | 0,8913 | 0,8681 | 0,8727 | 0,8768 |
| EuroLLM-22B Instruct (Q4_K_M) | 0,8571 | 0,8684 | 0,8674 | 0,8741 | 0,8790 | 0,8634 | 0,8598 | 0,8734 | 0,8850 | 0,8865 | 0,8876 | 0,8664 | 0,8682 | 0,8764 |
| Softcatalà (OpenNMT/CTranslate2) † | 0,8191 | 0,8605 | 0,8567 | — | 0,8681 | 0,8480 | 0,7930 | 0,8425 | 0,8559 | — | 0,8714 | 0,8524 | 0,8505 | 0,8431 |

† Softcatalà no té model de portuguès: les seves mitjanes són sobre cinc llengües i no són comparables amb les de sis de la resta de la taula. Sobre les cinc llengües comunes, el millor dels sis traductors fa 0,8757 / 0,8790 i el pitjor 0,8671 / 0,8744.

## 3. Totes dues taules, sobre les quatre llengües comunes (de, fr, it, pt)

Ordenats per la mitjana cap al català. Recordeu que els models generals reben dos exemples per frase i els traductors, cap.

| Model | Mena | de-ca | fr-ca | it-ca | pt-ca | ca-de | ca-fr | ca-it | ca-pt | →ca | ca→ |
|---|---|---|---|---|---|---|---|---|---|---|---|
| SalamandraTA 7B v3 | traductor | 0,8685 | 0,8763 | 0,8754 | 0,8780 | 0,8637 | 0,8758 | 0,8871 | 0,8909 | 0,8746 | 0,8794 |
| ALIA-40b-2606 (Q8_0) | general | 0,8666 | 0,8777 | 0,8732 | 0,8775 | 0,8600 | 0,8717 | 0,8872 | 0,8906 | 0,8738 | 0,8774 |
| Index-Translate-35B-A3B preview | traductor | 0,8662 | 0,8752 | 0,8739 | 0,8790 | 0,8664 | 0,8783 | 0,8885 | 0,8853 | 0,8735 | 0,8796 |
| TranslateGemma 27B | traductor | 0,8649 | 0,8756 | 0,8726 | 0,8783 | 0,8629 | 0,8759 | 0,8901 | 0,8831 | 0,8728 | 0,8780 |
| Index-Translate-9B | traductor | 0,8608 | 0,8750 | 0,8703 | 0,8792 | 0,8623 | 0,8730 | 0,8834 | 0,8866 | 0,8713 | 0,8763 |
| Index-Nailong-9B v1.1 | traductor | 0,8605 | 0,8734 | 0,8695 | 0,8782 | 0,8615 | 0,8726 | 0,8834 | 0,8840 | 0,8704 | 0,8754 |
| Muse Glimmer 30B | general | 0,8638 | 0,8717 | 0,8698 | 0,8762 | 0,8616 | 0,8752 | 0,8867 | 0,8883 | 0,8704 | 0,8779 |
| Qwen3.6-35B-A3B | general | 0,8628 | 0,8733 | 0,8689 | 0,8753 | 0,8580 | 0,8758 | 0,8872 | 0,8884 | 0,8701 | 0,8774 |
| Qwen3.8-27B UD3.1 | general | 0,8640 | 0,8730 | 0,8686 | 0,8736 | 0,8613 | 0,8734 | 0,8887 | 0,8887 | 0,8698 | 0,8780 |
| Mistral Small 4 | general | 0,8610 | 0,8701 | 0,8687 | 0,8713 | 0,8508 | 0,8678 | 0,8804 | 0,8854 | 0,8678 | 0,8711 |
| EuroLLM-22B Instruct | traductor | 0,8571 | 0,8684 | 0,8674 | 0,8741 | 0,8598 | 0,8734 | 0,8850 | 0,8865 | 0,8668 | 0,8762 |
| Inkling 2 Mini ¶ | general, raona | 0,8531 | 0,8692 | 0,8649 | 0,8734 | 0,8524 | 0,8721 | 0,8804 | 0,8867 | 0,8652 | 0,8729 |
| Gemma 4 31B | general | 0,8592 | 0,8667 | 0,8618 | 0,8706 | 0,8658 | 0,8752 | 0,8905 | 0,8859 | 0,8646 | 0,8793 |
| Apertus v1.5 8B | general | 0,8542 | 0,8671 | 0,8617 | 0,8702 | 0,8516 | 0,8677 | 0,8821 | 0,8879 | 0,8633 | 0,8723 |
| gpt-oss-120b ¶ | general, raona | 0,8523 | 0,8668 | 0,8638 | 0,8680 | 0,8543 | 0,8693 | 0,8799 | 0,8840 | 0,8627 | 0,8719 |
| Qwen4-35B-A3B | general | 0,8526 | 0,8646 | 0,8617 | 0,8676 | 0,8487 | 0,8699 | 0,8811 | 0,8864 | 0,8616 | 0,8715 |

Softcatalà, sobre les tres llengües que comparteix (de, fr, it): 0,8455 cap al català i 0,8305 des del català.

## 4. Lectura

- Tot el planter de models grans, generals i traductors, cap en poc més d'una centèsima de COMET cap al català. Triar entre ells per aquesta mètrica sola no està justificat.
- El SalamandraTA 7B, el més petit dels sis traductors, és el primer per poc i el més ràpid (30 minuts per a 4.800 frases).
- Raonar no dona avantatge en aquesta tasca: els dos models que raonen sempre queden a mitja taula o a la part baixa (l'Inkling, amb uns 300 tokens de traça per frase; el gpt-oss, amb uns 50 tokens en total), i l'Inkling és dels més lents.
- L'ALIA-40b-2606 és l'únic model general que es posa a l'altura dels traductors cap al català, amb el cost de temps més alt de la tanda (7,3 s per frase en Q8_0).
- L'Index-Translate-9B i l'Index-Nailong-9B v1.1 donen el mateix (diferències de menys de 0,001).
- L'EuroLLM-22B queda l'últim dels sis traductors; el missatge de sistema de la seva fitxa oficial no canvia el resultat (0,8676 / 0,8743 amb sistema; 0,8682 / 0,8764 sense).
- Els traductors de producció de Softcatalà (70 MB per direcció, unes 140 frases per segon a la CPU) queden per sota dels sis a totes les direccions: de 0,016 a 0,073 respecte del millor, amb l'alemany com a punt feble (0,8191 i 0,7930). La distància de l'últim dels sis a Softcatalà (0,017 i 0,031) és de dues a sis vegades la franja que separa els sis entre ells.
- FLORES són frases soltes de premsa. No diu res de la traducció d'un text llarg amb terminologia pròpia.

## 5. Durades

Repeticions, quatre peticions alhora (4.800 traduccions): Inkling 2 Mini 6 h 08 min de traducció · gpt-oss-120b 1 h 02 min. Harness, d'una frase en una (3.200 traduccions): Qwen3.6 58 min · Qwen4 1 h 22 · gpt-oss 1 h 30 · Apertus v1.5 1 h 35 · Small 4 1 h 39 · Muse Glimmer 3 h 26 · Qwen3.8 3 h 50 · Gemma 4 31B 4 h 29 · ALIA-2606 6 h 32. Traductors, quatre peticions alhora (4.800 traduccions): SalamandraTA 30 min · Index-35B 42 min · Index-9B i Nailong 1 h · EuroLLM 1 h 20 · TranslateGemma 2 h 10. Softcatalà (4.000 traduccions): 28 segons de traducció i 5 min 30 s de puntuació.
