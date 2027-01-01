# TRIORD R3D-truck

**Mod für Farming Simulator 25 · V1.1.1.0 · PC und Mac · Einzelspieler**

[Spielbare Mod-ZIP herunterladen](https://github.com/r3d42-git/FS25_R3DTruck/releases/download/v1.1.1/FS25_R3DTruck.zip) · [Modbeschreibung als PDF](docs/R3D-truck.pdf) · [Release v1.1.1](https://github.com/r3d42-git/FS25_R3DTruck/releases/tag/v1.1.1) · [Alle R3D-Mods für LS25](https://github.com/r3d42-git/R3D-FS25-Mods)

![R3D-truck mit TRIORD-Schild unter dem Spiegelarm](docs/images/TRIORD.png)

Im Shop findest du das Fahrzeug unter **Marken → T → TRIORD**. Auf Fahrer- und Beifahrertür sitzt vorn unter dem Spiegelarm ein rotes Emaille-Schild. Die silberne Triquetta bleibt am Kühlergrill.

Mit dem Kartoffelauflieger vom Feld zum Verkauf, danach mit dem Drehschemel zurück zum Hof. Der R3D-truck zieht beides. Für gezogene Geräte mit Gelenkwelle hat der kurze Zweiachser außerdem eine Heckzapfwelle. Sein klassisches Fahrerhaus kombiniert eine breite Frontscheibe mit analogen Instrumenten und einer Schlafkabine.

**Ab 137.000 € · 600 bis 780 PS · 70 km/h · 755 l Diesel · 64 l AdBlue**

## Installation

Unter **Installiert** findest du jetzt Preis, Leistung, Tankgrößen und Ausstattung.

1. Lade die Datei **FS25_R3DTruck.zip** aus dem [Release](https://github.com/r3d42-git/FS25_R3DTruck/releases/tag/v1.1.1) herunter. Die von GitHub angebotenen Quellcode-Archive sind für die Entwicklung gedacht.
2. Lege die ZIP ungeöffnet in den Ordner `mods` deines LS25-Profils. Behalte nur eine Version des Trucks im Ordner.
3. Aktiviere **R3D-truck** bei der Spielstandauswahl. Im Shop findest du ihn unter **Fahrzeuge → LKW → TRIORD R3D-truck**.

Das Grundspiel genügt. Beide Sounds sind enthalten. Der Mod verwendet Lua-Skripte und ist für Einzelspieler auf PC und Mac ausgelegt.

## Motoren und Sound

| Modell | Leistung | Aufpreis | Fahrzeugpreis |
| --- | ---: | ---: | ---: |
| R3D 1860 | 600 PS | 0 € | 137.000 € |
| R3D 1870 | 700 PS | 25.000 € | 162.000 € |
| R3D 1880 | 780 PS | 50.000 € | 187.000 € |

Mit der Leistung wechseln die erhabenen Typenschilder an beiden Türen. Die Bezeichnung 1880 ist aufgerundet. Das Lastschaltgetriebe hat zwölf Vorwärts- und vier Rückwärtsgänge. Die kurze Achsübersetzung von 15:1 bringt Zugkraft ans Rad. Alle drei Varianten erreichen 70 km/h vorwärts und 15 km/h rückwärts. Die Kardanwelle dreht sich mit der Hinterachse.

Unter **Motorsound** wählst du unabhängig von der Leistung zwischen dem **Cummins 855** mit lastabhängigem Turbopfeifen und dem **Mercedes-Benz V10**. Der 855 ist voreingestellt. Beide Profile haben eigene Start-, Fahr- und Abstellgeräusche. Die Soundwahl ist kostenlos und ändert die Fahrleistung nicht.

## Bereifung und Allrad

| Reifen | Größe | Hinten | Lenkeinschlag |
| --- | --- | --- | ---: |
| Continental HT3 / HD3 | 385/65 R22.5 vorn, 315/80 R22.5 hinten | Zwillinge | 45° |
| Michelin XM47 | 405/70 R20 | Einzel | 45° |
| BKT RIDEMAX FL 693 M | 500/45 R22.5 | Einzel | 35° |
| Alliance 398 MPT | 445/65 R22.5 | Einzel | 32° |

Continental ist die Straßenbereifung ab Werk. Alle drei Agrarsätze heben Rahmen und Sattelplatte automatisch um drei Zoll (rund 76 mm) an. Alle Reifensätze sind ohne Aufpreis erhältlich. Auf engen Höfen bietet der Michelin unter den Agrarreifen den größten Lenkeinschlag.

![Zusatzinstrument am Tacho mit Heckantrieb links und Allrad rechts](docs/images/hud.png)

Der Truck startet mit Heckantrieb (4×2). Bei mehr als 90 % Motorlast für 2,5 Sekunden oder über 10 % Schlupf an einem Hinterrad schaltet er die Vorderachse zu (4×4). Bleiben Last und Schlupf fünf Sekunden unter 75 % und 8 %, fährt er wieder mit Heckantrieb. Die Automatik arbeitet auch rückwärts.

Links am Tacho zeigt ein Rundinstrument den simulierten Ladedruck von 0 bis 3 bar. Darunter zeigt das Achsensymbol die Kraftverteilung. Weiße Hinterräder stehen für Heckantrieb, Grün für Allrad. Du brauchst dafür keine zusätzliche Taste.

## Anhänger und Geräte

![Heckträger mit Zugmaul, K80, Zapfwelle und Leitungsanschlüssen](docs/images/heck.png)

- **Sattelplatte** für Auflieger. Hinter der Kabine sitzen zwei Stromanschlüsse und die roten und gelben Druckluftspiralen. Die Spiralen folgen dem Auflieger auch beim Einlenken.
- **Zugmaul** für Anhänger mit Zugöse (`trailer`), etwa Drehschemel.
- **K80** für tief angehängte Geräte und Anhänger mit Kugelpfanne (`trailerLow`). Zwei seitliche Anlenkpunkte nehmen die Zwangslenkung auf.
- **Leitungen am Heck** für Strom, rote und gelbe Druckluft sowie zwei Hydraulikpaare. Welche Leitungen erscheinen, hängt vom angekuppelten Gerät ab.
- **Heckzapfwelle** für Zugmaul und K80. Je nach Gerät sitzt der Abtrieb automatisch über oder unter der Deichsel. Die Schutzkappe weicht beim Anschließen der Gelenkwelle.

Beim Ankuppeln verschwinden ungenutzte Kupplungsköpfe. Du kannst jeweils eine Kupplung belegen. Zum Wechsel den bisherigen Anhänger abstellen und abkuppeln. Kleine Pkw-Anhänger mit `trailerCar` und Dreipunktgeräte passen nicht. Bei sehr kurzen Deichseln können sich Schläuche und Deichsel optisch überschneiden. Bremse mit schwerem Auflieger vor engen Kurven frühzeitig ab.

## Fahrerhaus und Sicht

![Schlafkabine mit Hahnentrittsitzen, Liegen und analogem Armaturenbrett](docs/images/kabine.png)

- **Kabine** mit Hahnentrittpolstern, zwei Liegen, Fangnetz, Dachluke, Antenne und animiertem Lenkrad. Türen und Dachluke sind fest.
- **Instrumente** mit Tacho, Drehzahlmesser, Luftvorrat, Kühlmitteltemperatur, Tankfüllstand und drehzahlabhängig simuliertem Öldruck. Das Fahrlicht beleuchtet Skalen und Zeiger warmgelb.
- **Kontrollleuchten** für Blinker, Warnblinker, Fernlicht, Neutralstellung (P), Luftvorrat und Kühlmitteltemperatur. Beim Start läuft ein Lampentest. Batterie und Öl leuchten nur dabei auf.
- **Sicht** über Innen- und Außenkamera, zwei Hauptspiegel und einen zusätzlichen Nahbereichsspiegel rechts unten. Für alle drei Spiegel im Spiel mindestens drei aktive Spiegel erlauben.

## Ausstattung und Pflege

![Hochgelegter Luftfilter links und Hochrohr mit Regenklappe rechts](docs/images/aufbau.png)

- **Kabinenfarbe** in zwölf Varianten von Creme über Orange und Oliv bis Schwarz und Weiß. Türen, Rückwand, Grillumrandung, Fronttritt und Dachluke folgen der gewählten Farbe.
- **Rahmen** in 13 Farben. Du kannst R3D-Rahmenschwarz oder einen der zwölf Kabinenfarbtöne wählen, unabhängig von der Farbe des Fahrerhauses.
- **Felgen** in Silber, Rot, Karminrot, Weiß oder Schwarz für alle vier Reifensätze. Rahmen und Felgen haben dieselbe Farbfolge wie beim R3D SK 30. Für ein einheitliches Gespann wählst du die Farben an beiden Fahrzeugen separat.
- **Auspuff** rechts mit kurzem, seitlich nach unten gerichtetem Endrohr oder Hochrohr mit beweglicher Regenklappe. Bei beiden ändern sich Stärke und Farbe des Abgases mit der Drehzahl.
- **Luftfilter** links in Standardposition oder hochgelegt mit Ansaugpilz über dem Dach. Auspuff und Luftfilter lassen sich unabhängig und kostenlos konfigurieren.
- **Licht** mit Abblendlicht, Fernlicht, Zusatzscheinwerfern, Dachpositionsleuchten, Seitenmarkierungen, Blinkern und Kennzeichenbeleuchtung. Hinten sind Schlusslicht, Bremslicht und Rückfahrlicht getrennt.
- **Rundumleuchten** sind optional. Zur Wahl stehen Niedrig I, Niedrig II und Hoch. Jedes Paar kostet 150 €.
- **Kennzeichen** vorne und hinten über die Kennzeichenwahl des Spiels.
- **Wetter** mit Tropfen auf Front- und Seitenscheiben. Zwei Scheibenwischer räumen die Frontscheibe frei. Je nach Niederschlag wechseln sie zwischen Intervall, Dauerbetrieb und schnellem Wischen.
- **Pflege** mit Nässe, Schnee, Schmutz und Lackverschleiß. Waschen entfernt Schmutz. Kratzer und Steinschläge an Tritten, Kanten und Rahmen bleiben bis zum Neulackieren sichtbar.

![R3D-truck und SK 30 in Creme mit roten Rahmen und weißen Felgen](docs/images/farbwahl.png)

**Beispiel für einen Hoftruck**

R3D 1870, Michelin XM47, Mercedes-Benz V10, Hochrohr, hoher Luftfilter und das Leuchtenpaar Niedrig I kosten zusammen **162.150 €**.

## Mitwirkende und Hinweise

Fahrzeugaufbau, Innenraum, Ausstattung, Skripte und Abstimmung von **R3D42**. Basis des Fahrgestells ist der Volvo FH16 aus dem LS25-Grundspiel von GIANTS Software. Die Abbildungen zeigen Studioansichten und eine HUD-Vorschau. Abgebildete Anhänger gehören nicht zum Lieferumfang.

- Cummins 855 aus dem **Engine Sound Pack 5.0** von **Kriechbaum**.
- Mercedes-Benz V10 aus dem **MB V10 Soundpack V 1.0**, zugeschrieben **joeykiller1000**.

Kostenloser, inoffizieller Mod für Farming Simulator 25 von R3D42. GIANTS Software ist für diesen Mod weder verantwortlich noch dessen Herausgeber. Rechte an fremden Inhalten verbleiben bei den jeweiligen Rechteinhabern. [Nutzungsbedingungen von GIANTS Software](https://www.farming-simulator.com/termsAndConditions.php?country=de&lang=de)

## Lizenz

Der von R3D42 entwickelte Quellcode steht unter der [GNU General Public License, Version 3](LICENSE) (`GPL-3.0-only`). Das gilt auch für den entsprechenden Code der [V1](https://github.com/r3d42-git/FS25_R3DTruck/releases/tag/v1.0.0). Dazu gehören die Lua-Skripte, der eigene Scheibenwischer-Shader, die Python-Modellquellen, das Build-Skript und die Tests.

Du darfst diesen Code unter den Bedingungen der GPLv3 nutzen, ändern und weitergeben. Der Code wird ohne Gewähr bereitgestellt.

Die GPL-Freigabe erstreckt sich nicht auf die beiden Soundpacks und ihre Aufnahmen, Inhalte von GIANTS Software oder sonstige Beiträge Dritter. Für diese Bestandteile gelten die Bedingungen der jeweiligen Rechteinhaber.

## Für Entwickler

Der Ordner [mod](mod) enthält die spielbaren Dateien. Mit `python3 build.py` (Python ab 3.10) entsteht `build/FS25_R3DTruck.zip`. Mit `python3 tests/run.py` prüfst du die Farbwahl in der fertigen ZIP und führst die fünf Lua-Tests für Soundwahl, HUD, Allrad, Scheibenwischer und Zapfwelle aus. Dafür muss Lua installiert sein.

Die [Modellquellen](model) erzeugen mit `blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P model/generate.py` eine bearbeitbare Blender-Datei unter `build/R3D-Aufbau.blend`. Sie enthält das Fahrerhaus und die Anbauteile ohne das Fahrgestell des Grundspiels. Änderungen an dieser Studie müssen separat ins Spielmodell übertragen werden. Der ZIP-Bau verwendet die fertige I3D im Ordner `mod`.
