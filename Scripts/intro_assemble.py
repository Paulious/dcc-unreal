import subprocess, os, sys
FF = r'C:\Users\Paul.Clephan\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg.Essentials_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-essentials_build\bin\ffmpeg.exe'
ROOT = sys.argv[1]            # frames root e.g. D:/Projects/DCC-Unreal/Intro/final
W, H = int(sys.argv[2]), int(sys.argv[3])
OUTFILE = sys.argv[4]
AUDIO = r'D:\Projects\DCC-Unreal\Intro\audio\intro_mix.wav'
WORK = r'D:\Projects\DCC-Unreal\Intro\work'
os.makedirs(WORK, exist_ok=True)
FPS = 30
S = H / 1080.0
GEO = 'C\\:/Windows/Fonts/georgia.ttf'
GEOB = 'C\\:/Windows/Fonts/georgiab.ttf'
CON = 'C\\:/Windows/Fonts/consola.ttf'
IMP = 'C\\:/Windows/Fonts/impact.ttf'

shots = [  # name, seconds, trim_to, fade_in, fade_out
    ('S1_Street', 12, None, 1.0, 0.5),
    ('S2_Doorway', 18, None, 0.5, 0.5),
    ('S3_Window', 15, 13.8, 0.5, 0.0),
    ('S4_Collapse', 20, None, 0.0, 0.6),
    ('S5_Wasteland', 15, None, 0.6, 0.6),
    ('S6_Gate', 20, None, 0.6, 0.0),
    ('S7_Run', 15, None, 0.0, 0.0),
]
inputs = []; f = []
labels = []
idx = 0
for name, secs, trim, fi, fo in shots:
    d = os.path.join(ROOT, name)
    inputs += ['-framerate', str(FPS), '-start_number', '4', '-i', os.path.join(d, 'f.%04d.png')]
    dur = trim or secs
    chain = '[%d:v]scale=%d:%d,tpad=start_mode=clone:start_duration=%.4f,trim=duration=%.3f,setpts=PTS-STARTPTS' % (idx, W, H, 4 / FPS, dur)
    if fi: chain += ',fade=t=in:st=0:d=%.2f' % fi
    if fo: chain += ',fade=t=out:st=%.2f:d=%.2f' % (dur - fo, fo)
    if name == 'S7_Run':
        chain += ',fade=t=out:st=%.2f:d=1.3:color=white' % (dur - 1.3)
    chain += ',format=yuv420p[v%d]' % idx
    f.append(chain); labels.append('[v%d]' % idx); idx += 1
    if name == 'S3_Window':   # hard cut to black after the window (she is never shown)
        f.append('color=c=black:s=%dx%d:r=%d:d=%.2f,format=yuv420p[vb]' % (W, H, FPS, 15 - 13.8 + 0.0))
        labels.append('[vb]')
# title: white -> black, then cards
f.append('color=c=white:s=%dx%d:r=%d:d=5,fade=t=out:st=0.15:d=1.4,format=yuv420p[vt]' % (W, H, FPS)); labels.append('[vt]')
f.append(''.join(labels) + 'concat=n=%d:v=1:a=0[cat]' % len(labels))

def card(inp, outp, text, font, size, y, t0, t1, color='white', spacing=0, fade=0.7, box=False):
    a = "if(lt(t\\,%.2f)\\,0\\,if(lt(t\\,%.2f)\\,(t-%.2f)/%.2f\\,if(lt(t\\,%.2f)\\,1\\,if(lt(t\\,%.2f)\\,(%.2f-t)/%.2f\\,0))))" % (t0, t0 + fade, t0, fade, t1 - fade, t1, t1, fade)
    return "[%s]drawtext=fontfile='%s':text='%s':fontsize=%d:fontcolor=%s:x=(w-text_w)/2:y=%s:alpha='%s':shadowcolor=black@0.8:shadowx=2:shadowy=2[%s]" % (inp, font, text, int(size * S), color, y, a, outp)

cards = [
    ('An ordinary street.', GEO, 44, 'h*0.80', 3.0, 8.5, 'white@0.9'),
    ('Carl.', GEOB, 54, 'h*0.80', 14.0, 19.0, 'white'),
    ('And Princess Donut.', GEOB, 54, 'h*0.80', 19.6, 25.0, 'white'),
    ('[ NEW MESSAGE ]', CON, 34, 'h*0.34', 66.0, 70.5, '0x7FE8FF'),
    ('WELCOME, CRAWLER.', CON, 56, 'h*0.43', 66.8, 71.0, '0xCFF6FF'),
    ('FLOOR ONE', GEOB, 96, 'h*0.27', 85.0, 91.0, 'white'),
    ('DUNGEON CRAWLER CARL', IMP, 120, 'h*0.40', 116.4, 121.0, 'white'),
    ('A PRIVATE CRAWL', GEO, 40, 'h*0.58', 117.0, 121.0, 'white'),
]
prev = 'cat'
for i, (txt, font, size, y, t0, t1, col) in enumerate(cards):
    f.append(card(prev, 'c%d' % i, txt, font, size, y, t0, t1, col))
    prev = 'c%d' % i
bars = int(138 * S)
f.append("[%s]noise=alls=6:allf=t,drawbox=x=0:y=0:w=iw:h=%d:color=black:t=fill,drawbox=x=0:y=ih-%d:w=iw:h=%d:color=black:t=fill,fade=t=out:st=118.8:d=1.2,format=yuv420p[vout]" % (prev, bars, bars, bars))
script = os.path.join(WORK, 'assemble_filter.txt')
open(script, 'w').write(';\n'.join(f))
cmd = [FF, '-y', '-hide_banner', '-loglevel', 'error'] + inputs + ['-i', AUDIO, '-/filter_complex', script,
       '-map', '[vout]', '-map', '%d:a' % len(shots), '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-maxrate', '30M', '-bufsize', '60M', '-pix_fmt', 'yuv420p',
       '-c:a', 'aac', '-b:a', '256k', '-t', '120', '-movflags', '+faststart', OUTFILE]
r = subprocess.run(cmd, capture_output=True, text=True)
print('rc', r.returncode, r.stderr[-1500:])
