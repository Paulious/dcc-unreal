# Floor 1 dungeon plan

The first piece is built on `/Game/DCC/L_DCC_HybridWorld_v21`: west stair, north hall through Mordecai and one bathroom, and the goblin neighbourhood. The other three neighbourhoods are still only on this plan. v20 stays the old straight corridor. The plugin is not in the project yet.

The shape to build is one square sector, `Docs/Floor1_sector.png`, drawn by `Scripts/dcc_floor1_sector.py`. The older cross in `Docs/Floor1_layout.png` (seed 1029) is only a connectivity test. It is not the floor.

## What the sector is

Wide halls make the four sides of a square, about 350 m on this plan. The book sector is much larger. Twisting passages inside the square split it into four neighborhoods:

- Goblins, north-west. A fight, a workshop, a safe room, and a boss.
- North-east. A fight, a tavern, and a boss.
- South-west. A fight, a puzzle, and a boss.
- Hoarder, south-east. A rubbish room, the boss, and a safe room.

Three doors on the wide halls are different rooms. Mordecai's tutorial guild is a safe zone. A bathroom is only a toilet, behind a shop-style door. A safe room is where Carl heals and opens a box. The stair down sits on the south hall and is not attached to a boss. Llamas are the next square, across that hall. A borough is four of these squares. The borough boss, and the stair it guards, sit past this first square.

## Look

`D:\Projects\DCC-Unreal\Intro\11-first-floor.webp` is the look. A buried ruined city, not a clean castle corridor. Wet broken stone, rubble, stairs between levels, arches. Cool blue light in the lower pits. Small warm lights in doorways and in a shop window. Bathroom doors should read as old shopfronts on the hall.

The packs we have can build the wet stone, the arches, the rubble props, the torches, and the doors. They do not include modern concrete or a glowing shop awning. Those stay approximated with stone and a shop door until Paul asks for more art.

ProceduralDungeon (BenPyton, GitHub v3.9, CeCILL-C) snaps handmade rooms onto a grid. A door on one room has to meet a matching door on the next. Overlapping rooms are rejected. One seed always rebuilds the same dungeon. GitHub builds stop at Unreal 5.8, so using it here means compiling it for 5.9. Do not take the Fab copy unless Paul says so.

## Example

`Docs/Floor1_layout.png` is seed **1029**, drawn by `Scripts/dcc_floor1_dungeon_plan.py`. The numbers are in `Docs/Floor1_layout.json`.

- 90 rooms. The map is about 600 m by 540 m. One cell is 8 m. v20 is one hall of about 40 m.
- Carl arrives at the white stair. The only room touching it is a street.
- Four boroughs: Slum, Market, Ruins, Crystal. Each has fight rooms, a tavern or a puzzle, neighbourhood bosses, and a borough boss at the end of an arm.
- Mordecai is 14 rooms in, on a side door in Market.
- Six safe rooms. The nearest is 11 rooms in. None open off the first hall.
- The city boss is 14 rooms in and guards the stair down.
- This seed placed 8 neighbourhood bosses. The floor plan asks for 12. A new seed moves the rooms. It did not place a hidden stair. The rule still allows two.

## Rules the generator is using

1. First room is the arrival stair.
2. The first halls are plain streets.
3. Then a fork, then four borough arms.
4. A neighbourhood is a short street, a fight, then a junction. The boss, tavern, puzzle, and safe room hang off that junction.
5. Mordecai is placed once, on a deep side door, and only in Market in this seed.
6. The city boss is the last room on the long road.
7. Doors that already face each other become loops.

Changing the seed in the script and running it draws a different floor. Building it in Unreal comes after Paul accepts a shape. The rooms themselves still have to be made by hand. The plugin only decides which room connects to which door.
