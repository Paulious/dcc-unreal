import subprocess, os, sys
FF = r'C:\Users\Paul.Clephan\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg.Essentials_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-essentials_build\bin\ffmpeg.exe'
OUT = r'D:\Projects\DCC-Unreal\Intro\audio'
VOX = r'D:\Projects\DCC-Unreal\Downloads\voice_clips'
os.makedirs(OUT, exist_ok=True)
SR = 44100

def ff(args):
    r = subprocess.run([FF, '-y', '-hide_banner', '-loglevel', 'error'] + args, capture_output=True, text=True)
    if r.returncode: print('FFMPEG FAIL', r.stderr[-500:]); sys.exit(1)

def synth(name, expr, dur, post=''):
    p = os.path.join(OUT, name + '.wav')
    af = ['-af', post] if post else []
    ff(['-f', 'lavfi', '-i', "aevalsrc='%s':s=%d:d=%s:c=stereo" % (expr, SR, dur)] + af + [p])
    return p

def noise(name, color, dur, post):
    p = os.path.join(OUT, name + '.wav')
    ff(['-f', 'lavfi', '-i', 'anoisesrc=color=%s:sample_rate=%d:duration=%s:amplitude=0.5' % (color, SR, dur), '-af', post, p])
    return p

stems = []   # (path, start_seconds, gain_db)

# --- A: night drone + wind + crickets, 0..46
a = synth('drone', "0.22*sin(2*PI*55*t)+0.14*sin(2*PI*55.35*t)+0.10*sin(2*PI*82.4*t)*(0.6+0.4*sin(2*PI*0.07*t))+0.05*sin(2*PI*110.2*t)", 46,
          'afade=t=in:d=4,afade=t=out:st=44.5:d=1.5')
stems.append((a, 0, -9))
w = noise('wind', 'pink', 46, 'lowpass=f=500,highpass=f=60,tremolo=f=0.15:d=0.5,afade=t=in:d=4,afade=t=out:st=44:d=2')
stems.append((w, 0, -22))
cr = synth('crickets', "0.5*sin(2*PI*4650*t)*gt(sin(2*PI*13*t)\\,0.55)*(0.5+0.5*sin(2*PI*0.31*t))+0.35*sin(2*PI*5100*t)*gt(sin(2*PI*11*t+1)\\,0.6)*(0.5+0.5*sin(2*PI*0.23*t+2))", 40,
           'lowpass=f=7000,afade=t=in:d=3,afade=t=out:st=36:d=4')
stems.append((cr, 1, -30))

# --- impacts
def boom(name, dur, f0, f1, decay, noise_amt):
    return synth(name, "(1-exp(-t*400))*exp(-%s*t)*sin(2*PI*(%s+(%s-%s)*exp(-9*t))*t)*0.9" % (decay, f1, f0, f1), dur,
                 'lowpass=f=300,acompressor=threshold=0.3:ratio=4')
big = boom('boom_big', 4.0, 120, 34, 1.1, 0)
mid = boom('boom_mid', 2.6, 90, 38, 1.7, 0)
small = boom('boom_small', 1.6, 70, 42, 2.6, 0)
crack = noise('crack', 'white', 1.0, 'highpass=f=900,lowpass=f=9000,afade=t=out:st=0.05:d=0.5,volume=1.2')
stems += [(big, 43.8, -3), (crack, 43.8, -14)]
stems += [(big, 46.5, -2), (crack, 46.5, -12)]
for k in range(10):
    t = 48.1 + k * 0.42
    stems += [(mid if k % 3 == 0 else small, t, -6 if k % 3 == 0 else -9)]

# --- B: collapse rumble 45.5..66
rb = noise('rumble', 'brown', 21, 'lowpass=f=140,volume=7,afade=t=in:d=1.5,afade=t=out:st=13:d=8,tremolo=f=5:d=0.25')
stems.append((rb, 45.5, -8))
sw = noise('debris', 'pink', 14, 'highpass=f=1200,lowpass=f=7000,volume=0.35,afade=t=in:d=2,afade=t=out:st=6:d=8')
stems.append((sw, 47, -26))

# --- C: wasteland pad 62..84
pad = synth('pad', "0.18*sin(2*PI*73.4*t)+0.16*sin(2*PI*73.9*t)+0.12*sin(2*PI*110.2*t)+0.10*sin(2*PI*146.9*t+0.5*sin(2*PI*0.2*t))+0.06*sin(2*PI*174.6*t)", 22,
            'afade=t=in:d=5,afade=t=out:st=17:d=5')
stems.append((pad, 62, -10))

# --- D: gate rise riser 80..100
ris = synth('riser', "(0.12+0.5*t/20)*(sin(2*PI*(110*t+22*t*t))*0.5+sin(2*PI*(220.7*t+44*t*t))*0.25+0.12*sin(2*PI*(880*t+110*t*t)))", 20,
            'afade=t=in:d=3,afade=t=out:st=18:d=2,lowpass=f=5000')
stems.append((ris, 80, -6))
stems.append((boom('boom_gate', 3.0, 100, 40, 1.3, 0), 87.0, -6))

# --- E: run drums 99.6..115 (130 bpm, beat 0.4615s)
kick = synth('kick', "exp(-11*mod(t\\,0.4615))*sin(2*PI*(52+95*exp(-38*mod(t\\,0.4615)))*mod(t\\,0.4615))*1.2", 15.4, 'afade=t=in:d=2.5,lowpass=f=240')
hat = noise('hatraw', 'white', 15.4, 'highpass=f=6500,volume=1.0')
hat_g = os.path.join(OUT, 'hat.wav')
ff(['-i', hat, '-af', "volume='lt(mod(t\\,0.23075)\\,0.035)*0.55':eval=frame,afade=t=in:d=4", hat_g])
bass = synth('bass', "gt(mod(t\\,0.4615)\\,0.23)*(0.5*sin(2*PI*55*t)+0.25*sin(2*PI*110*t)+0.12*sin(2*PI*165*t))*exp(-3*mod(t\\,0.23075))", 15.4, 'afade=t=in:d=3,lowpass=f=420')
stems += [(kick, 99.6, -5), (hat_g, 99.6, -22), (bass, 99.6, -12)]
rs2 = synth('riser2', "(0.1+0.7*t/4)*(sin(2*PI*(300*t+260*t*t))*0.4+0.15*sin(2*PI*(1200*t+700*t*t)))", 3.4, 'afade=t=in:d=1,afade=t=out:st=3.2:d=0.2')
stems.append((rs2, 111.5, -11))
rs3 = noise('whoosh', 'white', 3.4, 'highpass=f=800,lowpass=f=9000,afade=t=in:d=3.2,afade=t=out:st=3.2:d=0.2')
stems.append((rs3, 111.5, -22))

# --- G: title boom + chord
stems.append((boom('boom_title', 5.0, 130, 32, 0.8, 0), 115.0, -1))
chord = synth('chord', "0.2*sin(2*PI*65.4*t)+0.16*sin(2*PI*98*t)+0.14*sin(2*PI*130.8*t)+0.1*sin(2*PI*196*t)+0.06*sin(2*PI*261.6*t)", 5.0, 'afade=t=in:d=0.3,afade=t=out:st=2.5:d=2.5')
stems.append((chord, 115.0, -12))

# --- voice (the user's own clips), gain staged to sit above the music
V = lambda n: os.path.join(VOX, n + '.mp3')
voices = [
    (V('donut carl'), 20.0, 0),
    (V('carl what the hell is going on'), 47.2, 2),
    (V('carl the world is gone'), 62.2, 3),
    (V('ai welcome crawler'), 67.0, 3),
    (V('ai crawler princess donut'), 72.5, 2),
    (V('ai welcome to the first floor'), 84.0, 3),
]

inputs = []; filt = []
for i, (p, st, g) in enumerate(stems):
    inputs += ['-i', p]
    filt.append('[%d:a]adelay=%d|%d,volume=%sdB[s%d]' % (i, int(st * 1000), int(st * 1000), g, i))
n = len(stems)
for j, (p, st, g) in enumerate(voices):
    inputs += ['-i', p]
    idx = n + j
    filt.append('[%d:a]aformat=sample_rates=%d:channel_layouts=stereo,loudnorm=I=-16:TP=-1.5:LRA=7,adelay=%d|%d,volume=%sdB[s%d]' % (idx, SR, int(st * 1000), int(st * 1000), g, idx))
tot = n + len(voices)
mix = ''.join('[s%d]' % i for i in range(tot)) + 'amix=inputs=%d:normalize=0:duration=longest,atrim=0:120,alimiter=limit=0.95[out]' % tot
fc = ';'.join(filt + [mix])
open(os.path.join(OUT, 'mix_filter.txt'), 'w').write(fc)
ff(inputs + ['-/filter_complex', os.path.join(OUT, 'mix_filter.txt'), '-map', '[out]', '-ar', str(SR), os.path.join(OUT, 'intro_mix.wav')])
print('mix ok', tot, 'layers')
