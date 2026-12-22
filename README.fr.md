# Yeyin PDF

**Outil local de confidentialité PDF, vérifiable, avec une interface pixel art.**

Auteur : [Max-Zzz](https://github.com/mengmax99)

**Langues :** [简体中文](README.zh-CN.md) · [English](README.md) · Français · [한국어](README.ko.md) · [日本語](README.ja.md)

**GitHub :** [mengmax99/yeyin-pdf](https://github.com/mengmax99/yeyin-pdf)<br>
**Gitee (miroir pour la Chine) :** [max-zzz99/yeyin-pdf](https://gitee.com/max-zzz99/yeyin-pdf) — le code, les fichiers de publication et les notes sont synchronisés pour un téléchargement plus rapide en Chine continentale.

> Cette page est un aperçu condensé. Le [README chinois](README.zh-CN.md) contient la documentation complète.
>
> Version actuelle : **1.6.0**

## Présentation

Yeyin PDF est un outil local, pour ordinateur et pour le web, qui supprime les informations sensibles des PDF avant leur partage. Il couvre la sélection de zones à mosaïquer, le masquage automatique des numéros de téléphone, des pièces d'identité et des adresses e-mail, les filigranes texte ou image, la compression et l'export chiffré en AES-256. Tout le traitement s'effectue sur votre ordinateur ou votre NAS ; aucun fichier n'est envoyé vers un service cloud.

L'application de bureau, le service Docker / Web et le paquet fnOS partagent le même moteur de rendu et de masquage : un PDF traité sur une plateforme donne le même résultat sur les autres.

## Aperçu de l'interface

Voir le [README chinois](README.zh-CN.md#界面预览) pour les captures du bureau et du web, en thèmes clair et sombre.

## Points clés

- **Mosaïque par sélection :** faites glisser sur la page pour masquer une zone ; déplacez, supprimez, annulez, effacez la page ou toutes les pages, ou appliquez une sélection à toutes les pages.
- **Masquage automatique :** motifs intégrés pour téléphone, pièce d'identité et e-mail, plus des expressions régulières personnalisées. Les correspondances sont localisées caractère par caractère, sans inclure les libellés comme « Téléphone : ».
- **Filigranes texte et image :** taille, angle, opacité, couleur, répétition, espacement, position et préréglages ; trois polices chinoises intégrées évitent les carrés manquants sur les NAS.
- **Compression :** modes sans perte, équilibré et fort, avec estimation en direct ; seules les images incorporées sont recompressées.
- **Export chiffré :** ouverture des PDF protégés, export en AES-256 et vérification par réouverture avant l'enregistrement.
- **Export rasterisé :** 150 / 200 / 300 DPI ; le texte masqué est gravé dans les pixels et ne peut plus être copié.
- **Cinq langues :** 简体中文, English, Français, 한국어, 日本語 ; le changement de langue conserve le document ouvert, la page, les sélections et les réglages.
- **Thèmes clair et sombre :** le bureau et le web partagent la même palette pixel art et la même disposition.
- **Vérification des mises à jour :** la page « À propos » propose « Vérifier les mises à jour » et « Vérifier les mises à jour au démarrage » ; seules les informations publiques des releases GitHub / Gitee sont lues, aucun fichier n'est envoyé, et la vérification automatique peut être désactivée.
- **Entièrement local :** aucun API cloud, aucune télémétrie ; les mots de passe restent en mémoire et ne sont jamais écrits sur disque ni dans les journaux.

## Plateformes

| Plateforme | Distribution |
| --- | --- |
| Windows 10 / 11 | `.exe` portable en fichier unique, sans installation |
| Linux (x86_64) | Paquet Debian `yeyin-pdf_1.6.0_amd64.deb` (Debian 13+ / Ubuntu 24.04+, X11) |
| Docker / Web | Docker Compose ; accès au navigateur sur le port 8760 |
| fnOS | Paquet `.fpk` installé depuis le centre d'applications |
| Sources | Python 3.10+ pour le bureau ; Python 3.13 pour le service web |

## Téléchargement

**GitHub Releases (international)**
<https://github.com/mengmax99/yeyin-pdf/releases>

**Gitee Releases (miroir pour la Chine)**
<https://gitee.com/max-zzz99/yeyin-pdf/releases>

Gitee propose les versions Windows et Linux ainsi que le paquet fnOS ; l'image Docker hors ligne dépasse la limite de 100 Mo des pièces jointes Gitee et reste disponible uniquement sur GitHub Releases.

- `YeyinPDF-v1.6.0.exe` — version portable Windows, double-clic pour lancer.
- `yeyin-pdf_1.6.0_amd64.deb` — version bureau Linux (x86_64, Debian 13+ / Ubuntu 24.04+).
- `pdfmosaic.fpk` — paquet fnOS.
- `pdfmosaic-1.6.0-docker.tar.gz` — GitHub Releases uniquement.

## Démarrage rapide

### Windows

1. Téléchargez `YeyinPDF-v1.6.0.exe`.
2. Double-cliquez : aucune installation de Python n'est nécessaire.
3. Si SmartScreen apparaît au premier lancement, choisissez « Informations complémentaires → Exécuter quand même ».
4. Le thème et la langue sont mémorisés dans `%APPDATA%\YeYinPDF\`.

### Linux (.deb)

Pour les systèmes de bureau x86_64 sous Debian 13 (trixie) ou ses dérivés et Ubuntu 24.04 ou plus récent (glibc 2.38+ et session X11 requis) :

```bash
sudo apt install ./yeyin-pdf_1.6.0_amd64.deb
```

Lancez « Yeyin PDF » depuis le menu des applications ou `yeyin-pdf fichier.pdf` dans un terminal. Aucun mot de passe de connexion n'est demandé : les mots de passe PDF ne servent qu'à ouvrir un PDF chiffré ou à activer « Chiffrer la sortie ». Désinstallation : `sudo apt remove yeyin-pdf`. Pour les distributions plus anciennes (Debian 12, Ubuntu 22.04), utilisez la version Docker / Web ou les sources. Seule l'architecture amd64 est fournie ; l'arm64 doit être compilé dans un environnement arm64 (ou via l'émulation utilisateur QEMU), voir la section Compilation du [README chinois](README.zh-CN.md#构建).

### Docker / Web

```powershell
cd web
docker compose up -d --build
```

Ou utilisez une image déjà construite / l'image hors ligne :

```powershell
docker compose -f docker-compose.pull.yml up -d

# Image hors ligne
docker load -i pdfmosaic-1.6.0-docker.tar.gz
cd web
$env:PDFMOSAIC_IMAGE="pdf-mosaic-tool:1.6.0"
$env:PDFMOSAIC_PULL_POLICY="never"
docker compose -f docker-compose.pull.yml up -d
```

Ouvrez <http://localhost:8760>. `PDFMOSAIC_PORT` change le port hôte et `PDFMOSAIC_PASSWORD` active un mot de passe. En Chine continentale, utilisez `crpi-5sck4bz4mp304mpj.cn-hangzhou.personal.cr.aliyuncs.com/mengmax99/pdf-mosaic-tool:1.6.0` ou le paquet hors ligne. Les trois registres sont publics et proposent `1.6.0` / `latest` pour linux/amd64 et linux/arm64 : GHCR, Alibaba Cloud ACR et Docker Hub (`docker.io/mengmax99/pdf-mosaic-tool`). Sous macOS, installez Docker Desktop (Apple Silicon ou Intel) et utilisez les mêmes commandes ; l'image multi-arch choisit automatiquement arm64 ou amd64.

### fnOS

Importez `pdfmosaic.fpk` dans le centre d'applications → Installation manuelle. Le service écoute sur le port 8760.

### Depuis les sources

```powershell
pip install -r requirements.txt
python pdf_mosaic_tool.py
```

## Sécurité et confidentialité

- L'analyse, le rendu et l'export des PDF restent locaux ou sur votre propre NAS.
- Aucune télémétrie et aucun point d'envoi cloud.
- Les mots de passe d'ouverture et d'export restent uniquement en mémoire.
- Les exports AES-256 sont rouverts et vérifiés avant l'écriture.
- Le texte masqué est rasterisé : il ne peut pas être récupéré en copiant le texte du PDF de sortie.

## Compilation

Les instructions complètes se trouvent dans le [README chinois](README.zh-CN.md#构建). En résumé :

```powershell
pip install pyinstaller
python -m PyInstaller --noconfirm --clean --onefile --windowed `
  --name "YeyinPDF-v1.6.0" --icon icon.ico `
  --add-data "assets;assets" --add-data "icon.ico;." `
  --collect-all tkinterdnd2 `
  --exclude-module numpy --exclude-module pandas --exclude-module scipy `
  --exclude-module matplotlib --exclude-module numba --exclude-module llvmlite `
  pdf_mosaic_tool.py
```

Le paquet Linux `.deb` se construit sur une machine Linux (PyInstaller ne fait pas de compilation croisée) : `pyinstaller --clean --noconfirm 页隐PDF-v1.6.0.spec` puis `bash scripts/build_linux_deb.sh` ; détails dans le [README chinois](README.zh-CN.md#构建).

## Contribution

Signalez les bogues et suggestions via [GitHub Issues](https://github.com/mengmax99/yeyin-pdf/issues) ou [Gitee Issues](https://gitee.com/max-zzz99/yeyin-pdf/issues). Ouvrez une issue avant une modification importante.

## Soutien

Le soutien volontaire finance le développement et les tests. Les QR codes WeChat Pay, Alipay et Afdian sont dans le [README chinois](README.zh-CN.md#赞助). Un don ne donne ni licence commerciale ni support prioritaire.

## Licence

AGPL-3.0. Le moteur PDF PyMuPDF est sous AGPL-3.0 ; un usage commercial fermé nécessite une licence commerciale d'Artifex. Voir [LICENSE](LICENSE) et [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
