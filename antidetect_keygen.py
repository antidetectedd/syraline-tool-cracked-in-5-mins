#!/usr/bin/env python
"""ANTIDETECT keygen — clés VIP pour le build SyraLine patché.

Clé maîtresse : antidetect  (acceptée telle quelle, hors-ligne, à vie)
Clés générées : antidetect-XXXXX-XXXXX-XXXXX-XXXXX
                (groupes de 5 caractères, alphabet KeyAuth-like sans I/O/0/1)

Usage :
    python antidetect_keygen.py          # master + 10 clés
    python antidetect_keygen.py 25       # master + 25 clés
"""
import secrets
import sys

ALPHABET = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'


def master_key():
    return 'antidetect'


def generate_key():
    groups = [''.join(secrets.choice(ALPHABET) for _ in range(5)) for _ in range(4)]
    return 'antidetect-' + '-'.join(groups)


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    count = 10
    if argv:
        try:
            count = max(1, min(100, int(argv[0])))
        except ValueError:
            pass
    print('=== SYRALINE ANTIDETECT KEYGEN ===')
    print('Master key : ' + master_key())
    print(f'Generated keys ({count}) :')
    for _ in range(count):
        print('  ' + generate_key())


if __name__ == '__main__':
    main()
