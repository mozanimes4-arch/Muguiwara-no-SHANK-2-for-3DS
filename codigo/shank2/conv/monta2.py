# Monta o CIA do Shank 2. monta2.py <shank.elf> <saida.cia> <makerom.exe> <pasta de trabalho>
import sys, os, subprocess, shutil, struct, hashlib
B = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')+'/../3ds'; X = B+'/../gerado/3ds/dados'; elf, sai, mk, tr = sys.argv[1:5]; F = [str(i) for i in range(1, 9)]
L = [f+'.pak' for f in F]+['anims.pak', 'dados.bin', 'imagens.pak', 'personagens.pak', 'sons.pak', 'baixo_pt.bin', 'baixo_en.bin']+['cenas/'+c for c in sorted(os.listdir(X+'/cenas'))]
R = tr+'/romfs'; quer = {os.path.normpath(R+'/dados/'+f) for f in L}
for r, _, q in os.walk(R):
    for f in q:
        if os.path.normpath(r+'/'+f) not in quer: sys.exit('ficheiro a mais em '+r+': '+f)
for f in L:
    b = R+'/dados/'+f; os.makedirs(os.path.dirname(b), exist_ok=True)
    if os.path.exists(b) and not os.path.samefile(X+'/'+f, b): os.remove(b)
    if not os.path.exists(b): os.link(X+'/'+f, b)      # ligacao: nao ocupa espaco outra vez
S = '''ControlMemory QueryMemory ExitProcess GetProcessAffinityMask SetProcessAffinityMask GetProcessIdealProcessor SetProcessIdealProcessor CreateThread ExitThread SleepThread GetThreadPriority SetThreadPriority GetThreadAffinityMask SetThreadAffinityMask GetThreadIdealProcessor SetThreadIdealProcessor GetCurrentProcessorNumber Run CreateMutex ReleaseMutex CreateSemaphore ReleaseSemaphore CreateEvent SignalEvent ClearEvent CreateTimer SetTimer CancelTimer ClearTimer CreateMemoryBlock MapMemoryBlock UnmapMemoryBlock CreateAddressArbiter ArbitrateAddress CloseHandle WaitSynchronization1 WaitSynchronizationN SignalAndWait DuplicateHandle GetSystemTick GetHandleInfo GetSystemInfo GetProcessInfo GetThreadInfo ConnectToPort SendSyncRequest1 SendSyncRequest2 SendSyncRequest3 SendSyncRequest4 SendSyncRequest OpenProcess OpenThread GetProcessId GetProcessIdOfThread GetThreadId GetResourceLimit GetResourceLimitLimitValues GetResourceLimitCurrentValues GetThreadContext Break OutputDebugString'''.split()
D = dict(ac=0x24, am=0x15, boss=0x34, camera=0x16, cecd=0x26, cfg=0x17, csnd=0x27, dsp=0x1a, friends=0x32, gsp=0x1c, hid=0x1d, http=0x29, ir=0x33, mic=0x20, ndm=0x2b, news=0x35, nwm=0x2d, ptm=0x22, socket=0x2e, ssl=0x2f)
t = open(B+'/motor/shank.rsf', encoding='utf-8').read().replace('@@SVC@@', '\n'.join('   %s: %d' % (n, i+1) for i, n in enumerate(S))).replace('@@DEP@@', '\n'.join('   %s: 0x000401300000%02x02' % (n, v) for n, v in D.items()))
open(tr+'/shank.rsf', 'w', newline='\n').write(t)
r = subprocess.run([mk, '-f', 'cia', '-o', sai, '-elf', elf, '-rsf', tr+'/shank.rsf', '-icon', B+'/../arte/jogo.smdh', '-banner', B+'/../arte/jogo.bnr', '-exefslogo', '-target', 't', '-major', '2', '-minor', '7', '-micro', '0', '-DROMFS='+R], capture_output=True, text=True); print(r.stdout[-1500:], r.stderr[-1500:]); 
if r.returncode or not os.path.exists(sai): sys.exit('makerom falhou')
print(len(L), 'ficheiros dentro;', os.path.getsize(sai) >> 20, 'MB')
