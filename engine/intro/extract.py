"""Rebuild independent assets from the supplied 720x1280 30fps reel."""
import sys
if __package__:
    from .intezaar_sfx import write as write_effects
else:
    from intezaar_sfx import write as write_effects
from pathlib import Path
import cv2
import numpy as np

def extract(source):
    folder = Path(__file__).resolve().parents[2]/'templates'/'intezaar'
    cap = cv2.VideoCapture(str(source))
    if cap.get(cv2.CAP_PROP_FPS) != 30:
        raise ValueError('Expected 30 fps reference')
    for k in range(117):
        ok, frame = cap.read()
        if not ok or frame.shape != (1280,720,3):
            raise ValueError('Expected 720x1280 reference')
        if k == 35:
            for i,(l,r) in enumerate([(172,231),(232,380),(383,448),(452,548)]):
                ink = frame[619:661,l:r].max(2).astype(float)
                mask = np.clip((ink-14)*255/237,0,255).astype('uint8')
                cv2.imwrite(str(folder/f'word{i}.png'), mask)
        if any(a<=k<=b for a,b in [(10,12),(18,29),(44,45),(51,55),(73,79),(85,87),(101,110)]):
            # Fill only the title strip from the burn immediately above and below.
            patch = frame[614:666,164:556]
            f = np.linspace(0,1,52)[:,None,None]
            fill = (1-f)*patch[:1]+f*patch[-1:]
            edge = np.minimum(1,np.minimum(np.arange(392),np.arange(391,-1,-1))/8)[None,:,None]
            patch[:] = fill*edge + patch*(1-edge)
            cv2.imwrite(str(folder/f'burn{k}.png'),frame)
    cap.release()
    write_effects(folder/'intro.wav',source)

if __name__ == '__main__':
    extract(sys.argv[1])
