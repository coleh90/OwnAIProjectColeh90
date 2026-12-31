# The sat-nav's voice in the game: how to put it in, change it, and what to do if it stays silent

`round4/install/install_r4.py ... do 7` does the first two steps. By hand:

1. Beside `sound_r2.py`: `nav_voice_r1.py`, `voice_C.zip`, and `voice_C.json` from `round4/names/` (the street names put right; the sounds are the same).
2. Two lines in `sound_r2.py`: `import nav_voice_r1 as NV` under `import sound_r1 as R1`, and in `_tick`, before `if S['t'] < STEP: return`: `NV.tick(sys.modules[__name__], w, own, dt)`.
3. Once in the editor, not while playing: `import nav_voice_r1 as V; V.prepare()`. It brings in 1,366 short sounds as `T5_nvC_0000` and so on, a hundred at a time. If it is interrupted, call it again: what is there stays. It must end with "all there".

**Another voice.** Put `voice_A.zip` here and `voice_A.json` from `round4/names/` beside it, then once in the editor `V.prepare('A')`, and `V.voice('A')`. B in the same way. `V.voice('C')` goes back, `V.voice(None)` makes it silent. The choice stays for the next game (`nav_voice.json`).

**If the editor doesn't take the FLAC files** (it says "not imported"): turn them into WAV, outside Unreal, and call `prepare()` again. It looks in the folder `voice_C_files` beside the script for `T5_nvC_0000.wav` first:
```
python -c "import zipfile, os, subprocess as s; z = zipfile.ZipFile('voice_C.zip'); os.makedirs('voice_C_files', exist_ok=True); [(z.extract(n, 'voice_C_files'), s.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', 'voice_C_files/' + n, 'voice_C_files/T5_nvC_%s.wav' % n[:4]], check=True)) for n in z.namelist() if n.endswith('.flac')]"
```
It needs `ffmpeg` and takes some minutes.

**If it stays silent:** `print(V.status())` in the Output Log's Python line says which voice it has, how many pieces it has said, how many it had no sound for, and whether it has fallen silent after faults. N switches it off together with the other sounds. **Too loud or too soft over the motor:** `LOUD` in `nav_voice_r1.py`, 75 now; 5 more is clearly louder.

Nobody has heard it in Unreal yet. Tested with a stand-in: `python3 test_nav_voice.py` (drives with the real `nav_r3.py`; every sentence comes out in full, none over another, silence when he gets out).
