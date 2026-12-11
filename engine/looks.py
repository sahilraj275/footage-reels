"""Aesthetic colour grades for Footage Reels. grade(x, look, rng) with x = float32 RGB 0-1 (H, W, 3).

Each look is a film-style chain:
  hue-selective colour (olive greens, teal blues, warm skin/sunset kept), saturation, tone curve (soft S + highlight
  roll-off), matte lift (faded blacks), split tone (tinted shadows / highlights), halation (warm glow round bright
  lights, like real film), soft bloom, vignette, luminance-dependent fine grain.
"""
import numpy as np, cv2

LOOKS = {
    # warm Kodak-Portra feel: creamy highlights, soft faded blacks, olive greens, gentle red halation
    "film_warm": dict(sat=0.86, green_sat=0.55, green_shift=-18, blue_shift=-12, blue_sat=0.8,
                      contrast=0.36, lift=0.06, lift_tint=(0.03, 0.01, -0.01), knee=0.68,
                      sh_tint=(-0.02, 0.012, 0.03), hi_tint=(0.06, 0.025, -0.06),
                      halation=0.38, bloom=0.10, vignette=0.30, grain=0.022, exposure=0.0),
    # pastel / dreamy: strong fade, low contrast, pink-lilac shadows, cream highlights, big soft bloom
    "faded_dream": dict(sat=0.72, green_sat=0.45, green_shift=-10, blue_shift=8, blue_sat=0.7,
                        contrast=0.10, lift=0.12, lift_tint=(0.03, 0.01, 0.015), knee=0.66,
                        sh_tint=(0.025, 0.0, 0.02), hi_tint=(0.05, 0.03, -0.02),
                        halation=0.18, bloom=0.20, vignette=0.18, grain=0.018, exposure=0.03),
    # moody cinema: deeper contrast, teal shadows, amber highlights, matte blacks, heavier vignette
    "moody_cinema": dict(sat=0.90, green_sat=0.40, green_shift=25, blue_shift=-20, blue_sat=0.85,
                         contrast=0.55, lift=0.05, lift_tint=(-0.01, 0.02, 0.03), knee=0.70,
                         sh_tint=(-0.05, 0.02, 0.055), hi_tint=(0.06, 0.02, -0.06),
                         halation=0.22, bloom=0.08, vignette=0.42, grain=0.024, exposure=-0.03),
    # the grade the first delivery used (for comparison)
    "current": None,
}

_cache = {}


def _vig(h, w):
    k = (h, w)
    if k not in _cache:
        yy, xx = np.mgrid[0:h, 0:w]
        _cache[k] = (((xx - w / 2) / (w * 0.72)) ** 2 + ((yy - h / 2) / (h * 0.72)) ** 2).astype(np.float32)
    return _cache[k]


def _blur(x, sigma):
    """big blur done at quarter size (fast)."""
    h, w = x.shape[:2]
    s = cv2.resize(x, (w // 4, h // 4), interpolation=cv2.INTER_AREA)
    s = cv2.GaussianBlur(s, (0, 0), sigma / 4)
    return cv2.resize(s, (w, h), interpolation=cv2.INTER_LINEAR)


def current(x, rng):
    h, w = x.shape[:2]
    g = x.mean(2, keepdims=True)
    x = g + (x - g) * 0.88
    x = np.clip(x, 0, 1); x = x * x * (3 - 2 * x) * 0.35 + x * 0.65
    v = 1 - 0.28 * _vig(h, w) * (0.72 / 0.75) ** 2
    return x * v[..., None] + rng.normal(0, 0.018, (h // 2, w // 2, 1)).repeat(2, 0).repeat(2, 1)


def grade(x, look, rng):
    p = LOOKS[look]
    if p is None:
        return current(x, rng)
    h, w = x.shape[:2]
    x = np.clip(x * (1 + p["exposure"]), 0, 1).astype(np.float32)

    # hue-selective colour (cv2 float HSV: H 0-360, S/V 0-1)
    hsv = cv2.cvtColor(x, cv2.COLOR_RGB2HSV)
    H, S = hsv[..., 0], hsv[..., 1]
    def band(c, wdt):
        d = np.abs((H - c + 180) % 360 - 180)
        return np.clip(1 - d / wdt, 0, 1)
    gr, bl, pu = band(110, 50), band(215, 45), band(272, 45)
    H += gr * p["green_shift"] + bl * p["blue_shift"] - pu * 45      # purples pulled to blue (one palette)
    S *= p["sat"] * (1 - gr * (1 - p["green_sat"])) * (1 - bl * (1 - p["blue_sat"])) * (1 - pu * 0.35)
    hsv[..., 0] = H % 360
    x = cv2.cvtColor(hsv, cv2.COLOR_HSV2RGB)

    # tone: soft S-curve + highlight roll-off
    s = x * x * (3 - 2 * x)
    x = x + (s - x) * p["contrast"]
    k = p["knee"]
    hi = x > k
    x[hi] = k + (1 - k) * np.tanh((x[hi] - k) / (1 - k))

    # split tone by luminance
    L = (x @ np.array([0.2126, 0.7152, 0.0722], np.float32))[..., None]
    sh, hl = (1 - L) ** 2, L ** 2
    x = x + sh * np.array(p["sh_tint"], np.float32) + hl * np.array(p["hi_tint"], np.float32)

    # halation (warm glow round the brightest lights) + soft bloom
    if p["halation"]:
        m = np.clip((L - 0.72) / 0.28, 0, 1)
        glow = _blur(m[..., 0], 30)[..., None]
        x = x + glow * p["halation"] * np.array([1.0, 0.42, 0.18], np.float32)
    if p["bloom"]:
        b = _blur(x, 40)
        x = 1 - (1 - x) * (1 - b * p["bloom"])          # screen

    # matte: lift the blacks (faded film), slightly tinted
    lift = p["lift"] + np.array(p["lift_tint"], np.float32) * 0.5
    x = lift + x * (1 - lift)

    # vignette + grain (stronger in the mids, as film)
    x = x * (1 - p["vignette"] * _vig(h, w))[..., None]
    n = rng.normal(0, 1, (h // 2, w // 2)).astype(np.float32)
    n = cv2.resize(n, (w, h), interpolation=cv2.INTER_LINEAR) * 0.7 + rng.normal(0, 0.5, (h, w)).astype(np.float32) * 0.5
    L = np.clip(x.mean(2, keepdims=True), 0, 1)
    x = x + n[..., None] * p["grain"] * (0.5 + 2 * L * (1 - L))
    return x
