"""ANTIDETECT VIP pack — pack local en clair pour le build SyraLine patché.

Chargé par SyraLine/lib/vip_premium.py quand la clé de licence est la clé
maîtresse ('antidetect' ou 'antidetect-…'). Même contrat que le pack chiffré
officiel : une fonction register(add) qui enregistre les modules VIP.

100% local, aucun réseau. Modules orientés antidétection pour vos propres
tests de collecte d'empreintes (fingerprinting).
"""
import hashlib
import json
import random
import secrets

CHROME_MAJORS = [126, 127, 128, 129, 130, 131]
WINDOWS_NT = ['10.0', '10.0', '10.0', '11.0']
MACOS = ['10_15_7', '13_5_2', '14_4_1', '15_1_0']
ANDROID = ['12', '13', '14', '15']
ANDROID_MODELS = ['SM-S918B', 'SM-A546B', 'Pixel 8', 'Pixel 7a', 'SM-G991B',
                  'Pixel 6', 'SM-S711B', 'M2101K6G']
IPHONE_IOS = ['16_6', '17_1', '17_4', '17_5', '18_1']
SCREENS = [(1920, 1080), (2560, 1440), (1366, 768), (1440, 900), (1536, 864),
           (1600, 900), (1280, 720), (3840, 2160), (1680, 1050), (1280, 1024)]
DPERS = [1, 1.25, 1.5, 2]
COLOR_DEPTHS = [24, 32]
TIMEZONES = [('Europe/Paris', 60), ('Europe/London', 0), ('Europe/Berlin', 60),
             ('America/New_York', -300), ('America/Chicago', -360),
             ('America/Los_Angeles', -480), ('Asia/Tokyo', 540),
             ('Australia/Sydney', 600), ('Europe/Madrid', 60), ('UTC', 0)]
LANGS = ['en-US', 'fr-FR', 'en-GB', 'de-DE', 'es-ES', 'pt-BR', 'it-IT', 'en-CA']
PLATFORMS_DESKTOP = ['Win32', 'Win32', 'MacIntel', 'Linux x86_64']
GPU_PAIRS = [
    ('Google Inc. (NVIDIA)', 'ANGLE (NVIDIA, NVIDIA GeForce RTX 3060 Direct3D11 vs_5_0 ps_5_0, D3D11)'),
    ('Google Inc. (NVIDIA)', 'ANGLE (NVIDIA, NVIDIA GeForce RTX 4070 Direct3D11 vs_5_0 ps_5_0, D3D11)'),
    ('Google Inc. (AMD)', 'ANGLE (AMD, AMD Radeon RX 6600 Direct3D11 vs_5_0 ps_5_0, D3D11)'),
    ('Google Inc. (Intel)', 'ANGLE (Intel, Intel(R) UHD Graphics 630 Direct3D11 vs_5_0 ps_5_0, D3D11)'),
    ('Google Inc. (Intel)', 'ANGLE (Intel, Intel(R) Iris(R) Xe Graphics Direct3D11 vs_5_0 ps_5_0, D3D11)'),
    ('Google Inc. (Apple)', 'ANGLE (Apple, ANGLE Metal Renderer: Apple M1, Unspecified Version)'),
    ('Google Inc. (Apple)', 'ANGLE (Apple, ANGLE Metal Renderer: Apple M2 Pro, Unspecified Version)'),
]
CPU_MODELS = ['Intel(R) Core(TM) i5-10400 CPU @ 2.90GHz', 'Intel(R) Core(TM) i7-9700K CPU @ 3.60GHz',
              'Intel(R) Core(TM) i7-11700 CPU @ 2.50GHz', 'AMD Ryzen 5 3600 6-Core Processor',
              'AMD Ryzen 7 5800X 8-Core Processor', 'Apple M1', 'Apple M2']
CORES = [2, 4, 6, 8, 12, 16, 24]
MEMS = [4, 8, 16, 32]


def _chrome_version(rng):
    major = rng.choice(CHROME_MAJORS)
    build = rng.randint(6200, 6980)
    return f'{major}.0.{build}.{rng.randint(60, 220)}'


def _user_agent(rng):
    kind = rng.random()
    if kind < 0.45:  # Windows desktop
        nt = rng.choice(WINDOWS_NT)
        return (f'Mozilla/5.0 (Windows NT {nt}; Win64; x64) AppleWebKit/537.36 '
                f'(KHTML, like Gecko) Chrome/{_chrome_version(rng)} Safari/537.36'), 'Win32'
    if kind < 0.60:  # macOS desktop
        return (f'Mozilla/5.0 (Macintosh; Intel Mac OS X {rng.choice(MACOS)}) AppleWebKit/537.36 '
                f'(KHTML, like Gecko) Chrome/{_chrome_version(rng)} Safari/537.36'), 'MacIntel'
    if kind < 0.70:  # Linux desktop
        return (f'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 '
                f'(KHTML, like Gecko) Chrome/{_chrome_version(rng)} Safari/537.36'), 'Linux x86_64'
    if kind < 0.85:  # Android mobile
        model = rng.choice(ANDROID_MODELS)
        return (f'Mozilla/5.0 (Linux; Android {rng.choice(ANDROID)}; {model}) AppleWebKit/537.36 '
                f'(KHTML, like Gecko) Chrome/{_chrome_version(rng)} Mobile Safari/537.36'), 'Linux armv8l'
    # iPhone (Safari)
    ios = rng.choice(IPHONE_IOS).replace('_', '.')
    return (f'Mozilla/5.0 (iPhone; CPU iPhone OS {rng.choice(IPHONE_IOS)} like Mac OS X) '
            f'AppleWebKit/605.1.15 (KHTML, like Gecko) Version/{ios.split(".")[0]} '
            f'Mobile/15E148 Safari/604.1'), 'iPhone'


def _fingerprint(rng):
    user_agent, platform = _user_agent(rng)
    width, height = rng.choice(SCREENS)
    dpr = rng.choice(DPERS)
    tz_name, tz_offset = rng.choice(TIMEZONES)
    gpu_vendor, gpu_renderer = rng.choice(GPU_PAIRS)
    profile = {
        'user_agent': user_agent,
        'platform': platform,
        'screen': {'width': width, 'height': height,
                   'avail_width': width, 'avail_height': height - rng.choice([0, 40, 48, 60]),
                   'color_depth': rng.choice(COLOR_DEPTHS), 'device_pixel_ratio': dpr},
        'language': rng.choice(LANGS),
        'timezone': {'name': tz_name, 'offset_minutes': tz_offset},
        'hardware': {'concurrency': rng.choice(CORES), 'device_memory_gb': rng.choice(MEMS),
                     'cpu_model': rng.choice(CPU_MODELS), 'touch_points': 0 if 'iPhone' not in platform and 'armv8l' not in platform else 5},
        'webgl': {'vendor': gpu_vendor, 'renderer': gpu_renderer},
        'noise': {'canvas': round(rng.uniform(-0.01, 0.01), 6),
                  'audio': round(rng.uniform(-0.0001, 0.0001), 8),
                  'webgl_hash_shift': rng.randint(1, 63)},
        'privacy': {'webdriver': False, 'do_not_track': rng.choice([None, '1']),
                    'plugins_length': rng.choice([0, 3, 5])},
    }
    return profile


def _int_or(value, default, low, high):
    raw = str(value or '').strip()
    if not raw:
        return default
    try:
        count = int(raw)
    except ValueError:
        raise ValueError(f'Nombre requis entre {low} et {high} / Number required between {low} and {high}')
    if not low <= count <= high:
        raise ValueError(f'Nombre requis entre {low} et {high} / Number required between {low} and {high}')
    return count


def antidetect_fingerprint(value):
    """Génère N profils d'empreinte navigateur cohérents (UA, écran, GPU...)."""
    count = _int_or(value, 1, 1, 20)
    rng = random.SystemRandom()
    profiles = [_fingerprint(rng) for _ in range(count)]
    if count == 1:
        profiles = profiles[0]
    return json.dumps(profiles, indent=2, ensure_ascii=False)


def fingerprint_id(value):
    """Empreinte déterministe : la même graine renvoie toujours le même profil."""
    seed = str(value or '').strip() or secrets.token_hex(8)
    rng = random.Random(seed)
    profile = _fingerprint(rng)
    blob = json.dumps(profile, sort_keys=True, separators=(',', ':')).encode('utf-8')
    return json.dumps({'seed': seed,
                       'fingerprint_id': hashlib.sha256(blob).hexdigest(),
                       'profile': profile}, indent=2, ensure_ascii=False)


def user_agent_forge(value):
    """User-Agent aléatoire, ou filtré par plateforme : windows/mac/linux/mobile."""
    key = str(value or '').strip().lower()
    rng = random.SystemRandom()
    pools = {'windows': ('w',), 'mac': ('m',), 'macos': ('m',), 'linux': ('l',),
             'mobile': ('a', 'i'), 'android': ('a',), 'iphone': ('i',), 'ios': ('i',)}
    picks = pools.get(key)
    if picks is None:
        ua, platform = _user_agent(rng)
    else:
        while True:
            ua, platform = _user_agent(rng)
            if platform.startswith('iPhone') and 'i' in picks:
                break
            if platform.startswith('Linux armv8l') and 'a' in picks:
                break
            if platform == 'MacIntel' and 'm' in picks:
                break
            if platform == 'Win32' and 'w' in picks:
                break
            if platform == 'Linux x86_64' and 'l' in picks:
                break
    return json.dumps({'user_agent': ua, 'platform': platform}, indent=2, ensure_ascii=False)


def header_shuffler(value):
    """En-têtes HTTP cohérents avec une empreinte générée (sec-ch-ua, UA...)."""
    count = _int_or(value, 1, 1, 10)
    rng = random.SystemRandom()
    sets = []
    for _ in range(count):
        ua, platform = _user_agent(rng)
        if 'Chrome/' in ua:
            major = ua.split('Chrome/')[1].split('.')[0]
            chromium = f'"Chromium";v="{major}", "Google Chrome";v="{major}", "Not?A_Brand";v="99"'
        else:
            chromium = '"Not?A_Brand";v="99"'
        tz_name, _ = rng.choice(TIMEZONES)
        lang = rng.choice(LANGS)
        sets.append({
            'User-Agent': ua,
            'sec-ch-ua': chromium,
            'sec-ch-ua-mobile': '?1' if ('Mobile' in ua or 'iPhone' in ua) else '?0',
            'sec-ch-ua-platform': ('"Android"' if 'armv8l' in platform else
                                   '"iOS"' if 'iPhone' in platform else
                                   '"macOS"' if platform == 'MacIntel' else
                                   '"Linux"' if 'x86_64' in platform else '"Windows"'),
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8',
            'Accept-Language': f'{lang},{lang.split("-")[0]};q=0.9,en;q=0.7',
            'Upgrade-Insecure-Requests': '1',
        })
    return json.dumps(sets[0] if count == 1 else sets, indent=2, ensure_ascii=False)


def register(add):
    entries = [
        ('OSINT', 'Antidetect Fingerprint',
         'Profils d\'empreinte navigateur cohérents (UA, GPU, écran, fuseau)',
         'Coherent browser fingerprint profiles (UA, GPU, screen, timezone)',
         'Nombre 1–20 (vide = 1) / Count 1–20 (empty = 1)', antidetect_fingerprint),
        ('OSINT', 'Fingerprint ID',
         'Empreinte déterministe + identifiant SHA-256',
         'Deterministic fingerprint + SHA-256 ID',
         'Graine / Seed (vide = aléatoire)', fingerprint_id),
        ('Website', 'User-Agent Forge',
         'User-Agent aléatoire ou filtré (windows/mac/linux/mobile)',
         'Random or filtered User-Agent (windows/mac/linux/mobile)',
         'Vide = aléatoire / Empty = random', user_agent_forge),
        ('Website', 'Header Shuffler',
         'En-têtes HTTP cohérents avec une empreinte (sec-ch-ua...)',
         'HTTP headers coherent with a fingerprint (sec-ch-ua...)',
         'Nombre 1–10 (vide = 1) / Count 1–10 (empty = 1)', header_shuffler),
    ]
    for entry in entries:
        add(*entry)
