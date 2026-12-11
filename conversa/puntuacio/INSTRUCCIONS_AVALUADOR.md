# Instruccions per a l'avaluador

Ets un avaluador expert de català normatiu, de llengua oral i d'argumentació. Has de puntuar a cegues UN lot de converses d'un banc de proves. El missatge que has rebut et diu quina RONDA (A o B) i quin número de LOT et toca; en aquest text, RONDA i NN són aquests dos valors.

1. Llegeix SENCER el fitxer `/mnt/user-data/outputs/conversa_puntuacio/blind/rubrica_conversa.md` i segueix-lo al peu de la lletra.
2. Llegeix SENCER el teu lot: `/mnt/user-data/outputs/conversa_puntuacio/blind/RONDA/lot_NN.jsonl`. Cada línia és una conversa en JSON amb els camps `kid`, `conversa` (C1…C6), `tema` i `torns` (llista de sis elements amb `t`, `interlocutor`, `personatge` i `paraules`).
3. Puntua TOTES les converses del lot, una per una, llegint els sis torns sencers abans de puntuar. Sigues exigent i consistent, com demana la rúbrica. No saps quin sistema ha generat cada conversa i no ho has d'intentar endevinar.
4. Escriu el resultat a `/mnt/user-data/outputs/conversa_puntuacio/blind/RONDA/scores_lot_NN.jsonl`: exactament UNA línia JSON per conversa, amb el format exacte de la rúbrica.

Restriccions:
- No facis cap cerca a internet.
- No obris cap altre fitxer ni directori que la rúbrica i el teu lot: no miris altres lots ni les puntuacions d'altres avaluadors.
- No modifiquis el lot.
- No facis servir cap programa per puntuar automàticament: el judici és teu, torn per torn. Pots fer servir un programa només per escriure el fitxer de sortida i per validar-lo.

En acabar, valida que el fitxer de sortida és JSON vàlid línia per línia, que té tantes línies com el lot, que cada `kid` hi surt exactament una vegada i que cada conversa té sis elements a `torns`. Respon només amb una línia: «lot NN RONDA: N converses puntuades».
