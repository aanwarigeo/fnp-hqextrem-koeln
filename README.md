# FNP-Bauflächen im Hochwasserrisikobereich – Köln

Digitale Raumanalyse auf FNP-Ebene, gerechnet auf offenen Daten der Stadt Köln und des Landes NRW. Erster Teil der Reihe "Hazard Maps for German Municipalities": offene Daten, reproduzierbare Methode, eine Frage pro Analyse.

Diese Auswertung ist keine Bewertung der Arbeit des Stadtplanungsamts der Stadt Köln.

## Kontext

Die Stellenausschreibung fragt nach digitalen Standort- und Raumanalysen auf
FNP-Ebene sowie nach Kenntnissen in GIS, ArcGIS, QGIS und PostgreSQL. Dieses
Repository zeigt eine solche Analyse auf öffentlichen Kölner Daten, als
Nachweis der Methode. Es ist keine Bewertung der Arbeit des
Stadtplanungsamts.

## Fragestellung

Wie viel Baufläche weist der Flächennutzungsplan der Stadt Köln im
HQextrem-Bereich aus, also dort, wo eine Überflutung möglich ist, das
Bauverbot des § 78 WHG aber nicht greift?

In festgesetzten Überschwemmungsgebieten untersagt § 78 Absatz 1 WHG die
Ausweisung neuer Baugebiete im Außenbereich. Der HQextrem-Bereich ist nicht
festgesetzt, dort gilt dieses Verbot nicht. Nach § 78b WHG sind in diesen
Risikogebieten aber der Schutz von Leben und Gesundheit und die Vermeidung
erheblicher Sachschäden bei der Aufstellung, Änderung und Ergänzung von
Bauleitplänen in der Abwägung nach § 1 Absatz 7 BauGB besonders zu
berücksichtigen. Eine Abwägung braucht eine räumliche Grundlage. Diese
Auswertung liefert sie.

## Ergebnis

**2.281,5 ha** FNP-Bauflächen in Köln liegen im HQextrem-Bereich, aber
außerhalb des HQ100-Bereichs. Das sind rund 15 % aller
15.426,5 ha FNP-Bauflächen der Stadt. Die größte Risikolücke liegt in Niehl (210,7 ha),
vor Rodenkirchen und Mülheim. Fast alle betroffenen Stadtteile liegen direkt
am Rhein.

Details, Methodik und Einschränkungen: [`output/arbeitsprobe.pdf`](output/arbeitsprobe.pdf).

## Karte

![Karte1](output/Map.png)

## Daten

| Datensatz | Quelle | Lizenz |
|---|---|---|
| Flächennutzungsplan (Stand 08/2018) | Stadt Köln – [offenedaten-koeln.de](https://www.offenedaten-koeln.de) | Datenlizenz Deutschland – Zero |
| Hochwassergefahrenkarten HQ100 / HQextrem | Land NRW, HWRM-RL – [opengeodata.nrw.de](https://www.opengeodata.nrw.de) | Datenlizenz Deutschland – Zero |
| Stadtteilgrenzen | Stadt Köln | Datenlizenz Deutschland – Zero |
| Amtliche Basiskarte (Kartografie) | Stadt Köln – [geoportal.stadt-koeln.de](https://geoportal.stadt-koeln.de) | Datenlizenz Deutschland – Zero |
| Rhein (Wasserfläche) | OpenStreetMap-Mitwirkende | [ODbL](https://opendatacommons.org/licenses/odbl/) |

Alle Geodaten in EPSG:25832 (ETRS89 / UTM Zone 32N). Abgerufen am 06.08.2026.

## Methodik (Kurzfassung)

Die Kernanalyse ist als PyQGIS-Skripte umgesetzt ([`scripts/`](scripts/)).
Das Laden der Ausgangsdaten, die Rhein-Extraktion aus OpenStreetMap und die
Kartografie/das finale Kartenlayout wurden direkt in QGIS erledigt. Die genaue
Abgrenzung steht in [`scripts/README.md`](scripts/README.md).

1. Stadtteile zu einer Kölner Stadtgrenze zusammengeführt; HQ100 und HQextrem darauf zugeschnitten ([`scripts/01_clip_to_koeln.py`](scripts/01_clip_to_koeln.py)).
2. FNP nach acht Bauflächen-Kategorien gefiltert, § 5 BauGB und BauNVO ([`scripts/02_filter_bauflaechen.py`](scripts/02_filter_bauflaechen.py)).
3. Bauflächen mit HQ100 und mit HQextrem verschnitten; Differenz gebildet: HQextrem-Flächen ohne HQ100-Flächen ergeben die Risikolücke ([`scripts/03_intersect_and_difference.py`](scripts/03_intersect_and_difference.py)).
4. Risikolücke den Stadtteilen räumlich zugeordnet, Hektar je Stadtteil berechnet ([`scripts/04_aggregate_stadtteile.py`](scripts/04_aggregate_stadtteile.py)).

Vollständige Methodik inkl. Einschränkungen (Bestandsschutz, laufende
B-Plan-Änderungen, Starkregen): [`output/arbeitsprobe.pdf`](output/arbeitsprobe.pdf).

## Repo-Struktur

```
.
├── scripts/                        PyQGIS-Kernanalyse, 4 Skripte (siehe scripts/README.md)
├── qgis/
│   └── fnp_hqextrem.qgz            QGIS-Projekt (Layer, Stile, Kartenlayout)
├── output/
│   ├── tabelle_risikoluecke.csv    Risikolücke in ha, je Stadtteil (86 Zeilen)
│   ├── arbeitsprobe.pdf            Arbeitsprobe, 4 Seiten (finales Dokument, inkl. Karte)
│   ├── Map.png                     Kartenbild (Karte1), eingebettet in arbeitsprobe.pdf
│   └── *.gpkg                      Analyseergebnisse (Verschnitt, Differenz)
├── data/
│   ├── raw/Stadtteil/              Stadtteilgrenzen (Shapefile), vom QGIS-Projekt genutzt
│   └── processed/                  FNP_Bauflaechen.gpkg und Rhein_K.gpkg, ebenso
├── LICENSE
└── README.md
```

Die großen Ausgangsdaten (Flächennutzungsplan, HQ100/HQextrem, zusammen rund
700 MB) sind aus dem Repository ausgeschlossen und über die oben verlinkten
Quellen frei nachladbar. Enthalten sind nur die kleinen Layer, die das
QGIS-Projekt direkt referenziert, damit es nach dem Klonen vollständig öffnet.

## Reproduzierbarkeit

**Ergebnisse ansehen, ohne etwas nachzuladen.** `qgis/fnp_hqextrem.qgz` in QGIS
öffnen. Alle Layer, die das Projekt referenziert, liegen im Repository, die
Basiskarte kommt als WMS vom Geoportal der Stadt Köln.

**Analyse selbst nachrechnen.**

1. Flächennutzungsplan und die Hochwassergefahrenkarten HQ100/HQextrem von den
   oben verlinkten Quellen nach `data/raw/` laden. Die Stadtteilgrenzen liegen
   bereits im Repository.
2. Die Skripte der Reihe nach ausführen, siehe [`scripts/README.md`](scripts/README.md)
   für die Ausführung mit PyQGIS. Jedes Skript gibt seine Kennzahlen aus und
   prüft sie, sodass eine Abweichung sofort auffällt.

## Lizenz

Code und Analyse: MIT, siehe [`LICENSE`](LICENSE). Die verwendeten Geodaten
stehen unter ihren jeweils eigenen Lizenzen (siehe Tabelle oben).

## Kontakt

Anwarullah Anwari
