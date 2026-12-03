---
title: Idee 3 — CURFEW TOWN (#inthistown Regel-Horror Survival)
type: game-idea
tags: [game-idea, inthistown, horror, rules, social-survival, unique-niche]
created: 2026-12-03
status: concept
---

# Idee 3: CURFEW TOWN (`#inthistown` Regel-Horror als Co-op Survival)

**Trend-Basis**: Auf TikTok explodiert der **`#inthistown` / `#intown`**-Trend (unheimliche, regelbasierte Kleinstädte als Roblox-Storytimes — siehe [[Live_TikTok_Scan_2026-12-03]]) sowie ***99 Nights in the Forest*** / ***Survive Alaska*** und ***Crime Scene Investigation*** (3,1M Views).
**Riesige Marktlücke**: Millionen schauen `#inthistown`-Roblox-Videos — aber es gibt kaum ein richtig poliertes Multiplayer-Spiel, das dieses Konzept als dynamischen Co-op-Survival-Loop umsetzt!

Verwandte Notizen: [[MOC_Game_Ideas]], [[Live_TikTok_Scan_2026-12-03]], [[TikTok_Dev_Marketing_Playbook]]

---

## Core Loop (7 Nächte überleben — jede Nacht kommt 1 neue Regel dazu!)
Eine Gruppe aus **4–8 Spielern** strandet in einer nebligen Kleinstadt. Jeden Abend um 20:00 Uhr heult die Sirene und das **Stadt-Regelbuch** bekommt **eine neue, zufällige Regel** aus einem Pool von 40+ Regeln:

### Beispiel-Regeln (perfekt für Panik & Comedy!)
- **Regel #1**: *„Wenn die Straßenlaternen rot blinken, sieh NIEMALS nach oben.“*
- **Regel #2**: *„Klopft jemand 3× an deine Tür, öffne. Klopft jemand 4×, mach das Licht aus und versteck dich.“*
- **Regel #3**: *„Nimm keine Gegenstände von einem Spieler an, dessen Schatten fehlt.“* (1 zufälliger Doppelgänger/Mimic!)
- **Regel #4**: *„Zwischen 02:00 und 02:30 darf niemand das Wort ‚Hilfe‘ sagen oder sprinten.“*
- **Regel #5**: *„Wenn der Eiswagen vorbeifährt, musst du innerhalb von 5 Sekunden in ein Haus.“*

### Tages- & Nacht-Rhythmus
- **Tag (90 Sekunden)**: Vorräte in der Stadt sammeln (Batterien, Bretter, Funkgeräte, Hinweise auf versteckte Regeln), Häuser verbarrikadieren, mit anderen Spielern handeln oder prüfen, ob jemand infiziert ist.
- **Nacht (2–3 Minuten)**: Alle bisherigen Regeln gelten **gleichzeitig**! Wer eine Regel bricht, triggert ein einzigartiges Stadt-Wesen, das genau diesen Regelbrecher jagt — während die Freunde im Voice-Chat versuchen, sich an alle 5 aktiven Regeln gleichzeitig zu erinnern!

---

## Eingebauter TikTok-Faktor (10/10!)
- **Direktes Riding auf `#inthistown`**: Jedes Video kann mit dem exakten viralen Hook starten:
  *„In dieser Roblox-Stadt gibt es 5 Regeln. Mein Freund hat Regel #3 nach 10 Sekunden gebrochen…“*
- **Community-Input = Endloser Content**: *„Kommentiert die nächste Regel für Curfew Town — der Top-Kommentar wird morgen eingebaut!“*
- **Gegen-Positioning**: *„Gelangweilt von 99 Nights? Überlebe 7 Nächte in einer Stadt mit unmöglichen Regeln.“*

## Retention & Monetarisierung
- **D7/D28-Retention**: Wöchentlich 3–5 neue Community-Regeln + neue Stadt-Bezirke (Krankenhaus, Diner, Schule) + Geheim-Enden (Hinweise sammeln wie bei *Crime Scene Investigation*, um aus der Stadt zu entkommen!).
- **Monetarisierung**:
  - 49–149 Robux: Starter-Klassen (Detektiv, Elektriker, Sanitäter — unterschiedliche Utility, kein Pay-to-Win), Funkgeräte-/Taschenlampen-Skins, „Regel-Veto“-Vote-Token (Dev Product), Chaos-Modus für Private Server (startet mit 4 Regeln gleichzeitig!).

## Technischer Stack (Sauber & Modular für AI-Coding!)
- **Regel-Engine als Daten-getriebene Module**: Jede Regel ist ein eigenes kleines `ModuleScript` mit `OnNightStart()`, `CheckViolation(player)`, `TriggerEntity(player)` — ideal für AI-Agents, um jede Woche fehlerfrei 5 neue Regeln hinzuzufügen!
- **Rojo + ProfileStore + Trove + Blink**.

Zurück zu [[MOC_Game_Ideas]] | [[00_Home]].
