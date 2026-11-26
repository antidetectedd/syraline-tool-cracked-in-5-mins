"""Smoke test du patch ANTIDETECT — 100% hors-ligne (aucune requête externe)."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'SyraLine'))

from lib import license as lic          # noqa: E402
from lib import license_state as state  # noqa: E402

results = []


def check(label, cond, detail=''):
    results.append((label, bool(cond), str(detail)))


# 1. La clé maîtresse est acceptée (cassee, avec espaces) — hors-ligne
r = lic.activate('  ANTIDETECT  ')
check('activate("  ANTIDETECT  ") -> ok', r.get('ok') is True, json.dumps(r, ensure_ascii=False))

# 2. État persistant : clé antidetect, expiration vide = à vie
st = state.load_state()
check('state saved, lifetime expiry',
      str(st.get('key', '')).lower().startswith('antidetect') and str(st.get('expires', '')) == '',
      f"key={st.get('key')!r} expires={st.get('expires')!r} backend={st.get('backend')!r}")

# 3. validate() hors-ligne → ok (pas de réseau)
v = lic.validate(state.load_state())
check('validate() offline -> ok', v.get('ok') is True, json.dumps(v, ensure_ascii=False))

# 4. Grâce permanente (jamais désactivée au démarrage)
check('within_grace() permanent', state.within_grace(state.load_state()) is True)

# 5. Une clé quelconque ne passe PAS par la branche locale
check('non-master key rejected locally', not lic._is_master_key('wrongkey-1234'))

# 6. Les clés générées par le keygen sont acceptées
import antidetect_keygen  # noqa: E402
check('keygen output accepted', lic._is_master_key(antidetect_keygen.generate_key()),
      antidetect_keygen.generate_key())

# 7. Le pack VIP local se charge
from lib.vip_premium import load_premium_tools  # noqa: E402
tools = load_premium_tools()
check('premium pack loaded', len(tools) >= 4,
      f'{len(tools)} modules: ' + ', '.join(f'{t.category}/{t.name}' for t in tools))

# 8. Chaque module VIP s'exécute réellement
for tool in tools:
    try:
        feed = 'seed-test' if tool.name == 'Fingerprint ID' else ''
        out = tool.run(feed)
        ok = bool(out)
        check(f'run {tool.name}', ok, (out[:150] + '…') if isinstance(out, str) and len(out) > 150 else out)
    except Exception as exc:  # noqa: BLE001
        check(f'run {tool.name}', False, repr(exc))

print(json.dumps([{'check': l, 'ok': ok, 'detail': d} for l, ok, d in results],
                 indent=2, ensure_ascii=False))
sys.exit(0 if all(ok for _, ok, _ in results) else 1)
