#!/usr/bin/env python3
"""Scale music.wav in a work folder (keeps the voice clearly on top before voice.py mix). usage: musicgain.py <work> <gain>"""
import sys, wave
import numpy as np
p = sys.argv[1].rstrip('/') + '/music.wav'
g = float(sys.argv[2])
w = wave.open(p); prm = w.getparams(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32); w.close()
y = np.clip(x * g, -32767, 32767).astype(np.int16)
o = wave.open(p, 'wb'); o.setparams(prm); o.writeframes(y.tobytes()); o.close()
print('music.wav x', g)
