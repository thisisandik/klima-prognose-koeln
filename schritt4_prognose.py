import pandas as pd
from sklearn.linear_model import PoissonRegressor
from sklearn.metrics import mean_absolute_error

df = pd.read_csv("ergebnisse/jahreswerte.csv")
df = df[df["jahr"] > 1957].copy()

df["jahr_verschoben"] = df["jahr"] - 1958

train = df[df["jahr"] <= 2010]
test = df[(df["jahr"] >= 2011) & (df["jahr"] <= 2026)]

X_train = train[["jahr_verschoben"]]
y_train = train["tage_ab_30"]

X_test = test[["jahr_verschoben"]]
y_test = test["tage_ab_30"]

durchschnitt_train = y_train.mean()
vorhersage_vergleich = [durchschnitt_train] * len(test)

modell = PoissonRegressor(alpha=0, max_iter=1000)
modell.fit(X_train, y_train)

vorhersage_modell = modell.predict(X_test)

mae_vergleich = mean_absolute_error(y_test, vorhersage_vergleich)
mae_modell = mean_absolute_error(y_test, vorhersage_modell)

print(f"Trainings-Durchschnitt (1958-2010): {durchschnitt_train:.1f} heiße Tage/Jahr")
print(f"Mittlerer Fehler Vergleichsrechnung (MAE): {mae_vergleich:.2f} Tage")
print(f"Mittlerer Fehler Poisson-Modell (MAE):     {mae_modell:.2f} Tage")
print("-" * 60)

ergebnis_tabelle = pd.DataFrame({
    "Jahr": test["jahr"].values,
    "Tatsächlich": y_test.values,
    "Vergleich (Schnitt)": [round(x, 1) for x in vorhersage_vergleich],
    "Poisson-Modell": [round(x, 1) for x in vorhersage_modell]
})

print(ergebnis_tabelle.to_string(index=False))
