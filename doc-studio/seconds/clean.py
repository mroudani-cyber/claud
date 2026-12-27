"""aud/qw/bin/python clean.py — every new take through the microphone chain → out/vo/m_ID_SEED.wav"""
import numpy as np,sys;from pathlib import Path;from concurrent.futures import ProcessPoolExecutor;from mic import mic
V=Path(__file__).resolve().parent/'out/vo';T=np.array(eval((V.parent.parent/'assets/tone.txt').read_text()))
def go(f): mic(f,V/f'm_{f.name}',T)
if __name__=='__main__':
    F=[f for f in V.glob('[a-h][0-9]_[0-9].wav') if not (V/f'm_{f.name}').exists()]
    with ProcessPoolExecutor(3) as e: list(e.map(go,F))
    print(len(F),'cleaned')
