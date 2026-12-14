#!/bin/bash
# usage: goblin_lineup_run.sh "<roll,pitch,yaw;x,y,z>" <outfile.png>
export MSYS_NO_PATHCONV=1
cd /d/Projects/DCC-Unreal/DCC_Unreal_poc
export GRIP="$1"
"/c/Users/Paul.Clephan/Epic Games/UE_5.9/Engine/Binaries/Win64/UnrealEditor-Cmd.exe" "D:/Projects/DCC-Unreal/DCC_Unreal_poc/DCC_Unreal_poc.uproject" "-ExecutePythonScript=D:/Projects/DCC-Unreal/DCC_Unreal_poc/Scripts/goblin_lineup.py" -unattended -nosplash -nosound -stdout > /tmp/gl.log 2>&1
cat Saved/DCC_lineup.txt | head -5
OUT="D:/Projects/DCC-Unreal/Intro/lineup"; rm -rf "$OUT"; mkdir -p "$OUT"
"/c/Users/Paul.Clephan/Epic Games/UE_5.9/Engine/Binaries/Win64/UnrealEditor.exe" "D:/Projects/DCC-Unreal/DCC_Unreal_poc/DCC_Unreal_poc.uproject" /Game/DCC/Goblin/L_Goblin_Lineup -game -windowed -ResX=1920 -ResY=1080 -ForceRes -nosound -NoLoadingScreen -NoTextureStreaming "-MovieSceneCaptureType=/Script/MovieSceneCapture.AutomatedLevelSequenceCapture" "-LevelSequence=/Game/DCC/Goblin/LS_Lineup" "-MovieFolder=$OUT" -MovieName=f -MovieFormat=PNG -MovieFrameRate=30 > /tmp/gl_render.log 2>&1 &
PID=$!; for i in $(seq 1 60); do kill -0 $PID 2>/dev/null || break; sleep 4; done; kill $PID 2>/dev/null
cp "$OUT/f.0060.png" "$2"; ls "$OUT" | wc -l
