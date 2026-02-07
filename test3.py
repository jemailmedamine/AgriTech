import requests
import pandas as pd
import datetime as dt

# Paramètres de la requête
latitude = 36.7380
longitude = 9.1631
parameters = "temperature_2m,precipitation,wind_speed_10m,relative_humidity_2m"
startdate = dt.datetime.utcnow().strftime("%Y-%m-%d")
enddate = (dt.datetime.utcnow() + dt.timedelta(days=1)).strftime("%Y-%m-%d")

# URL de l'API Open-Meteo
url = f"https://api.open-meteo.com/v1/forecast?latitude={latitude}&longitude={longitude}&hourly={parameters}&start_date={startdate}&end_date={enddate}"

try:
    response = requests.get(url)
    data = response.json()
    df = pd.DataFrame({
        'time': data['hourly']['time'],
        'temperature_2m (°C)': data['hourly']['temperature_2m'],
        'precipitation (mm)': data['hourly']['precipitation'],
        'wind_speed_10m (m/s)': data['hourly']['wind_speed_10m'],
        'relative_humidity_2m (%)': data['hourly']['relative_humidity_2m']
    })
    # Configurer pandas pour afficher toutes les colonnes
    pd.set_option('display.max_columns', None)
    pd.set_option('display.width', 2000)
    #pd.set_option('display.width', None)
    print(df)
except Exception as e:
    print(f"Erreur lors de la requête : {e}")