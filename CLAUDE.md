# DCC Unreal (private Dungeon Crawler Carl game)

Private game for Paul and family, not for sale. UE 5.9 (launcher engine `C:\Users\Paul.Clephan\Epic Games\UE_5.9`), Third Person base.
Project: `D:\Projects\DCC-Unreal\DCC_Unreal_poc`. Current level: `/Game/DCC/L_DCC_HybridWorld_v17` (startup map). Floor 1 plan: `Docs/Floor1_Plan.md`. Carry-on notes: `Docs/Handoff.md`.

## Handoff
Paul also uses Claude and Copilot. Copilot is Paul doing the steps himself, so write those steps so he can follow them.
Read `Docs/Handoff.md` before changing the game. After every update, refresh its **Current state** and add a dated note under **Changes**. Keep book text out of it.

## Hard rules
- Do NOT modify `D:\Projects\DCC_MMO\dcc-wow`, `mod-dcc-system`, `dcc-management`, AzerothCore, the DCC-WoW servers or the AI Management Bridge. Do not migrate databases. Do not deploy anything.
- Keep Unreal-DCC development isolated. Do not create a new project or rebuild from scratch. Do not delete existing levels.
- Never overwrite an existing version: save new versioned copies (levels `L_DCC_HybridWorld_vNN`, Blender `..._vNN.blend`). Scripts assert the destination does not exist.
- Do not start Floor 2, multiplayer, or Sponsors/Audience systems until Paul says so.
- Do not modify the Unreal project with Princess Donut assets (import/export) without Paul's approval.
- Review a script's effects before running it. Never claim success unless it ran and was verified.
- Book text is private reference only: paraphrase, never reproduce. Voice clips are used as-is for private play; no voice cloning.
- Do not download from Fab (needs Paul's login and explicit permission). Fab packs are not in git.
- Ask before destructive changes. Only kill processes you started, by PID.

## Visual target
Dark medieval dungeon, torch/lantern lit, stone arches, fog, gates. Pack: PackDev "Dungeon Environment / 135+ Assets" at `/Game/Dungeon/`. Goblins: "Stylized Goblin Minion - Free". Keep it dark, not bright.

## Unreal automation (Windows, Git Bash or PowerShell)
- Headless script: `UnrealEditor-Cmd.exe <uproject> -ExecutePythonScript=<script> -unattended -nosplash -nosound -stdout`; scripts end with `QUIT_EDITOR`.
- Compile: `Build.bat DCC_Unreal_pocEditor Win64 Development -Project=<uproject> -WaitMutex`. Fails if any UnrealEditor.exe or Live Coding is running. Use the VS 2022 toolchain.
- Self-test: `UnrealEditor-Cmd.exe <uproject> /Game/DCC/L_DCC_HybridWorld_v17 -game -nullrhi -nosound -unattended -stdout -FullStdOutLogOutput -DCCSelfTest`; wait for `DCC-SELFTEST] RESULT` (last run: PASS 42/0).
- Screenshots: windowed game with `-DCCStart=x;y;z;yaw -DCCShot` writes `Saved/Screenshots/WindowsEditor/HighresScreenshot00000.png`.
- In Git Bash set `MSYS_NO_PATHCONV=1` for `/Game/...` paths.
- Python gotchas: `unreal.Color` is (B,G,R,A), use keywords. Headless `new_level` does not switch levels, so `save_current_level` writes into the previous level (this polluted v16 once); use `duplicate_asset`, then `save_asset`, then `load_level`. Actor refs go stale after `load_level`. A failed script leaves its duplicate level on disk; delete your own copy before re-running. `get_inputs_for_material_expression(material, expr)` takes the material first.
- Source engine `D:\UnrealEngine` is only needed later for a Linux dedicated server. Do not restart its build unless asked. Its MSVC pin is in `Engine\Saved\UnrealBuildTool\BuildConfiguration.xml`.

## Game code
`Source/DCC_Unreal_poc/`: `DCCEnemy` (variants, weapon, tint), `DCCBoss`, `DCCHUD` (enemy nameplates). Enemy stats and variants live in `Scripts/goblin_variants.py`; apply scripts are `Scripts/dcc_apply_*.py`.

## Princess Donut (Blender, folder `PrincessDonut/`)
Female tortoiseshell Persian cat. No accessories yet (tiara, glasses, collar come later as separate assets).
- Blender 5.3.1: `D:\Blender 5.3\blender.exe -b file.blend --python script.py -- args`. Use `D:/...` paths (it can't see Git Bash `/tmp`). A user Blender instance may be running; leave it.
- Original files (v01/v02/v05, Rig v01-v03) are never modified. Current: `PrincessDonut_Rig_v19.blend` (rig v15b weights, neck-smoothed in v15d; actions Idle, Walk_Royal, Run, Sit, Jump, Turn_Left, Turn_Right). Scripts in `PrincessDonut/scripts/`.
- Cat faces -Y, tail +Y. Mesh `Mesh_0`, armature `PrincessDonut_Rig`.
- Quality gate is measured: worst edge growth (cm), planted-foot drift, toe reach error. Run and Jump currently fail it (see below); Idle, Walk and Turns pass.
- Remaining: fix Run, tune Jump and Sit, render previews, then (with approval) Unreal export, baked fur and tortoiseshell textures, separate control bones from export bones.

## Git
Private repo `Paulious/dcc-unreal` (branch `main`). `.gitignore` excludes build output, Fab packs (`Content/Dungeon`, `SoulCave`, `Characters`) and superseded Donut drafts.
