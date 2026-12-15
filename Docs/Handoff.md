# DCC handoff

Read this before changing the game. After every update, refresh **Current state** and add a dated note under **Changes**. Rules that must not be broken are in `Claude.md`. The Floor 1 design is in `Docs/Floor1_Plan.md`.

Paul uses three tools on this project:

- Grok and Claude may edit the project.
- Copilot is Paul doing the steps himself. Write editor and Play steps as short numbered actions.

## Current state (2026-12-15)

The desktop shortcut still opens `/Game/DCC/L_DCC_HybridWorld_v17`. Leave that startup map until Paul asks to change it.

Paul has rejected the look of v17: too shiny, and too dark. He wants the buried-city picture in `Intro/11-first-floor.webp`. Do not keep lighting-patching v17. v20 stays the straight corridor. Do not keep patching v21. The explore slice is `/Game/DCC/L_DCC_HybridWorld_v22`. The next new level would be `L_DCC_HybridWorld_v23`.

### v22 first walk

No enemies. Built by `Scripts/dcc_explore_v22.py` (it refuses to run if v22 already exists). Report: `Saved/DCC_v22_build.txt` (`OK placed 533 v22 actors`). ProceduralDungeon is not in this project. The rooms use the Medieval Dungeon pack (walls, arches, pillars, props) and the older dungeon floor material.

Three heights, in centimetres, +X east and +Y north:

- Pit floor at -480, with blue lights.
- Street at 0. West half ends at x=1500, east half starts at x=1780. The gap is a running jump. A miss lands in the pit.
- Balcony at 400, reached by the north stairs. The warm room is on that balcony.
- South stairs and east stairs connect the pit back to the street.
- Two blocks on the north side of the west street, tops at 115 cm and 190 cm. Space climbs those. Ordinary steps stay a walk.

PlayerStart is `(220, 0, 160)`, yaw 0, facing east. The level game mode is `DCCGameMode`. v20 was not saved.

Lights are movable, specular is pulled down, and the roof is stone boxes. A flat ceiling mesh was tried first and showed the sky from below, so it is not used. The shot after the darker pass still has a blue band over the far wall. Shots: `HighresScreenshot00041.png` (first bright pass), `00042.png` (open blue roof), `00043.png` (stone roof, still a blue band). He has not signed off on the look.

### Text and climb

Toast plates are wide, on the left, and the words wrap. Health, the crawler line, and the use prompt are larger. This is in `DCCHUD.cpp` and shows on every level.

Space still jumps. If he is against a ledge between 55 cm and 220 cm, Space climbs it and cancels the jump. That is in `DCCPlayerController`. It has not been watched in play, only compiled.

The welcome lines on v22 tell him the floor is empty and how to climb. Other levels keep the old guild lines.

### Combat

Carl fights unarmed. The falchion is gone. F and left click play `MM_Attack_01`, `MM_Attack_02`, and `MM_Attack_03` on the `DefaultSlot` of `/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed`. The punch locks the nearest living enemy within 3.2 m, turns Carl to face them, and hits that one. A wall between them blocks the lock. Hold right mouse to block (walk slows, hits do no damage). Left Shift dodges in the move direction, or away from the nearest enemy, and ignores damage for 0.4 s. An attack is ignored while the game is paused.

Small floor props that stop the walk are kicked aside on contact. Walls, floors, doors, pillars, and anything you can use with E stay put.

Goblins still hold their own weapons. The three in v20 are `DCC_V20_Goblin_1`, `_2`, and `_3`, tagged `Lurking Goblin`, past the restroom:

- (3400, -70, 120)
- (3680, 80, 120)
- (3920, -20, 120)

### Enemy card

The first time a living enemy type comes within 10 m, play pauses and `/Game/DCC/UI/WBP_DCC_EnemyBrief` explains it. Continue, F, or left click resumes. The same type does not pause again. The lurking-goblin words are original. No new voice clip was added.

An enemy with no actor tag gets its display name as a tag in `DCCEnemy::BeginPlay`. Placed tags, including `Lurking Goblin`, are left alone. The boss display name is `The Street Warden`.

During `-DCCSelfTest`, `DCCGameMode::SetPause` returns false, so the card cannot freeze the test timers. Headless self-test on v17 after the combat change: **PASS, 42 passed, 0 failed** (2026-12-14). The process was closed after the result line because it did not quit on its own.

`FirstBlood` is granted once, for any monster, with 15 XP and no item. A first kill of each enemy type, with its own reward, is not built yet. The pause card is the first time Carl sees a type. The kill achievement is separate.

The boss still draws a red debug circle in `DCCBoss.cpp`. That was left in place.

### v20 corridor

Layout and placed transforms: `Scripts/dcc_corridor_v20_vectors.json`. Builder: `Scripts/dcc_corridor_v20.py`. It refuses to run unless the open level is v20 and no `DCC_V20_` actors exist. Pack meshes are visual. Collision is engine cubes. PlayerStart is (-620, 0, 300), yaw 0. Guild door is on module 1, +Y. Restroom door is on module 3, -Y. Sounds and the three goblins are already saved in the level. The builder does not place them again.

v20's game mode override is `DCCGameMode`. `Config/DefaultEngine.ini` still points the global default at `BP_ThirdPersonGameMode`. Do not change that ini line unless Paul asks. Footsteps stay on the character blueprint.

### v21 first piece

Level `/Game/DCC/L_DCC_HybridWorld_v21`. Builder `Scripts/dcc_sector_v21.py`. It refuses to run if that level already exists. It duplicated v20, removed those actors, and saved only v21. v20's file time is still 14/12/2026 15:14.

PlayerStart is (400, -1160, 260), yaw 90, facing north down the stair into the west hall. +X is east. +Y is north.

What is in the level:

- West stair, west hall, and a blue pit on the west side behind a knee-high lip.
- North hall as far as Mordecai (`DCC_V21_Guildmaster`) and one bathroom (`DCC_V21_BathWC`). The bathroom is a toilet. It does not heal.
- Goblin neighbourhood: a fight room with three Lurking Goblins, a workshop, a safe room (`DCC_V21_SafeRoom`, heal, monsters ignore him, a bronze box), and a boss room (`DCC_V21_BossRoom`). The boss door is tagged `DCCBossDoor`.
- Voices already in the project: welcome at the stair, the guild line, and the safe-room line.

The level's game mode override is `DCCGameMode`. The first lighting pass was too dark to walk, and the south wall at the stair had no opening, so Carl started in a closed pocket. Both are fixed on v21. Lights are movable, they cast shadows, the halls and the fight room are warm and readable, and the stair opens into the west hall. A later pass made the whole scene a little darker. It is still darker than daylight. The packs still cannot make concrete or a glowing shop awning.

The workshop, Mordecai's room, and the bathroom were built through the neighbouring rooms, and the stone shells were only 40 cm thick, so the next room showed through the walls. Those rooms now stop at the shared wall. The shells are about 130 cm thick and run up into the ceiling. Each doorway is a brick arch with a stone cap. Saved on v21. Do not rebuild v21 from `Scripts/dcc_sector_v21.py` while the level exists. The script now records the separated rooms and the thicker walls. It does not yet rebuild the half-arches or the tuned lights.

The wall torches sit on the stone. Their glow is still a flat rectangle, not a flame.

Not in this level: the other three neighbourhoods, the Hoarder, the south stair, the llama square, and the borough boss. Placed transforms: `Scripts/dcc_sector_v21.json`. Build report: `Saved/DCC_v21_build.txt` (`OK placed 236 v21 actors`).

### Cartoon intro

The current animated intro is `D:\Projects\DCC-Unreal\Intro\DCC_Intro_cartoon_v5.mp4` (26.3 s, 848x480, 24 fps). Leave `DCC_Intro_v3.mp4` and cartoon v1, v2, v3, and v4 in place. The run is from behind: Carl runs down the middle of the road toward the star gate. His brown-haired head stays visible, and Donut sits on his left shoulder with her head beside his ear. The walk is still the side view from v4. Do not use the side-on run where he travels across the frame, and do not put Donut's head on his neck.

Opening look: one Carl, standing upright beside a tree, bare hands and bare knees. Donut starts in the tree, with no crown, glasses, or collar. When the houses drop she jumps onto his shoulders and stays there. Do not use the wide crouched stance, and do not cut back to a second shot of Carl.

On-screen words are original: “An ordinary street.” then a white DUNGEON card. Carl’s clip “what the hell is going on” plays over the collapse. After that, the existing AI clips play with a slight echo so they sit in his head: “welcome crawler”, “welcome to the first floor”, “you have been assigned the crawler name”, and “you’re assigned the race of human”. There is no clip in `Downloads\voice_clips` where the AI explains the doors. No Donut voice and no new or cloned voice. Music, the collapse boom, rumble, and debris are the stems in `Intro\audio`.

### Not started

Floor 2, multiplayer, and Sponsors/Audience stay off until Paul says so. Princess Donut stays in Blender. Do not export her without his approval. Do not download from Fab.

Flow Graph 2.4 for UE 5.9 is installed at `Plugins/FlowGraph` (GitHub tag `v2.4-5.9`, commit `ba598f42`) and enabled in `DCC_Unreal_poc.uproject`. The editor target compiled on 2026-12-14: `UnrealEditor-Flow.dll`, `UnrealEditor-FlowDebugger.dll`, and `UnrealEditor-FlowEditor.dll`. World Settings are unchanged, and no level has a Flow asset yet.

The rest of the square is not built. The floor shape is `Docs/Floor1_sector.png`. Wide halls border the square. Four neighborhoods sit inside it. v21 has the west entrance, the north hall through Mordecai and one bathroom, and the goblin neighbourhood only. The tutorial guild, a bathroom, and a safe room are different doors. The stair down is not on a boss. Notes are in `Docs/Floor1_DungeonPlan.md`. The look is `Intro/11-first-floor.webp`: a buried ruined city, wet stone, blue light in the pits, warm light in doorways. The older cross, `Docs/Floor1_layout.png` seed 1029, is only a connectivity test. ProceduralDungeon snaps handmade rooms from a seed. Each crawler gets a private dungeon from their own seed. Shared rooms are only junctions where two seeds overlap, taverns, and safe rooms joined by invite. The plugin's own multiplayer is one shared dungeon, which is the wrong shape. GitHub builds stop at Unreal 5.8, so a 5.9 copy would be compiled from source under CeCILL-C. Do not take the Fab copy unless Paul says so.

## Play test for Copilot

The window opened on 2026-12-15 is v22, not the shortcut. Paul can also do this himself:

1. Open the project in Unreal Editor 5.9.
2. Open `/Game/DCC/L_DCC_HybridWorld_v22`. The desktop shortcut opens v17, so this step matters.
3. Press Play. Carl starts on the west street, facing east, toward the gap.
4. Walk east and jump the gap with Space. The stacked blocks on the right are climbed with Space.
5. The stairs to the right go up to the warm room. The opening to the left goes down into the blue pit. Stairs on the far side of the pit come back up.
6. There are no enemies in this level.
7. Stop Play before closing the editor. A compile fails while `UnrealEditor.exe` or Live Coding is running.

v21 is still the old square piece if he wants that test instead:

1. Open `/Game/DCC/L_DCC_HybridWorld_v21`. The desktop shortcut opens v17, so this step matters.
2. Press Play. Carl starts on the west stair, facing north.
3. Walk down into the hall. The blue pit is on the left, behind a low wall.
4. Follow the hall north. Mordecai's room is the first side door. The bathroom is the next door. Standing in the bathroom should not heal him.
5. Go back and take the side passage into the goblin rooms. The first lurking goblin should pause the game and show the card. Continue, F, or left click resumes. The other two should not pause the game.
6. The safe room should heal him. The bronze box is in there. The boss door is the far arch.
7. F or left click should punch, with no sword in Carl's hand.
8. Stop Play before closing the editor. A compile fails while `UnrealEditor.exe` or Live Coding is running.

v20 is still the old straight corridor if he wants that test instead.

## Changes

### 2026-12-15 — v22 first walk of the buried city

- Paul rejected v17 as shiny and dark. v17, v20, and v21 were not overwritten. The shortcut still opens v17.
- New level `/Game/DCC/L_DCC_HybridWorld_v22`: pit, broken street with a jump, balcony, warm room, two climbable blocks. No enemies.
- ProceduralDungeon is not installed. The slice uses the Medieval Dungeon meshes already in Content.
- Toast boxes and the health line are larger, and the toast text wraps.
- Space climbs a chest-high ledge. A normal jump still happens when there is nothing to climb.
- A play window was opened on v22. He has not signed off on the look. A blue band still shows over the far wall.

### 2026-12-14 — v17 combat and floor clutter

- Paul prefers v17 to v21. Play stays on v17.
- A punch turns Carl toward the nearest goblin within 3.2 m and hits that goblin. Hold right mouse to block. Left Shift dodges.
- Small floor props slide aside when he walks into them. Walls, doors, and usable objects stay put. A bump on that junk does not turn Carl. His facing stays on the direction he is walking.
- Self-test on v17: PASS, 42 passed, 0 failed.

### 2026-12-14 — Flow Graph installed

- Source is `Plugins/FlowGraph`, tag `v2.4-5.9`, commit `ba598f42`. The plugin is enabled. The editor target compiled and wrote the three Flow DLLs.
- No map uses it yet. World Settings were left as they are.

### 2026-12-14 — v21 solid walls

- The workshop ran into the north hall, Mordecai's room ran into the fight room, and the bathroom ran into the boss room. Each of those rooms now stops at the shared wall.
- Wall shells were 40 cm thick and stopped at the ceiling line, so light from the next room showed through the gaps. They are about 130 cm thick, run into the ceiling, and the lights cast shadows.
- Doorways have a brick arch and a stone cap. Saved on v21. Shots: `HighresScreenshot00038.png` (goblin arch) and `HighresScreenshot00039.png` (workshop door).
- Wall torches still show a flat glow instead of a flame.

### 2026-12-14 — v21 torches and arches

- Hall torches were on the center line of the walk. They now sit on the walls, clear of the doors.
- Each doorway had two arches on top of each other. Each door now has one arch, fitted to the opening.
- Saved on v21.

### 2026-12-14 — v21 light and stair opening

- v21 was too dark to walk. Point lights are brighter and reach the halls. A dim fill light keeps the corners from going black. The camera can open up in the dark.
- The wall across the bottom of the west hall had no gap, so the stair did not enter the hall. That opening is in now.
- Saved on v21. v20 was not opened.

### 2026-12-14 — v21 first piece of the square

- Built `/Game/DCC/L_DCC_HybridWorld_v21`: west stair, west hall with a blue pit, north hall through Mordecai and one bathroom, then the goblin neighbourhood (fight, workshop, safe room, boss).
- The bathroom is a toilet. The safe room is the separate room with the heal zone and the bronze box.
- v20 was not saved. Startup map stays v17. The other three neighbourhoods are not in this level.
- Report: `Saved/DCC_v21_build.txt`, 236 actors. Shot from the west hall: `Saved/Screenshots/WindowsEditor/HighresScreenshot00001.png`.

### 2026-12-14 — Floor 1 is a square sector

- Added `Docs/Floor1_sector.png`. Wide halls border one square. Four neighborhoods sit inside. Mordecai, a bathroom, and a safe room are different doors. The stair down is not on a boss.
- The look to match is `Intro/11-first-floor.webp`: buried ruined city, wet stone, blue light below, warm light in doorways.
- `Docs/Floor1_layout.png` stays as the old cross test. No new level was built.

### 2026-12-14 — Fab packs are in Content

- Paul added 11 content packs under `Content` at about 17:18. There is still no `Plugins` folder and no new `.uplugin`. `DCC_Unreal_poc.uproject` is unchanged.
- In Content: `MedievalDungeon`, `Doors`, `CavesAndDungeons`, `Dark_Dungeon_Music_1`, `Essential_Foosteps_SK`, `LootDropVFX`, `SimpleDamageText`, `CoreSystems`, `EasyQuests`, `Dynamic_Skill_Tree_System`, `DayNightCycle`.
- Use the first group for rooms, doors, sound, loot glow and damage numbers. Leave Core Systems, Easy Quests, the skill tree and the day/night cycle unwired. They bring a second health system, mana, their own character, or a sky clock. Startup map stays v17.

### 2026-12-14 — Floor 1 dungeon plan

- Added `Docs/Floor1_layout.png` (seed 1029) and `Docs/Floor1_DungeonPlan.md`.
- The plan uses ProceduralDungeon's door-and-grid rules. The plugin is not installed, and no new level was built.
- Mordecai is 14 rooms from the stair. The nearest safe room is 11 rooms in.

### 2026-12-14 — What UE 5.9 actually offers from the Fab library

- Paul reported the items visible in UE 5.9's Fab window: Free Pack - Loot Box, GameDev Polygon Kit Dark Dungeon, Stylized Goblin Model, Easy Quests, Core Systems (Health, Stamina, XP, Mana), Medieval Dungeon, Assortment of Doors, Dynamic Skill Tree System, Caves and Dungeons, Loot Drops VFX, Essential Footsteps SFX, Dark Dungeon Ambient Music, Day Night Cycle | Replicated, Simple Damage Text, plus the already-owned Dungeon Environment, Stylized Goblin Minion and Soul: Cave.
- Not offered for 5.9 (the compiled code plugins and systems): Achievement System, Mountea Dialogue, Chestory, Ninja G.A.S., Save Extension, Core Interaction, Item Data Framework, Assortment of Traps, Melee Trace, Metaxis AI, Basic RPG UI Starter Kit, RPG Stats, Advanced Interaction, Advanced Modular Inventory. Likely cause: they only list 5.8 or lower and compiled plugins need a matching engine version.
- Consequence: achievements, inventory, dialogue, save and interaction stay as our own C++ (as in `Floor1_Plan.md`) unless these plugins gain 5.9 builds. GAS is built into the engine anyway.

### 2026-12-14 — Fab library claims, third batch

- 4 more added to Paul's Fab library (27 total, none installed): Advanced Interaction System (5.3-5.8), Advanced Modular Inventory System AAA, C++ and Blueprint (5.6-5.8), Stylized Goblin Model by PackDev (CC-BY), Simple Damage Text (5.3-5.6).
- Still unclaimed: Medieval Dungeon (needs Paul to accept the Epic licence), Sue Health Bar, Dark Fantasy Music, Ako Minimap, Modular Key & Lock, a fog pack.
- Paul could not see the claimed items in UE: they show under Window > Fab > My Library (or Launcher > Library > Fab Library) and Fab hides items that do not list 5.9 unless the engine-version filter is off.

### 2026-12-14 — Fab library claims, second batch

- 14 more free listings were added to Paul's Fab library (not installed): Assortment of Traps, Assortment of Doors, Dynamic Skill Tree System (CC-BY), Melee Trace, Metaxis AI Perception Tools, Basic RPG UI Starter Kit, Caves and Dungeons (audio), Loot Drops VFX, Free Pack - Loot Box, Essential Footsteps SFX (lists UE 5.9), Dark Dungeon Ambient Music, GameDev Polygon Kit - Dark Dungeon [Free], RPG Stats (CC-BY), Day Night Cycle | Replicated (CC-BY). Total 23 with the first batch.
- Supported engines seen: most stop at 5.4-5.8; test in a project copy first. CC-BY items (Mountea, Skill Tree, RPG Stats, Day Night) need credit if ever shared.
- Not claimed yet: Medieval Dungeon (needs Paul to accept the Epic Content License Agreement), Advanced Interaction System, Stylized Goblin Model, Simple Damage Text, Sue Health Bar, Dark Fantasy Music, Ako Minimap, Modular Key & Lock, fog packs.

### 2026-12-14 — Fab library claims

- With Paul's go-ahead and his own Fab login, 10 free listings were added to his Fab library (not installed into the project): Easy Quests, Achievement System (Blueprint Compatible), Mountea Framework: Dialogue System (CC-BY), Chestory Inventory System (Personal licence), Ninja G.A.S., Save Extension, Core Interaction System, Core Systems - Health, Stamina, XP and Mana, Item Data Framework. Medieval Dungeon was NOT claimed: Fab asked for the Epic Content License Agreement and Paul has to accept it himself.
- Supported engines seen on Fab: none list 5.9. Highest are 5.8 (Easy Quests, Achievement, Chestory, Save Extension, Core Systems, Item Data Framework, Ninja G.A.S.), 5.7 (Mountea), 5.6 (Core Interaction). Test each in a copy of the project before relying on it.
- Nothing was installed or changed in the project.

### 2026-12-14 — Fab free shortlist

- Added `Docs/Fab_Free_Shortlist.md`: free Fab listings that could replace systems we would otherwise build. Nothing was downloaded or added to the project.
- UE 5.9 support, replication and licence are unverified: Fab shows engine versions only when logged in. Paul can check each row by hand (steps are in the file).

### 2026-12-14 — Run faces the gate

- Added `DCC_Intro_cartoon_v5.mp4`. Cartoon v4 was left in place.
- The run is now from behind. Carl runs down the road toward the star gate. His head is his own, and Donut sits on his left shoulder.
- Checked frames of the new run and one frame of the assembled cut at 18 seconds.

### 2026-12-14 — Cat head on the run fixed

- Added `DCC_Intro_cartoon_v4.mp4`. Cartoon v3 was left in place.
- The run and the walk are now from the side. Carl’s head is his own, and Donut sits on his shoulder.
- Checked a frame of the new run: human head, one cat beside it.

### 2026-12-14 — Cartoon intro rebuilt

- Added `D:\Projects\DCC-Unreal\Intro\DCC_Intro_cartoon_v3.mp4`. v2 was left in place.
- Carl stands upright by a tree. Donut starts in the tree and jumps to his shoulders as the houses fall. The fall is one 4-second shot with dust, rumble, and a boom.
- The doorway shot that showed Carl a second time is gone.
- AI lines are the existing welcome and assignment clips, treated so they sit in his head. The door explanation is not in the clip folder.
- Checked with ffprobe: 26.3 s, 848x480, 24 fps, picture and sound. Sample frames show one man.

### 2026-12-14 — Animated cartoon intro

- Added `D:\Projects\DCC-Unreal\Intro\DCC_Intro_cartoon_v2.mp4`. v3 and cartoon v1 were not replaced.
- Opening look has bare hands, bare knees, and Donut with no crown, glasses, or collar.
- Music and effects come from `Intro\audio`. The only spoken parts are three existing Carl clips. Donut and the AI are not in the mix.
- Checked with ffprobe: 34.3 s, 848x480, 24 fps, h264 and aac. Caption frames read back as the original lines, and the title card reads DUNGEON.

### 2026-12-14 — Carl references, animation blocked

- Paul added three pictures in `D:\Projects\DCC-Unreal\Intro`. Carl and Donut should match the comic look recorded under **Cartoon intro**.
- A clean character sheet was made from `8562774.jpg`. No new intro video was rendered.
- Moving video is still blocked by the same ZDR message. Do not ship another still-frame cut in its place.

### 2026-12-14 — Cartoon intro

- Added `D:\Projects\DCC-Unreal\Intro\DCC_Intro_cartoon_v1.mp4` (39 s, 1920x1080). v3 was not replaced.
- Carl is in a closed jacket and pink clogs. Donut is the fluffy Persian, with no crown.
- On-screen lines are the same original wording as v3. No book text and no new voices.
- Full generated motion is waiting on privacy mode. The ZDR message is recorded under **Cartoon intro**.

### 2026-12-14 — Handoff file

- Added this file. `Claude.md` now points here and says to update it after every change.

### 2026-12-14 — Unarmed combat, enemy card, self-test pause

- Removed Carl's sword. Punch and kick use the unarmed mannequin attack animations. Damage still comes from `DCCPlayerController`.
- Added the first-sight enemy card. v20's three goblins are tagged `Lurking Goblin` and pause play once.
- Removed the yellow debug hit sphere. Attacks do nothing while paused.
- `DCCGameMode::SetPause` returns false during `-DCCSelfTest`. Untagged enemies receive their display name as a tag.
- Compiled with the editor closed. Self-test result: PASS 42/0. The command process was then closed.
- Paul approved the v20 corridor look and sound. Startup map stays on v17.

### 2026-12-14 — Later dungeons, not built

- Paul asked about BenPyton ProceduralDungeon for a later MMO: private dungeon per crawler, meetings at overlaps and taverns, invited safe-room joins, and a reward the first time an enemy type is killed.
- Recorded above under **Not started**. No plugin was added and no multiplayer work was started.
