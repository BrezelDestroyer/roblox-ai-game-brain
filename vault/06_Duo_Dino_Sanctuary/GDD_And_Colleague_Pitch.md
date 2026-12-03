---
title: DUO DINO SANCTUARY — Kollegen-Pitch & Game Overview
type: gdd
tags: [duo-dino-sanctuary, pitch, gdd, roblox, cozy, 2-player]
created: 2026-12-03
status: active
---

# DUO DINO SANCTUARY — Zusammenfassung & Konzept

Verwandte Notizen: [[00_Home]], [[Idea_5_Cozy_Prehistoric_Duo_Farm]], [[Art_Direction_And_Blender_QC]], [[Architecture_Decisions]]

---

## Kurz-Pitch (Copy-Paste für Kollegen / Discord / WhatsApp)

> **Projekt: DUO DINO SANCTUARY (Roblox)**
>
> **Worum geht’s?**
> Ein entspanntes, süchtig machendes **2-Spieler Cozy-Urzeit-Farmspiel** (auch solo spielbar), das den riesigen Erfolg von *Grow a Garden*, *Prehistoric Farm* und *2-Player Co-op*-Spielen kombiniert:
>
> - **Geteilte Duo-Insel**: Du startest auf deiner eigenen kleinen Urzeit-Insel — und kannst dich jederzeit mit deinem Kumpel/Partner verknüpfen. Eure beiden Inseln verbinden sich dann über eine gemeinsame Holzbrücke zu einem großen Tal!
> - **Urzeit-Pflanzen & Baby-Dinos**: Du baust leuchtende Urzeit-Früchte an, brütest winzige, tollpatschige **Baby-Dinos** aus (z. B. Mini-T-Rex mit Gießkanne, Kristall-Triceratops, Wolken-Brachiosaurus) und lässt sie dir auf der Farm helfen.
> - **Offline-Wachstum**: Pflanzen und Dino-Eier wachsen auch weiter, wenn ihr offline seid → perfekter Grund, jeden Tag kurz reinzuschauen.
> - **Wetter-Mutationen (Live-Events)**: Alle ~15–20 Minuten ändert sich das Wetter (*Meteor-Schauer*, *Bernstein-Regen*, *Nordlicht-Eiszeit*). Dadurch bekommen Pflanzen & Dinos extrem seltene Mutationen (*Amber-Glazed*, *Starlight*, *Giant*), die man sammeln, ausstellen und sicher traden kann.
> - **Co-op-Quests & Deko**: Tägliche Duo-Aufgaben, die man nur zu zweit schafft, plus freischaltbare Deko (Baumhäuser, Teiche, Zäune) und ein kompletter Dino-Dex.
>
> **Warum gerade dieses Spiel?**
> - Kombiniert 3 bewiesene Millionen-Trends auf TikTok (*2-Player Co-op* 10M+ Views, *Prehistoric Farm* 9,7M Views, *Grow a Garden* Cozy-Loop).
> - Perfekt für den Roblox-Algorithmus 2026 (starke Langzeit-Retention durch Offline-Wachstum & Duo-Bindung statt billigem Einmal-Hype).
> - Faire Monetarisierung (49–199 Robux Sweet Spot: Dino-Helfer, Deko-Sets, Server-Wetter-Totem für den ganzen Server — kein Pay-to-Win).
>
> **Unser Produktionsplan:**
> 1. **Erst 3D-Assets in Blender (eins nach dem anderen + strenge Qualitätskontrolle)** für einen unverwechselbaren, sauberen Look.
> 2. **Dann sauberer Rojo + `--!strict` Luau-Code** (ProfileStore gegen Datenverlust/Duping, reaktive UI, Server-Authority).
> 3. **Ab Prototyp #1 TikTok-Devlogs („Tag 1…“) + Discord-Community** aufbauen.

---

## Core Gameplay Loop
1. **Pflanzen & Ernten**: Urzeit-Samen kaufen → auf Stud-Beeten anpflanzen → gießen / offline wachsen lassen → ernten & verkaufen.
2. **Brüten & Aufziehen**: Dino-Eier ins Nest legen → durch Pflege + Wetter-Events schlüpfen lassen → Baby-Dinos laufen über die Insel, gießen Beete oder suchen Fossilien.
3. **Mutationen jagen**: Bei seltenem Wetter (*Meteor-Schauer*, *Bernstein-Regen*, *Eiszeit*) verwandeln sich reife Früchte und schlüpfende Eier in seltene Varianten (Server-Broadcast bei Mythic!).
4. **Duo-Synergie**: Über die gemeinsame Brücke helfen sich 2 Spieler gegenseitig beim Gießen, schalten Duo-Bonus-Multiplikatoren frei und erledigen tägliche Partner-Quests.
