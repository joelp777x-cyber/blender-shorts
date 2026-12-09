#!/usr/bin/env python3
# Voz y subtítulos del short de Onoda, medidos línea por línea.
#
# Sintetiza cada frase de la locución con Piper por separado, mide su duración
# real con ffprobe, calcula cuándo empieza y termina cada frase en el video, y
# con esos tiempos exactos genera los subtítulos (bloques de 2-3 palabras,
# blancos con contorno negro, en el tercio inferior) y los quema en el video.
# Así los subtítulos coinciden con la voz en todo el video, sin retardo.
#
# Necesita antes: pip install piper-tts, el modelo en /tmp/voz.onnx,
# la locución en /tmp/locucion.txt y onoda-short/out/short.mp4 ya renderizado.
# Escribe: onoda-short/out/voz.mp3, onoda-short/out/subs.ass y
# onoda-short/out/short-con-voz.mp4.

import os, subprocess, sys

def run(cmd, **kw):
    subprocess.run(cmd, check=True, **kw)

def dur(p):
    return float(subprocess.check_output(
        ['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p],
        text=True).strip())

LINES = [l.strip() for l in open('/tmp/locucion.txt', encoding='utf-8') if l.strip()]
n = len(LINES)
if n < 5:
    sys.exit('la locución quedó vacía')

os.makedirs('/tmp/lineas', exist_ok=True)
crudo = []
for i, txt in enumerate(LINES, 1):
    src = f'/tmp/lineas/{i}.txt'
    with open(src, 'w', encoding='utf-8') as f:
        f.write(txt + '\n')
    wav = f'/tmp/lineas/{i}.wav'
    with open(src, 'rb') as fin:
        run(['piper', '--model', '/tmp/voz.onnx', '--output_file', wav], stdin=fin)
    crudo.append(dur(wav))

PAUSA = 0.38      # silencio entre frases, antes de ajustar la velocidad
OBJ = 37.4        # dónde debe terminar la voz dentro de un video de 40 s
T = sum(crudo) + PAUSA * (n - 1)
atempo = max(0.5, min(2.0, T / OBJ))

# la voz final: cada línea estirada y MEDIDA con ffprobe. atempo acelera, así
# que la duración real es crudo/atempo y no crudo*atempo: multiplicando, los
# subtítulos y el silencio se iban varios segundos largos.
# El filtro concat es más fiable que el concat demuxer, que cortó el final.
piezas, D = [], []
for i in range(n):
    a = f'/tmp/lineas/{i + 1}_a.wav'
    run(['ffmpeg', '-y', '-v', 'error', '-i', f'/tmp/lineas/{i + 1}.wav',
         '-filter:a', f'atempo={atempo:.4f}', '-ar', '22050', '-ac', '1', a])
    piezas.append(a)
    D.append(dur(a))
    if i < n - 1:
        piezas.append('/tmp/sil.wav')

# el silencio entre frases: reparte lo que sobra hasta los 37,4 s.
# Se genera aquí: antes se esperaba /tmp/sil.wav de otra corrida y fallaba.
P = max(0.12, (OBJ - sum(D)) / (n - 1)) if n > 1 else 0.0
run(['ffmpeg', '-y', '-v', 'error', '-f', 'lavfi',
     '-i', 'anullsrc=channel_layout=mono:sample_rate=22050', '-t', f'{P:.4f}',
     '/tmp/sil.wav'])

empieza, s = [], 0.0
for i in range(n):
    empieza.append(s)
    s += D[i] + P

args = []
for p in piezas:
    args += ['-i', p]
etiquetas = ''.join(f'[{i}:a]' for i in range(len(piezas)))
run(['ffmpeg', '-y', '-v', 'error', *args,
     '-filter_complex', f'{etiquetas}concat=n={len(piezas)}:v=0:a=1[vz]',
     '-map', '[vz]', '-ar', '44100', '/tmp/voz.wav'])
fin_voz = empieza[-1] + D[-1]
print(f'voz.wav: {dur("/tmp/voz.wav"):.2f} s (esperados {fin_voz:.2f})')
if abs(dur('/tmp/voz.wav') - fin_voz) > 1.0:
    sys.exit('la voz no cuadra con los tiempos medidos: revisar el concat')
run(['ffmpeg', '-y', '-v', 'error', '-i', '/tmp/voz.wav', '-ar', '44100', 'onoda-short/out/voz.mp3'])

# subtítulos: bloques de 2 palabras; una línea de 3 palabras va entera
def bloques(texto):
    w = texto.split()
    out, i = [], 0
    while i < len(w):
        queda = len(w) - i
        if queda == 3:
            out.append(' '.join(w[i:i + 3])); i += 3
        elif queda == 1:
            out.append(w[i]); i += 1
        else:
            out.append(' '.join(w[i:i + 2])); i += 2
    return out

def ts(t):
    t = max(0.0, t)
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f'{h}:{m:02d}:{s:05.2f}'

lineas_ass = []
for i, txt in enumerate(LINES):
    bs = bloques(txt)
    pesos = [len(b.split()) for b in bs]
    total = sum(pesos)
    a = empieza[i] + 0.05
    span = max(0.6, D[i] - 0.1)
    t = a
    for b, p in zip(bs, pesos):
        dc = span * p / total
        lineas_ass.append(f'Dialogue: 0,{ts(t)},{ts(min(t + dc - 0.03, a + span))},Caption,,0,0,0,,{b}')
        t += dc

ass = '''[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Caption,DejaVu Sans,76,&H00FFFFFF,&H000000FF,&H00141414,&H64000000,-1,0,0,0,100,100,0,0,1,7,1,2,80,80,560,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
''' + '\n'.join(lineas_ass) + '\n'
with open('onoda-short/out/subs.ass', 'w', encoding='utf-8') as f:
    f.write(ass)

# ambiente de selva muy bajo, debajo de la voz
run(['ffmpeg', '-y', '-v', 'error', '-f', 'lavfi', '-i', 'anoisesrc=color=pink:amplitude=0.010:duration=40',
     '-ar', '44100', '/tmp/amb.wav'])

# quemar los subtítulos en el video y mezclar: la voz se rellena hasta 40 s
# para que el audio no corte el video, y el ambiente queda debajo
run(['ffmpeg', '-y', '-v', 'error', '-i', 'onoda-short/out/short.mp4', '-i', 'onoda-short/out/voz.mp3',
     '-i', '/tmp/amb.wav', '-filter_complex',
     "[1:a]apad=whole_dur=40[v];[v][2:a]amix=inputs=2:duration=first:dropout_transition=0[a];[0:v]ass=onoda-short/out/subs.ass[v]",
     '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', '16', '-preset', 'medium',
     '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-shortest',
     'onoda-short/out/short-con-voz.mp4'])

print('=== TIEMPOS MEDIDOS (s de video → bloque de subtítulos) ===')
for i, txt in enumerate(LINES):
    print(f'{empieza[i]:6.2f} → {empieza[i] + D[i]:6.2f}  [{len(bloques(txt))} bloques]  {txt}')
print(f'atempo {atempo:.4f} · pausa entre frases {P:.2f} s · la voz termina en {empieza[-1] + D[-1]:.2f} s')
