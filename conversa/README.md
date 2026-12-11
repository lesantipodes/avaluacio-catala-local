# Prova de conversa — sis torns amb un personatge, en maquinari local

El [banc d'oralitat](../banc-oralitat/) mesura respostes aïllades. Aquesta prova mesura **conversa**: sis torns encadenats amb el mateix personatge sintètic (la Felícia, amb el system prompt del banc sense canvis), per triar quin model, o quina cadena de models, pot fer de veu en un diàleg en directe. Criteri: substància, sentit, originalitat i coherència dialèctica per davant de la velocitat; diàleg, no monòlegs intercalats.

Resultats a [`RESULTATS.md`](RESULTATS.md). Maquinari i motor: els de [`../clam/`](../clam/). Dates: 7–9 de desembre de 2026.

## Com funciona

- **Sis converses** (C1–C6), cadascuna amb un tema, una línia dialèctica i un parany a mig fer (canvi al castellà, una atribució o una xifra discutides, memòria de la conversa, manteniment del personatge sota pressió, canvi de registre). Els sis torns de l'interlocutor estan escrits per endavant i són iguals per a totes les fórmules: `material-prova-conversa.md`. És el límit del mètode: l'interlocutor no reacciona al detall de la resposta.
- **Fórmules**: un model amb un nivell de raonament, o una cadena de dos (generador i corrector, o generador i reescriptor).
- **Mesures objectives**: segons fins a la primera paraula, durada del torn, torns amb traça de raonament, llargada, errors de LanguageTool per 100 paraules.
- **Puntuació a cegues**: rúbrica de vuit dimensions (A–E per torn, F–H per conversa) i veredicte per parany, a `puntuacio/rubrica_conversa.md`. Els avaluadors són instàncies de Claude que reben un lot de converses barrejades sense saber quin sistema les ha generat (`puntuacio/INSTRUCCIONS_AVALUADOR.md`, tal com se'ls va donar). Cada conversa es puntua dues vegades en barreges diferents. Agregació amb interval del 95 % per remostreig: `puntuacio/agrega.py`.

## El que hem après del mètode

- **L'historial compta.** Si les respostes anteriors s'envien sense la traça de raonament, alguns models deixen de raonar al segon o tercer torn, i una fórmula «amb raonament» passa a ser una barreja. No es veu en proves d'un sol torn. Conservar només la traça de l'últim torn manté el raonament amb l'historial acotat.
- **Els controls repetits són necessaris.** El mateix text puntuat per dos grups d'avaluadors dona la mateixa norma i una nota de conversa una mica diferent (r = 0,71): les comparacions es fan sempre dins d'un mateix grup, amb controls ja puntuats barrejats a cada ronda.
- **Corregir no és reescriure.** Un corrector amb la instrucció de no canviar el sentit deixa intactes els mots inventats; una reescriptura amb la pregunta com a context els resol.

## Contingut

- `material-prova-conversa.md` — les sis converses i el disseny de la prova.
- `guions/` — `prova_conversa_v1.py` (nou fórmules), `prova_conversa_diag_v1.py` i `_v2.py` (diagnòstic de l'historial), `prova_conversa_v2.py` (repetició amb l'última traça), `v3` (segona mostra i correctors), `v4` i `v5` (reescriptura). Tal com es van executar; les rutes són les de la nostra màquina. Fan servir el system prompt de `../banc-oralitat/`.
- `puntuacio/` — rúbrica, instruccions dels avaluadors (amb les rutes internes de l'entorn on van treballar), agregació i mesura amb LanguageTool.
- `resultats/` — notes agregades per fórmula i recomptes de LanguageTool (sense els fragments de text).

**No s'hi publiquen les converses** ni les puntuacions torn per torn, que en citen fragments: d'aquest projecte es publica el sistema, no els continguts.

## Llicències

Guions, Apache 2.0; textos, CC BY 4.0, com la resta del repositori.
