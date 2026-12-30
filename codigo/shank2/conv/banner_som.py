"""Tres segundos de uma musica do jogo para o banner do menu HOME. banner_som.py <sons.pak> <nome> <saida.wav>   (precisa do ffmpeg)"""
import sys, struct, subprocess, wave, numpy as np
P, N, S = sys.argv[1:4]; f = open(P, 'rb'); _, n, ini, _ = struct.unpack('<4sIII', f.read(16)); R = {}
for _ in range(n): r = struct.unpack('<44sIIIHHI', f.read(64)); R[r[0].split(b'\0')[0].decode()] = r[1:]
pos, bl, am, ch, fr, _ = R[N]; f.seek(ini + pos); d = f.read(min(bl, 4000) * 1024); sp = (1024 - 4 * ch) * 8 // (4 * ch) + 1
w = struct.pack('<4sI4s4sIHHIIHHHHI', b'RIFF', 48 + len(d), b'WAVE', b'fmt ', 20, 17, ch, fr, fr * 1024 // sp, 1024, 4, 2, sp, 0)[:-4] + b'data' + struct.pack('<I', len(d)) + d
a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-f', 'wav', '-i', '-', '-ac', '2', '-ar', '22050', '-f', 's16le', '-'], input=w, capture_output=True, check=True).stdout, '<i2').reshape(-1, 2).astype(float)
q = 22050 // 4; m = int(2.9 * 22050); v = [np.sqrt((a[i:i + q] ** 2).mean()) for i in range(0, max(1, len(a) - m), q)]; k = next((i for i in range(1, len(v)) if v[i] > .5 * max(v)), 0) * q
b = a[k:k + m].copy(); b *= .7 * 32767 / max(1, abs(b).max()); b[:400] *= np.linspace(0, 1, 400)[:, None]; b[-8000:] *= np.linspace(1, 0, 8000)[:, None]
o = wave.open(S, 'wb'); o.setnchannels(2); o.setsampwidth(2); o.setframerate(22050); o.writeframes(b.astype('<i2').tobytes()); o.close(); print('banner', N, round(k / 22050, 1), 's')
