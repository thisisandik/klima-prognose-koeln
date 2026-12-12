import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import poisson
from sklearn.linear_model import PoissonRegressor

df = pd.read_csv("ergebnisse/jahreswerte.csv")
df = df[df["jahr"] > 1957].copy()
df["jahr_verschoben"] = df["jahr"] - 1958

# ==========================================
# TEIL A: BACKTEST (2011 bis 2026)
# ==========================================
train = df[df["jahr"] <= 2010]
test = df[(df["jahr"] >= 2011) & (df["jahr"] <= 2026)].copy()

modell_bt = PoissonRegressor(alpha=0, max_iter=1000)
modell_bt.fit(train[["jahr_verschoben"]], train["tage_ab_30"])
test["vorhersage"] = modell_bt.predict(test[["jahr_verschoben"]])

unten_poisson, oben_poisson = poisson.interval(0.8, test["vorhersage"])
test["poisson_unten"] = unten_poisson
test["poisson_oben"] = oben_poisson

treffer_poisson = ((test["tage_ab_30"] >= test["poisson_unten"]) & 
                   (test["tage_ab_30"] <= test["poisson_oben"])).sum()

print("=== BACKTEST (2011 - 2026) ===")
print(f"Treffer im reinen Poisson-80%-Band: {treffer_poisson} von {len(test)} Jahren (Soll: ca. 13)")

abweichungen = test["tage_ab_30"] - test["vorhersage"]
puffer_unten = np.quantile(abweichungen, 0.10)  # typischerweise negativ (z.B. -5 Tage)
puffer_oben = np.quantile(abweichungen, 0.90)   # typischerweise positiv (z.B. +11 Tage)

print(f"Empirische Korrektur aus Testjahren: {puffer_unten:+.1f} bis {puffer_oben:+.1f} Tage")
print("-" * 55)

# ==========================================
# TEIL B: ENDMODELL (Trainiert auf 1958 - 2026)
# ==========================================
modell_final = PoissonRegressor(alpha=0, max_iter=1000)
modell_final.fit(df[["jahr_verschoben"]], df["tage_ab_30"])

zukunft_jahre = np.arange(2027, 2041)
df_zukunft = pd.DataFrame({
    "jahr": zukunft_jahre,
    "jahr_verschoben": zukunft_jahre - 1958
})

df_zukunft["prognose"] = modell_final.predict(df_zukunft[["jahr_verschoben"]])
df_zukunft["band_unten"] = np.maximum(0, df_zukunft["prognose"] + puffer_unten)
df_zukunft["band_oben"] = df_zukunft["prognose"] + puffer_oben

auswahl = df_zukunft[df_zukunft["jahr"].isin([2030, 2035, 2040])].copy()
tabelle_ausgabe = pd.DataFrame({
    "Jahr": auswahl["jahr"],
    "Prognose (Mittel)": auswahl["prognose"].round(1),
    "80%-Band (von - bis)": [
        f"{u:.0f} bis {o:.0f} Tage" for u, o in zip(auswahl["band_unten"], auswahl["band_oben"])
    ]
})

print("=== ZUKUNFTSPROGNOSE (ENDMODELL) ===")
print(tabelle_ausgabe.to_string(index=False))

# ==========================================
# TEIL C: DIAGRAMM MIT PROGNOSE & BAND
# ==========================================
df["schnitt_10j"] = df["tage_ab_30"].rolling(10).mean()

plt.figure(figsize=(13, 6))

plt.bar(df["jahr"], df["tage_ab_30"], color="lightcoral", alpha=0.85, label="Gemessene heiße Tage (1958–2026)")
plt.plot(df["jahr"], df["schnitt_10j"], color="darkred", linewidth=2.5, label="Gleitender 10-Jahres-Durchschnitt")

plt.bar(df_zukunft["jahr"], df_zukunft["prognose"], color="sandybrown", alpha=0.5, label="Prognose (Mittelwert 2027–2040)")
plt.fill_between(
    df_zukunft["jahr"], 
    df_zukunft["band_unten"], 
    df_zukunft["band_oben"], 
    color="moccasin", 
    alpha=0.6, 
    label="80%-Unsicherheitsband (erweitert)"
)
plt.plot(df_zukunft["jahr"], df_zukunft["prognose"], color="darkorange", linestyle="--", linewidth=2)

plt.axvline(x=2026.5, color="gray", linestyle=":", linewidth=1.5)

plt.title("Heiße Tage (≥ 30 °C) in Köln/Bonn: Messung (1958–2026) & Prognose bis 2040", fontsize=13, fontweight="bold")
plt.xlabel("Jahr", fontsize=11)
plt.ylabel("Anzahl der Tage pro Jahr", fontsize=11)
plt.legend(loc="upper left")
plt.grid(axis="y", linestyle="--", alpha=0.5)
plt.figtext(0.99, 0.01, "Daten: DWD, Station Köln/Bonn | Modell: Poisson-Regression mit empirischem 80%-Band", 
            horizontalalignment="right", fontsize=8.5, color="gray")

plt.tight_layout()
plt.savefig("ergebnisse/heisse_tage_prognose.png", dpi=150)
print("\nDiagramm erfolgreich unter 'ergebnisse/heisse_tage_prognose.png' gespeichert!")
