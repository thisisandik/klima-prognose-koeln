import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("ergebnisse/jahreswerte.csv")

df = df[df["jahr"] > 1957]

df["schnitt_10j"] = df["tage_ab_30"].rolling(10).mean()

plt.figure(figsize=(12, 6))

# farben = ["mediumseagreen" if tage < 10 else "lightcoral" for tage in df["tage_ab_30"]]
farben = "lightcoral"
plt.bar(df["jahr"], df["tage_ab_30"], color=farben, alpha=0.7, label="Heiße Tage (≥ 30 °C) pro Jahr")

plt.plot(df["jahr"], df["schnitt_10j"], color="darkred", linewidth=2.5, label="Gleitender 10-Jahres-Durchschnitt")

plt.title("Entwicklung der heißen Tage (ab 30 °C) in Köln/Bonn", fontsize=14, fontweight="bold")
plt.xlabel("Jahr", fontsize=12)
plt.ylabel("Anzahl der Tage pro Jahr", fontsize=12)
plt.legend(loc="upper left")
plt.grid(axis="y", linestyle="--", alpha=0.5)

plt.figtext(0.99, 0.01, "Daten: DWD, Station Köln/Bonn", horizontalalignment="right", fontsize=9, color="gray")

plt.tight_layout()

plt.savefig("ergebnisse/heisse_tage.png", dpi=150)

print("Diagramm wurde erfolgreich unter 'ergebnisse/heisse_tage.png' gespeichert!")
