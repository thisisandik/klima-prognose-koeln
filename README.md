# Hitzeentwicklung in Köln/Bonn: Analyse & Trend-Prognose bis 2040

## Fragestellung
Wie haben sich die heißen Tage (ab 30 °C), extreme Hitzetage (ab 35 °C) und die jährlichen Spitzentemperaturen an der Wetterstation Köln/Bonn seit 1958 entwickelt – und welche Spanne ist bei einer statistischen Fortschreibung dieses Trends bis zum Jahr 2040 realistisch zu erwarten?

## Daten und Quelle
Die Analyse basiert auf historischen und aktuellen Tageswerten des **Deutschen Wetterdienstes (DWD)** für die Station **Köln/Bonn** (`produkt_klima_tag`). 
* **Betrachteter Zeitraum:** 1958 bis 2026 (das unvollständige Aufzeichnungsjahr 1957 wurde ausgeschlossen).
* **Ausgewertete Kennzahlen:** Tage mit einer Tageshöchsttemperatur (`TXK`) ab 27 °C, 30 °C und 35 °C, Tropennächte (`TNK` ≥ 20 °C) sowie die Jahreshöchsttemperatur.

## Methode
Aus den DWD-Rohdaten werden die jährlichen Kennzahlen aggregiert und zunächst über einen gleitenden 10-Jahres-Durchschnitt visualisiert. Anschließend werden statistische Trendmodelle (`PoissonRegressor` für Zähldaten, `LinearRegression` für Spitzentemperaturen) auf den Jahren 1958 bis 2010 trainiert und auf den Testjahren 2011 bis 2026 ehrlich gegen einen simplen historischen Mittelwert geprüft. Da das Wetter in der Realität stärker streut als eine ideale theoretische Verteilung, wird das 80-%-Vorhersageband anhand der tatsächlichen Modellabweichungen der Testjahre erweitert und auf das Endmodell (trainiert auf 1958–2026) angewendet.

## Ergebnis

![Entwicklung und Prognose der heißen Tage in Köln/Bonn](ergebnisse/heisse_tage_prognose.png)

* **Modellprüfung (Backtest 2011–2026 für ≥ 30 °C):** Das Poisson-Modell schlägt den alten Trainings-Durchschnitt (`7,8` Tage/Jahr) deutlich und senkt den mittleren Vorhersagefehler (MAE) von **8,27** auf **5,45 Tage**. Im reinen theoretischen Poisson-80-%-Band lagen jedoch nur **9 von 16 Testjahren** (statt der erwarteten ~13), weshalb das Band über die echten Test-Abweichungen (`-6,0` bis `+11,4` Tage) geweitet wurde.
* **Trend-Prognose für heiße Tage ≥ 30 °C (Endmodell 1958–2026):**

| Jahr | Prognose (Mittelwert) | Erweitertes 80-%-Band |
| :--- | :---: | :---: |
| **2030** | 18,7 Tage | 13 bis 30 Tage |
| **2035** | 20,6 Tage | 15 bis 32 Tage |
| **2040** | 22,8 Tage | 17 bis 34 Tage |

### Erweiterung: Extreme Hitze (≥ 35 °C) & Jahreshöchsttemperatur
Über eine parametrisierte Auswertungsfunktion (`erweiterung_prognose.py`) wurden zusätzlich die Tage ab 35 °C sowie die Jahreshöchsttemperatur modelliert:
* **Wüstentage (≥ 35 °C):** Während Tage über 35 °C bis in die 1990er-Jahre fast gar nicht auftraten, zeigt die Trendfortschreibung einen deutlichen Anstieg bei gleichzeitig starker Schwankungsbreite zwischen den einzelnen Jahren (`ergebnisse/prognose_35_grad.png`).
* **Jahreshöchsttemperatur:** Auch die jährlichen Spitzenwerte steigen im langfristigen Trend kontinuierlich an, wobei einzelne Ausreißer-Sommer weit über den Mittelwert hinausschlagen können (`ergebnisse/prognose_hoechsttemp.png`).

## Grenzen der Analyse
* **Kleine Stichprobe für das Band:** Das erweiterte Unsicherheitsband beruht auf nur 16 Abweichungen aus den Testjahren; das 10-%- und 90-%-Quantil ist daher nur eine grobe Schätzung.
* **Vorsichtige Obergrenze:** Die Abweichungen stammen von einem Modell, das nur bis 2010 trainiert war, und enthalten dessen Unterschätzung der jüngsten Hitzesommer. Für das Endmodell ist das obere Ende des Bandes daher wahrscheinlich eher vorsichtig angesetzt, was sich statistisch aber nicht belegen lässt.
* **Kein absoluter Höchstwert:** Ein 80-%-Band bedeutet, dass im Schnitt jedes zehnte Jahr nach oben ausbrechen darf – das Extremjahr 2026 mit 37 heißen Tagen läge beispielsweise außerhalb dieses Korridors.
* **Keine Klimaprojektion:** Die Prognose ist eine rein statistische Fortschreibung des bisherigen Trends (rund 2 % mehr heiße Tage pro Jahr). Das Modell weiß nichts über zukünftige Treibhausgas-Emissionen, Kipppunkte oder Klimapolitik.

## Projektstruktur & Starten

### Voraussetzungen
Benötigt wird Python (ab 3.10) mit folgenden Bibliotheken:
```bash
python -m pip install pandas matplotlib scikit-learn
```
Daten ablegen: Lade die historischen und aktuellen Tageswerte (KL) für die Station Köln/Bonn (Stations-ID 02667) vom DWD Open Data Server herunter und lege beide .zip-Dateien unverändert in den Ordner rohdaten/.

### Ablauf der Skripte
1. `daten.py`: Liest die DWD-ZIP-Archive aus dem Ordner `rohdaten/` direkt ohne Entpacken ein und bereinigt Dubletten.
2. `schritt1_laden.py`: Prüft den geladenen Gesamtdatensatz (Zeilenanzahl, erstes und letztes Datum).
3. `schritt2_zaehlen.py`: Berechnet die jährlichen Temperatur-Kennzahlen und speichert `ergebnisse/jahreswerte.csv`.
4. `schritt3_diagramm.py`: Erstellt das Balkendiagramm der historischen heißen Tage inklusive 10-Jahres-Trend (`ergebnisse/heisse_tage.png`).
5. `schritt4_prognose.py`: Führt den Backtest (Training bis 2010, Test 2011–2026) gegen den historischen Durchschnitt aus.
6. `schritt5_unsicherheit.py`: Berechnet das erweiterte 80-%-Band und erzeugt die Zukunftsprognose bis 2040 (`ergebnisse/heisse_tage_prognose.png`).
7. `erweiterung_prognose.py`: Führt die modulare Prognose für 30 °C, 35 °C und die Jahreshöchsttemperatur aus.

Einfach der Reihe nach im Terminal ausführen:
```bash
python schritt1_laden.py
python schritt2_zaehlen.py
python schritt3_diagramm.py
python schritt4_prognose.py
python schritt5_unsicherheit.py
python erweiterung_prognose.py
```
