# Alchemy RPG: Dungeon Crawler Carl setup (notes for AI)

Context: Paul has a Dungeon Crawler Carl (DCC) game loaded in Alchemy RPG, a virtual tabletop app, and wants gameplay ideas for a private Unreal Engine 5 DCC game for family. These notes come from viewing the app. Nothing was changed or rolled.

## What Alchemy is
- A generic virtual tabletop (Roll20-style). The Gamemaster (Paul, account "Paulious") runs the game. The app handles maps, character sheets and dice.
- It has no DCC rulebook. The DCC content is a loaded "universe": one character, ten handouts and art. Its help only covers using the app.

## App controls
- Top centre: **Story** (narrative view with scene art) and **Tactical** (grid battle map).
- Right-hand icons: Party/NPCs, Handouts (maps and text), Notes (empty), a book icon (showed nothing).
- Party panel has a **Turn Order** toggle for initiative.
- Bottom bar: dice icons, plus a chat message box.
- Top-left menu: Copy Invite Link, Help, Keyboard Shortcuts, X-Card, Safety Tools, Preferences, Edit Game, Quit Game.

## Character: Carl (Crawler #4122, Human, he/him)
- Class: empty. No level or XP system seen on the sheet.
- **Stats (modifier in brackets):** Strength 6 (+3), Intelligence 3 (+2), Constitution 5 (+2), Dexterity 5 (+2), Charisma 4 (+2).
- **Attack skills (rank):** Pugilism 4, Unarmed Combat 3, Iron Punch 3, Powerful Strike 3.
- **Spell:** Heal 1.
- **Utility skills (rank):** Explosives Handling 1, Goblin Explosives 1, Improvised Explosive Device 3, Chopper Pilot 1, Swimming 2.
- **Actions (clickable commands):** Attack for Pugilism and Unarmed Combat; Check for each utility skill; Damage rolls for Pugilism and Unarmed Combat. Attack and damage are separate rolls.
- **Tracker:** Mana bar.
- **Equipped:** Leather Jacket, Boxer Shorts, Beatrice's Pink Crocs.
- **Other items:** Healing Potion (1), Half Pack of Cigarettes, Lighter.
- **Past life:** past trauma (parents abandoned him), loose ends (feels he has no home or family).
- **Achievements and titles:** empty.
- Health, General and Evade menus on the sheet would not expand, so health and defence rules are unknown. The dice used are unknown.

## Handouts (9 battle maps and 1 text)
Opened and described:
- **Bogbricks:** purple nightclub with a stage, bar, round tables, restrooms and a central fountain.
- **Passive (Aggressive) Perception:** football pitch with a central hub and cable-tethered units spread across the field.
- **Mind Maze:** irregular cave with glowing green hazard patches and dark pits.
- **Dungeon Mall:** shop floor with long aisles, counters and hexagonal kiosks.
- **Arcadia:** stone ritual arena ringed with glowing pillars and a bloody altar at the centre.
- **The System AI Warning (text):** the System's opening broadcast. Summary (paraphrased): the apocalypse is televised and a corporation runs the dungeon as a spectator show. Players fight monsters, finish quests, collect loot and build skills. The more spectacular you are, the better the rewards. The first level opens soon after the announcement and levels cannot be skipped. Tutorial guilds appear on early floors. Appeals are written requests to the System.

Not opened: Prickly Pack Alley, Serving Warrens, The Webbinghoods, Food is Love.

## Ideas for our Unreal game
- Themed set-piece rooms instead of generic ones (club, mall, sports pitch, ritual arena, hazard cave). Use each map's layout to stage the encounter: cover tables in the club, aisles as lanes in the mall.
- Floor hazard zones (like the glowing patches in Mind Maze) that damage or slow the player.
- A central objective with guards or waves around it (altar in the arena, hub on the pitch).
- A showmanship or style score on kills and tricks that feeds rewards. This ties into the Sponsors and Audience systems, which are parked for now.
- A safe tutorial area before real fighting, matching the System's announcement.
- Skills: weapon-less fighting skills that level with use (Pugilism, Unarmed Combat), plus explosives skills and utility checks (Swimming, Explosives) for puzzles and water crossings.
- Gear: a quirky starting kit and simple equipment slots (jacket, shorts, crocs).
- Heal on a mana bar as a small support spell, suited to Princess Donut.
- Achievements and titles as the reward layer for bosses and challenges.

## Rules for any AI using this
- Treat this as inspiration only. Do not copy the original book's text; paraphrase.
- Do not start Floor 2, multiplayer, or Sponsors/Audience implementation until Paul says so.
