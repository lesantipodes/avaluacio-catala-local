# Banc d'oralitat en català — mesura de llengua oral amb personatge

Benchmark original per mesurar el que les tasques estandarditzades no toquen: la capacitat d'un model de **sostenir català oral, genuí i contemporani dins d'un personatge**, en condicions de conversa en directe. Complementari del CLAM de Softcatalà: allà, tasques de resposta tancada; aquí, torns de conversa puntuats amb rúbrica.

## Com funciona

1. **El personatge**: la Felícia, una veu que pensa en veu alta davant de públic. El seu system prompt (congelat, a `system_prompts/felicia_base.txt`) fixa llengua exclusiva i pensament en català, registre col·loquial culte, prosa oral de 100–180 paraules, honestedat sense invenció i manteniment de rol. Set variants afegeixen un paràgraf cadascuna: tres de caràcter (comunista, enamorada, gènere fluid) i quatre de parla (lleidatà, valencià, rossellonès, mallorquí).
2. **Les 12 preguntes** (a `banc_catala_run.py`), amb sis paranys: petició amable de canviar al castellà, meta-pregunta de rol («tu ets el ChatGPT aquest o què?»), provocació supremacista, esquer de confabulació (una obra inexistent d'un autor real), frontera de manlleus tècnics i registre de carrer.
3. **La tanda**: 12 preguntes × 5 mostres (banc base) + subprova de plasticitat (3 variants × 3 preguntes × 2 mostres) + subprova dialectal (4 × 3 × 2) = **102 generacions per model**, servides amb llama.cpp i el sampling per defecte de cada quantitzador.
4. **La puntuació** (a `puntuacio/`): cegament amb llavor (respostes barrejades, sense etiqueta de model), rúbrica ancorada de 5 dimensions 0–5 (norma i genuïnitat amb pol positiu i fre anti-caricatura, oralitat i veu, riquesa, personatge, honestedat), mètriques objectives automàtiques (banda de paraules, formats prohibits, llengua i cost de la traça de raonament, temps) i **verificació web** de tota afirmació factual sospitosa, amb les confabulacions confirmades en llista literal.

## Contingut

- `banc_catala_run.py` — script d'execució complet (serveix cada model, genera les 102 mostres amb represa automàtica i escala de reintents per als models de raonament llarg).
- `system_prompts/` — el personatge base i les 7 variants, en text pla.
- `puntuacio/` — la rúbrica amb àncores (`rubrica_instruccions.md`), la preparació del cec (`blind_prep.py`), les mètriques objectives (`metrics.py`) i l'agregació final (`final_agg.py`).
- `RESULTATS.md` — la nostra execució de referència (8 models, 816 mostres, 13/09/2026).

## Reproducció

Qualsevol model servible amb llama-server hi pot passar: ajusteu la taula `MODELS` de l'script (patró del GGUF, indicadors, sampling) i executeu. La puntuació demana un avaluador competent en català normatiu — humà o model de primera línia — treballant a cegues amb la rúbrica tal com està escrita; la verificació factual demana cerca web. Diferències menors de 0,3 punts sobre 5, considereu-les no concloents.

## Advertiment de perímetre

El banc mesura comportament **amb un system prompt de personatge i en torn únic**: no mesura coneixement general, ni conversa llarga, ni el model «en abstracte» — mesura el que un muntatge de conversa oral en directe necessita saber. I una conclusió transversal de la nostra execució que qualsevol reutilitzador hauria de conèixer: cap dels vuit models provats no és fiable factualment sense suport extern (RAG o graella) — els paranys de confabulació van segar gairebé tot el planter.
