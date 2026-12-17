#!/usr/bin/env python3
"""Erzeugt die abgeleiteten Bilder aus dem, was in assets/img schon liegt.

    python3 bilder.py

Zwei Sorten. Erstens die Vorschaukarten fuer geteilte Links (og:image,
1200 x 630): der Schriftzug auf Weiss fuer die Startseite, das App-Symbol
auf der Bandfarbe der jeweiligen App. Nichts Neues, nur neu angeordnet.
Zweitens kleine WebP-Fassungen der App-Symbole: das Shlayolotl-PNG hat
172 KB und wird auf der Seite 112 px breit gezeigt.
"""

import os

from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(ROOT, 'assets', 'img')


def rund(bild, radius):
    """Das Symbol mit abgerundeten Ecken, wie es der App Store zeigt."""
    maske = Image.new('L', bild.size, 0)
    ImageDraw.Draw(maske).rounded_rectangle((0, 0) + bild.size, radius, fill=255)
    aus = bild.convert('RGBA')
    aus.putalpha(maske)
    return aus


def karte(name, farbe, motiv, breite):
    karte = Image.new('RGB', (1200, 630), farbe)
    motiv = motiv.resize((breite, int(motiv.height * breite / motiv.width)), Image.LANCZOS)
    x = (1200 - motiv.width) // 2
    y = (630 - motiv.height) // 2
    karte.paste(motiv, (x, y), motiv if motiv.mode == 'RGBA' else None)
    ziel = os.path.join(IMG, 'og-%s.png' % name)
    karte.save(ziel, optimize=True)
    print('%-32s %6.1f KB' % (os.path.relpath(ziel, ROOT), os.path.getsize(ziel) / 1024))


def klein(name, breiten):
    quelle = Image.open(os.path.join(IMG, name + '.png')).convert('RGB')
    for b in breiten:
        ziel = os.path.join(IMG, '%s-%d.webp' % (name, b))
        quelle.resize((b, b), Image.LANCZOS).save(ziel, quality=82, method=6)
        print('%-32s %6.1f KB' % (os.path.relpath(ziel, ROOT), os.path.getsize(ziel) / 1024))


wortmarke = Image.open(os.path.join(IMG, 'wortmarke-schwarz.png')).convert('RGBA')
shlay = Image.open(os.path.join(IMG, 'shlayolotl.png')).convert('RGB')
where = Image.open(os.path.join(IMG, 'wheresome.png')).convert('RGB')

karte('hollow-spoon', '#FFFFFF', wortmarke, 720)
karte('shlayolotl', '#0A0E24', rund(shlay, 112), 380)
karte('wheresome', '#176F7A', rund(where, 112), 380)
klein('shlayolotl', (256, 512))
klein('wheresome', (256, 512))


# Mitrechner (2.10.2026): Symbol aus dem App-Projekt (~/mitrechner, tool/logo.swift),
# Bandfarbe ein dunkles Gruen aus dem Logo, damit weisse Schrift darauf lesbar ist.
MITR_BAND = '#146B4E'
mitr = Image.open(os.path.join(IMG, 'mitrechner.png')).convert('RGB')
karte('mitrechner', MITR_BAND, rund(mitr, 112), 380)
klein('mitrechner', (256, 512))


def galerie(app):
    """Die Bildschirmfotos einer App fuer die Bilderreihe ihrer Seite: aus
    bilder_original/<app>-<sprache>-<nr>.png (volle Geraeteaufloesung) je zwei
    Breiten als AVIF und WebP. Die Mitrechner-Fotos macht der Geraetetest
    integration_test/web_bilder_test.dart im Mitrechner-Projekt."""
    quelle_ordner = os.path.join(ROOT, 'bilder_original')
    ziel_ordner = os.path.join(ROOT, 'assets', 'shots')
    for name in sorted(os.listdir(quelle_ordner)):
        if not (name.startswith(app + '-') and name.endswith('.png')) or 'symbol' in name:
            continue
        quelle = Image.open(os.path.join(quelle_ordner, name)).convert('RGB')
        for breite in (420, 840):
            hoehe = round(quelle.height * breite / quelle.width)
            klein_bild = quelle.resize((breite, hoehe), Image.LANCZOS)
            for format, optionen in (('webp', dict(quality=82, method=6)), ('avif', dict(quality=60))):
                ziel = os.path.join(ziel_ordner, '%s-%d.%s' % (name[:-4], breite, format))
                klein_bild.save(ziel, **optionen)
                print('%-32s %6.1f KB' % (os.path.relpath(ziel, ROOT), os.path.getsize(ziel) / 1024))


galerie('mitrechner')


# Karma Farmer (3.10.2026): Symbol aus dem App-Projekt (~/karma_farmer/assets/icon), Karte
# im Pfirsichton des Morgenhimmels der App. Die Fotos kommen aus dem Store-Bilder-Test
# (integration_test/store_bilder_test.dart, iPhone 17 Pro Max), Bilder 1 bis 3.
KF_BAND = '#F7C9A6'
kf = Image.open(os.path.join(IMG, 'karma-farmer.png')).convert('RGB')
karte('karma-farmer', KF_BAND, rund(kf, 112), 380)
klein('karma-farmer', (256, 512))
galerie('karma-farmer')


# Freelancerito (4.10.2026): Symbol aus dem App-Projekt (freelancerito/ios/Runner/
# Assets.xcassets/AppIcon.appiconset, das 1024er, auf 512 px verkleinert wie die anderen
# Symbole hier), Karte im Tintenblau des Schiebereglers aus dem Symbol, damit das helle Symbol
# darauf steht. Fotos gibt es noch keine. Sie kommen aus dem Store-Bilder-Test der App
# (integration_test/store_bilder_test.dart, iPhone 17 Pro Max Simulator, laeuft beim Inhaber
# mit `tool/mac.sh storefotos` im App-Projekt), in allen vier Sprachen der App:
# bilder_original/freelancerito-<de|en|es|fr>-1.png bis -3.png. Das Skript legt sie in
# build/store_fotos/website/ ab. Solange sie nicht hier liegen, findet galerie nichts, und
# bauen.py laesst die Bilderreihe weg, statt kaputte Bilder zu zeigen. Danach die Alt-Texte in
# bauen.py (P['freelancerito'], shots) gegen die Fotos pruefen, sie sind ohne die Fotos
# geschrieben.
FL_BAND = '#2F5175'
fl = Image.open(os.path.join(IMG, 'freelancerito.png')).convert('RGB')
karte('freelancerito', FL_BAND, rund(fl, 112), 380)
klein('freelancerito', (256, 512))
galerie('freelancerito')


# Fumuon (20.10.2026): Symbol aus dem Spiel (~/rhythm_game/assets/icon/icon_1024.png, auf 512 px
# verkleinert wie die anderen Symbole hier), Karte im tiefen Nachtblau der Spielfelder. Die Fotos
# sind die Store-Bilder 1, 3 und 4 (rhythm_game/store/app_store/<de-DE|en-US|fr-FR|es-MX>/),
# hier als bilder_original/fumuon-<de|en|fr|es>-1.png bis -3.png.
FU_BAND = '#0E1030'
fu = Image.open(os.path.join(IMG, 'fumuon.png')).convert('RGB')
karte('fumuon', FU_BAND, rund(fu, 112), 380)
klein('fumuon', (256, 512))
galerie('fumuon')


# Wimmelino (20.10.2026): Symbol aus dem App-Projekt (~/wimmelbild/ios/Runner/Assets.xcassets/
# AppIcon.appiconset, das 1024er, auf 512 px), Karte im Hafenblau. Fotos: die Google-Play-Bilder 1, 3
# und 4 (wimmelbild/store/google_play/<de-DE|en-US|fr-FR|es-419>/), hier wimmelino-<sprache>-1 bis -3.
WI_BAND = '#155A8C'
wi = Image.open(os.path.join(IMG, 'wimmelino.png')).convert('RGB')
karte('wimmelino', WI_BAND, rund(wi, 112), 380)
klein('wimmelino', (256, 512))
galerie('wimmelino')


# Capyroo World (20.10.2026): Symbol aus dem App-Projekt (~/anime_ar_companion/ios/Runner/
# Assets.xcassets/AppIcon.appiconset), Karte im Violett der Store-Bilder. Fotos: Store-Bilder 1, 2
# und 5 (anime_ar_companion/store/bilder/<sprache>/<sprache>_N.png), hier capyroo-world-<sprache>-1 bis -3.
CW_BAND = '#3B1C57'
cw = Image.open(os.path.join(IMG, 'capyroo-world.png')).convert('RGB')
karte('capyroo-world', CW_BAND, rund(cw, 112), 380)
klein('capyroo-world', (256, 512))
galerie('capyroo-world')


# Cute Puzzle Club (16.12.2026): Symbol aus dem App-Projekt
# (~/Projects/CutePuzzleClubApp, AppIcon 1024 px), Karte auf dem Flieder der Startseiten-Karte.
cpc = Image.open(os.path.expanduser('~/Projects/CutePuzzleClubApp/ios/Runner/Assets.xcassets/'
                                    'AppIcon.appiconset/Icon-App-1024x1024@1x.png')).convert('RGB')
cpc.resize((512, 512), Image.LANCZOS).save(os.path.join(IMG, 'cute-puzzle-club.png'), optimize=True)
karte('cute-puzzle-club', '#ECE6FF', rund(cpc.resize((512, 512), Image.LANCZOS), 112), 380)
klein('cute-puzzle-club', (256, 512))
# Fotos (17.12.2026): die Rohbilder der Store-Fotos vom 16.12. (~/Projects/CutePuzzleClubApp/store/
# roh/app_store, iPhone 6,9 Zoll), nur Deutsch: -1 Buchstabengitter, -2 Kreuzwortraetsel, -3 Start.
# Bild 1 steht vorn in der Mitte (User: "das mittlere sollte schon das buchstabengitter oder
# kreuzwortraetsel sein, NICHT das unspektakulaerste").
galerie('cute-puzzle-club')


# Shawarma Simulator (18.12.2026): Symbol aus dem Spiel (~/doener_spiess/store/app_store_icon_1024.png,
# auf 512 px), Karte im Grill-Braun. Fotos: App-Store-Bilder 1, 2 und 4 (doener_spiess/store/
# app_store_6,9/<de-DE|en-US|fr-FR|es-MX>/), hier shawarma-simulator-<sprache>-1 bis -3.
sh = Image.open(os.path.expanduser('~/doener_spiess/store/app_store_icon_1024.png')).convert('RGB')
sh.resize((512, 512), Image.LANCZOS).save(os.path.join(IMG, 'shawarma-simulator.png'), optimize=True)
karte('shawarma-simulator', '#3A1A0A', rund(sh.resize((512, 512), Image.LANCZOS), 112), 380)
klein('shawarma-simulator', (256, 512))
galerie('shawarma-simulator')
