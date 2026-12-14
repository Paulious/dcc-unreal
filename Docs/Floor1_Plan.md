# Unreal-DCC: Floor 1 plan (private family server)

Private use only. Beats below are paraphrased from the novel for design reference; do not distribute the game or the text.

## Goal
One complete Floor 1 that a family group can play for about 15 days (budget: ~2 h/day = ~30 h of play), with puzzles,
challenges, boss rooms and the book's rules, as close to the novel as Unreal allows. Dedicated server, 2-6 players.

## What Floor 1 is in the book (the rules to reproduce)
1. **Arrival + rules screen.** Players get a crawler number/name, stats assigned from their profile, a menu, and the
   Floor 1 collapse timer (book: about 5 days). Descend before it hits zero or the floor is lost.
2. **Tutorial Guild.** A hub run by a guildmaster. Teaches the menu, achievements, boxes. Seeded on floors 1-3.
3. **Achievements + loot boxes.** Almost everything triggers an achievement; achievements and bosses give boxes
   (Bronze on Floor 1). Boxes are not purely random: the System tends to give what makes the show interesting.
4. **Safe rooms.** Always shown on the map. Restrooms, beds, a place to open boxes. Monsters cannot enter.
5. **Guide NPC.** A mentor who explains bosses, stats and class choice but may not steer you overtly.
6. **Boss ladder.** Neighbourhood < Borough < City (< Province, Country, Floor on later floors).
   - Neighbourhood boss: lair is obvious, the doors lock behind you, killing it drops a neighbourhood map and a
     Bronze Boss Box, plus a star by your name in all notices.
   - Borough boss: guards a stairwell on early floors; far tougher; group content.
   - City boss: guards the main stairwell. Other stairwells are hidden in random places.
   - You usually cannot flee a boss fight. Clever setups (range, traps, kill-from-afar) are rewarded.
7. **Audience / sponsors / fame.** The crawl is a TV show; viewers and sponsors react to what you do. (Reuse
   `dcc-wow/Design`: Audience, Sponsor, Fame, System-Narrator docs.)
8. **Mobs get tougher with depth; levels earn stat points** you distribute after a safe rest.

## Floor 1 structure for our server (proposal)
| Piece | Count | Notes |
|---|---|---|
| Tutorial Guild hub | 1 | start area; menu, boxes, first achievements |
| Safe rooms | 6-8 | one per borough hub + starting area + near the stairwell |
| Boroughs | 4 | each ~3 neighbourhoods; own theme (slum, market, ruins, crystal cave...) |
| Neighbourhoods | 12 | each: mob packs, one puzzle/challenge room, one neighbourhood boss with locking door |
| Borough bosses | 4 | each guards a hidden stairwell *or* a key |
| City boss | 1 | guards the main stairwell to Floor 2; the floor finale |
| Hidden stairwells | 2-3 | alternate routes, found via maps and puzzles |
| Timer | 1 | see below |

## Playtime budget (~30 h)
- Tutorial + first neighbourhood: 1.5 h
- 12 neighbourhoods x ~0.75 h (travel, packs, puzzle, boss): 9 h
- 4 borough bosses with prep and attempts: 5 h
- City boss + finale: 2 h
- Leveling, box opening, crafting, exploration, sponsor/audience events, wipes and retries: ~12 h
- Slack: ~1 h
Playtime comes from systems and retries as much as from new rooms. Build the rooms from modular kits.

## Timer (decision needed)
The book's timer is real-time days. For a family server I recommend a **play clock**: it counts down only while the
server is running with players online, set to about 30-35 server-hours, with the UI showing "days" scaled to match.

## Build order
1. **Vertical slice** (next): Tutorial Guild entrance + one safe room + one neighbourhood boss room (locking doors,
   boss, Bronze box, map drop, achievement pop-up) in the existing cavern. Proves the core loop.
2. Core systems in C++: stats/levels, boxes, achievements, safe-room rules, boss-room lock, map reveal, timer.
3. Multiplayer: dedicated server + replication for the above.
4. Content passes per borough using the modular kits; then borough bosses, city boss, stairwells.
5. Narrator (System) voice lines, audience/sponsor layer.

## Engine note
A **dedicated server** needs a source-built engine. The source build already in progress at `D:\UnrealEngine`
is for this. Switch the project to it when C++ gameplay starts (not before: Blueprints/Python work fine on the launcher 5.9).

## Assets
Soul: Cave covers the cavern and rooms. Monsters (goblins, troglodytes, etc.) and a modular dungeon kit still need
sourcing: shortlist from Fab free packs (Medieval Dungeon, Dungeon Environment, Dungeon Kit, Dark Ruins Megascans).
