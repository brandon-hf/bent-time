"""Draw the glowing hum waveform. Raw RGB frames go to stdout."""
import sys
import numpy as np
import soundfile as sf
from scipy.ndimage import gaussian_filter, zoom

FRAMES, SIZE, BARS = 225, 1080, 54
TOP, BOTTOM = 300, 780
PITCH = 16.5
TINT = np.array([1, .22, .10], np.float32)

audio, _ = sf.read(sys.argv[1])
if audio.ndim > 1:
    audio = audio.mean(1)
level = np.array([np.sqrt((part ** 2).mean()) for part in np.array_split(audio, BARS)])
level = (level / level.max()) ** .75
yy, xx = np.mgrid[TOP:BOTTOM, 0:SIZE].astype(np.float32)
left = SIZE / 2 - PITCH * (BARS - 1) / 2

for frame in range(FRAMES):
    playhead = frame / FRAMES * BARS
    lit = np.zeros((BOTTOM - TOP, SIZE), np.float32)
    dim = np.zeros_like(lit)
    for bar in range(BARS):
        x = left + bar * PITCH
        height = 8 + 190 * level[bar]
        age = playhead - bar
        if age > 0:
            height *= 1 + .22 * np.exp(-age / 1.6)
        a, b = int(x - 8), int(x + 9)
        distance = np.hypot(xx[:, a:b] - x, np.maximum(abs(yy[:, a:b] - SIZE / 2) - height / 2, 0))
        shape = np.clip(5 - distance, 0, 1)
        lit[:, a:b] = np.maximum(lit[:, a:b], shape * np.clip(age, 0, 1))
        dim[:, a:b] = np.maximum(dim[:, a:b], shape)
    small = lit[::4, ::4]
    glow = zoom(gaussian_filter(small, 9), 4, order=1) * 1.5 + zoom(gaussian_filter(small, 2.5), 4, order=1) * .5
    color = glow[..., None] * TINT * .75 + lit[..., None] * (.45 + .55 * TINT) + (dim * (1 - lit))[..., None] * .16
    image = np.zeros((SIZE, SIZE, 3), np.uint8)
    image[TOP:BOTTOM] = (np.clip(color, 0, 1) * 255).astype(np.uint8)
    sys.stdout.buffer.write(image.tobytes())
