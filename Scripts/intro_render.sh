#!/bin/bash
# usage: intro_render.sh <W> <H> <outroot> <shot...>
export MSYS_NO_PATHCONV=1
W=$1; H=$2; ROOT=$3; shift 3
for S in "$@"; do
  OUT="$ROOT/$S"; rm -rf "$OUT"; mkdir -p "$OUT"
  "/c/Users/Paul.Clephan/Epic Games/UE_5.9/Engine/Binaries/Win64/UnrealEditor.exe" "D:/Projects/DCC-Unreal/DCC_Unreal_poc/DCC_Unreal_poc.uproject" /Game/DCC/Intro/L_Intro_World -game -windowed -ResX=$W -ResY=$H -ForceRes -nosound -NoLoadingScreen -NoTextureStreaming "-MovieSceneCaptureType=/Script/MovieSceneCapture.AutomatedLevelSequenceCapture" "-LevelSequence=/Game/DCC/Intro/LS_Intro_$S" "-MovieFolder=$OUT" -MovieName=f -MovieFormat=PNG -MovieFrameRate=30 > /tmp/render_$S.log 2>&1 &
  PID=$!
  for i in $(seq 1 240); do kill -0 $PID 2>/dev/null || break; sleep 5; done
  kill $PID 2>/dev/null
  echo "$S: $(ls "$OUT" | wc -l) frames"
done
echo ALLDONE
