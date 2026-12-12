from daten import lade_daten

df = lade_daten()

print("Anzahl der Zeilen:", len(df))
print("Erstes Datum:", df["datum"].min())
print("Letztes Datum:", df["datum"].max())