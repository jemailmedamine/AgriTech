import requests
import pandas as pd
import numpy as np
from datetime import datetime, timedelta, date
import time

# Paramètres de la requête
lat = 0
log= 0
nbr=1
def api_meteo(log,lat,nbr):
    
    today_local = date.today()
    dayss = today_local + timedelta(days=nbr)


    
    # Paramètres de la requête
    longitude = log
    latitude = lat
    parameters = "temperature_2m,precipitation,wind_speed_10m,relative_humidity_2m"
    startdate = today_local.strftime("%Y-%m-%d")
    enddate = dayss.strftime("%Y-%m-%d")

    # URL de l'API Open-Meteo
    url = f"https://api.open-meteo.com/v1/forecast?latitude={latitude}&longitude={longitude}&hourly={parameters}&start_date={startdate}&end_date={enddate}"
    print(f"  → Appel Open-Meteo : {url}")
    
    try:
        response = requests.get(url)
        #response.raise_for_status()
        data = response.json()
        if 'hourly' not in data:
            print("Réponse API invalide : pas de clé 'hourly'")
            return pd.DataFrame()
        
        df = pd.DataFrame({
            'time': data['hourly']['time'],
            'temperature_2m (°C)': data['hourly']['temperature_2m'],
            'precipitation (mm)': data['hourly']['precipitation'],
            'wind_speed_10m (m/s)': data['hourly']['wind_speed_10m'],
            'relative_humidity_2m (%)': data['hourly']['relative_humidity_2m']
        })
        #print("******************************************************")
        #print("df-1:")
        #print(df)
        # Conversion en datetime (local, car API locale)
        df["time"] = pd.to_datetime(df["time"])
        # Filtrer uniquement la date d'avance (J+1)
        df = df[df["time"].dt.date == dayss]
        #print("df-2:")
        #print(df)
        #print("******************************************************")
        pd.set_option('display.max_columns', None)
        pd.set_option('display.width', 2000)
        print(f"  → {len(df)} lignes pour {dayss}")
        print("affichage df dans fonction api_meteo")
        print(df)
        return df
    except requests.exceptions.HTTPError as e:
        print(f"  → Erreur HTTP {e.response.status_code if e.response else '?'} : {e}")
        return pd.DataFrame()
    except Exception as e:
        print(f"  → Erreur api_meteo : {type(e).__name__} → {str(e)}")
        return pd.DataFrame()



api_meteo(log,lat,nbr)