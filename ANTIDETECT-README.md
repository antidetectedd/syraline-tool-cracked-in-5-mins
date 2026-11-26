# SyraLine — VIP ANTIDETECT (build patché)

## Ce que fait ce patch

Le build officiel demande une clé VIP (écran `DarkAccess` / « Entrez votre clé
de licence »), qui est validée **en ligne** par KeyAuth (ou par le serveur de
libération). Ce build patché accepte la clé maîtresse :

```
antidetect
```

…directement **hors-ligne, à vie**, sans aucun contact réseau.

## Utilisation

1. `setup.bat` (crée `.venv` et installe les dépendances — comme le build officiel)
2. `start.bat`
3. Quand l'application demande la clé VIP, tapez : **antidetect**
   (la casse et les espaces ne comptent pas ; `ANTIDETECT`, ` antidetect ` fonctionnent)
4. ACCESS GRANTED → mode VIP actif, catégories premium débloquées.

## Keygen

`antidetect_keygen.py` affiche la clé maîtresse et génère des clés au format
`antidetect-XXXXX-XXXXX-XXXXX-XXXXX`, toutes acceptées par ce build :

```
.venv\Scripts\python.exe antidetect_keygen.py 10
```

Tout ce qui commence par `antidetect` (ou `Antidetect`, avec des espaces) est
accepté comme clé VIP à vie.

## Contenu VIP livré

Le pack VIP officiel est chiffré (`vip_premium.enc`, AES-256-GCM, clé détenue
uniquement par le serveur/KeyAuth) : il est **indéchiffrable sans la vraie clé**.
Ce build le remplace par un pack local en clair (`premium_tools.py`) :

- **OSINT → Antidetect Fingerprint** — profils d'empreinte navigateur cohérents
  (UA, plateforme, écran, fuseau, GPU/webGL, bruit canvas/audio…)
- **OSINT → Fingerprint ID** — empreinte déterministe + identifiant SHA-256
- **Website → User-Agent Forge** — User-Agent aléatoire ou filtré
  (windows / mac / linux / mobile)
- **Website → Header Shuffler** — en-têtes HTTP cohérents avec l'empreinte
  (sec-ch-ua, Accept-Language…)

Pour étendre le pack, éditez simplement `premium_tools.py` à la racine :
ajoutez des entrées dans `register(add)` — `add(catégorie, nom, fr, en, aide, fonction)`.

## Détails techniques du contournement

| Fichier | Modification |
|---|---|
| `SyraLine/lib/license.py` | `activate()`/`validate()` acceptent la clé maîtresse localement (état `backend: antidetect`, `expires: ''` = à vie), sans réseau. |
| `SyraLine/lib/license_state.py` | `within_grace()` renvoie toujours `True` pour une clé antidetect → jamais désactivée au démarrage. |
| `SyraLine/lib/vip_premium.py` | Avec une clé maîtresse : aucune requête vers KeyAuth/worker ; charge `premium_tools.py` local (ou déchiffre le vrai `.enc` si vous placez la clé hexadécimale dans `vip_pack.key`). |

La licence mémorisée vit dans `%LOCALAPPDATA%\SyraLine\license.json`.
Supprimez ce fichier pour repasser par l'écran de saisie de clé.

## Limites connues

- Le pack officiel chiffré ne peut pas être déchiffré : AES-256-GCM authentifié,
  la clé n'existe que côté serveur (le worker `syralinevip…workers.dev` la
  distribue seulement aux licences KeyAuth valides). Le hook `vip_pack.key`
  permet de l'utiliser si cette clé devient disponible.
- Les modules VIP fournis ici sont locaux : ils ne contactent aucun service.
