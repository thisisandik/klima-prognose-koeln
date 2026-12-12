import zipfile
import pandas as pd

# Hilfsfunktion, die eine ZIP-Datei einliest
def lade_dwd_zip(zip_pfad):
    with zipfile.ZipFile(zip_pfad, "r") as archiv:
        for dateiname in archiv.namelist():
            if "produkt_klima_tag" in dateiname:
                with archiv.open(dateiname) as datei:
                    df = pd.read_csv(datei, sep=";", skipinitialspace=True, na_values=["-999"])
                    return df

# HAUPTPROGRAMM

zip1 = "rohdaten/tageswerte_KL_02667_19570701_20251231_hist.zip" 
zip2 = "rohdaten/tageswerte_KL_02667_akt.zip"

df_hist = lade_dwd_zip(zip1)
df_akt = lade_dwd_zip(zip2)

df_gesamt = pd.concat([df_hist, df_akt], ignore_index=True)

df_gesamt["MESS_DATUM"] = pd.to_datetime(df_gesamt["MESS_DATUM"].astype(str), format="%Y%m%d")

df_gesamt = df_gesamt.drop_duplicates(subset=["MESS_DATUM"])

df_gesamt = df_gesamt.sort_values(by="MESS_DATUM")

print("Anzahl der Zeilen:", len(df_gesamt))
print("Erstes Datum:", df_gesamt["MESS_DATUM"].min())
print("Letztes Datum:", df_gesamt["MESS_DATUM"].max())