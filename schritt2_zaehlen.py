import os
from daten import lade_daten

df = lade_daten()

df["jahr"] = df["datum"].dt.year

df = df[df["jahr"] > 1957]

jahreswerte = df.groupby("jahr").agg(
    tage_ab_27=("TXK", lambda s: (s >= 27).sum()),
    tage_ab_30=("TXK", lambda s: (s >= 30).sum()),
    tage_ab_35=("TXK", lambda s: (s >= 35).sum()),
    tropennaechte_ab_20=("TNK", lambda s: (s >= 20).sum()),
    jahreshoechsttemp=("TXK", "max")
)

os.makedirs("ergebnisse", exist_ok=True)
jahreswerte.to_csv("ergebnisse/jahreswerte.csv")

print("Fertig! Hier sind die letzten 10 Jahre als Vorschau:")
print(jahreswerte.tail(10))