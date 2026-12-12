import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import poisson
from sklearn.linear_model import PoissonRegressor, LinearRegression

df = pd.read_csv("ergebnisse/jahreswerte.csv")
df = df[df["jahr"] > 1957].copy()
df["jahr_verschoben"] = df["jahr"] - 1958

def prognose(spalte, titel_text, y_label, dateiname, ist_zaehldaten=True):
    print(f"\n{'='*60}")
    print(f"AUSWERTUNG FÜR: {titel_text} ({spalte})")
    print(f"{'='*60}")

    train = df[df["jahr"] <= 2010]
    test = df[(df["jahr"] >= 2011) & (df["jahr"] <= 2026)].copy()

    if ist_zaehldaten:
        modell_bt = PoissonRegressor(alpha=0, max_iter=1000)
        modell_final = PoissonRegressor(alpha=0, max_iter=1000)
    else:
        modell_bt = LinearRegression()
        modell_final = LinearRegression()

    modell_bt.fit(train[["jahr_verschoben"]], train[spalte])
    test["vorhersage"] = modell_bt.predict(test[["jahr_verschoben"]])

    if ist_zaehldaten:
        unten_p, oben_p = poisson.interval(0.8, test["vorhersage"])
        treffer = ((test[spalte] >= unten_p) & (test[spalte] <= oben_p)).sum()
        print(f"Treffer im reinen Poisson-80%-Band: {treffer} von {len(test)} Jahren")

    abweichungen = test[spalte] - test["vorhersage"]
    puffer_unten = np.quantile(abweichungen, 0.10)
    puffer_oben = np.quantile(abweichungen, 0.90)
    print(f"Empirische Korrektur (Testjahre): {puffer_unten:+.1f} bis {puffer_oben:+.1f}")

    modell_final.fit(df[["jahr_verschoben"]], df[spalte])

    zukunft_jahre = np.arange(2027, 2041)
    df_zukunft = pd.DataFrame({
        "jahr": zukunft_jahre,
        "jahr_verschoben": zukunft_jahre - 1958
    })

    df_zukunft["prognose"] = modell_final.predict(df_zukunft[["jahr_verschoben"]])
    df_zukunft["band_unten"] = df_zukunft["prognose"] + puffer_unten
    df_zukunft["band_oben"] = df_zukunft["prognose"] + puffer_oben

    if ist_zaehldaten:
        df_zukunft["band_unten"] = np.maximum(0, df_zukunft["band_unten"])

    auswahl = df_zukunft[df_zukunft["jahr"].isin([2030, 2035, 2040])]
    einheit = "Tage" if ist_zaehldaten else "°C"
    tabelle = pd.DataFrame({
        "Jahr": auswahl["jahr"],
        "Prognose (Mittel)": auswahl["prognose"].round(1),
        "80%-Band": [f"{u:.1f} bis {o:.1f} {einheit}" for u, o in zip(auswahl["band_unten"], auswahl["band_oben"])]
    })
    print("\nPrognose-Tabelle:")
    print(tabelle.to_string(index=False))

    schnitt_10j = df[spalte].rolling(10).mean()
    plt.figure(figsize=(13, 6))

    if ist_zaehldaten:
        plt.bar(df["jahr"], df[spalte], color="lightcoral", alpha=0.85, label="Messung (1958–2026)")
    else:
        plt.plot(df["jahr"], df[spalte], color="lightcoral", marker="o", markersize=4, alpha=0.7, label="Messung (1958–2026)")

    plt.plot(df["jahr"], schnitt_10j, color="darkred", linewidth=2.5, label="Gleitender 10-Jahres-Durchschnitt")

    plt.fill_between(df_zukunft["jahr"], df_zukunft["band_unten"], df_zukunft["band_oben"],
                     color="moccasin", alpha=0.6, label="80%-Unsicherheitsband (aus Backtest)")
    plt.plot(df_zukunft["jahr"], df_zukunft["prognose"],
             color="darkorange", linestyle="--", linewidth=2, label="Prognose (2027–2040)")

    plt.axvline(x=2026.5, color="gray", linestyle=":", linewidth=1.5)
    plt.title(f"{titel_text} in Köln/Bonn: Messung & Prognose bis 2040", fontsize=13, fontweight="bold")
    plt.xlabel("Jahr", fontsize=11)
    plt.ylabel(y_label, fontsize=11)
    plt.legend(loc="upper left")
    plt.grid(axis="y", linestyle="--", alpha=0.5)
    plt.figtext(0.99, 0.01, "Daten: DWD, Station Köln/Bonn", horizontalalignment="right", fontsize=8.5, color="gray")

    plt.tight_layout()
    speicherpfad = f"ergebnisse/{dateiname}"
    plt.savefig(speicherpfad, dpi=150)
    plt.close() 
    print(f"Diagramm gespeichert unter: {speicherpfad}")

# ==========================================
# AUFRUF DER FUNKTION FÜR ALLE DREI KENNZAHLEN
# ==========================================
prognose(
    spalte="tage_ab_30",
    titel_text="Heiße Tage (≥ 30 °C)",
    y_label="Anzahl der Tage pro Jahr",
    dateiname="prognose_30_grad.png",
    ist_zaehldaten=True
)

prognose(
    spalte="tage_ab_35",
    titel_text="Wüstentage (≥ 35 °C)",
    y_label="Anzahl der Tage pro Jahr",
    dateiname="prognose_35_grad.png",
    ist_zaehldaten=True
)

prognose(
    spalte="jahreshoechsttemp",
    titel_text="Jahreshöchsttemperatur",
    y_label="Temperatur in °C",
    dateiname="prognose_hoechsttemp.png",
    ist_zaehldaten=False
)
