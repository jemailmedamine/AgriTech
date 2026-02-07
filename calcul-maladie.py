import requests
import pandas as pd
import numpy as np
from datetime import datetime, timedelta, date
import time
import py_eureka_client.eureka_client as eureka_client

# === Chargement de la configuration depuis Spring Cloud Config Server ===
def load_config():
    url = "http://localhost:8888/calcul-maladie/default"  # {application}/{profile}
    try:
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()
        # Les propriétés sont dans data["propertySources"][0]["source"]
        props = data["propertySources"][0]["source"]
        print("Configuration chargée depuis Config Server")
        print(f"Application: {props.get('spring.application.name')}")
        print(f"Port fictif: {props.get('instance.port')}")
        return props
    except Exception as e:
        print(f"Erreur chargement config : {e}. Utilisation de valeurs par défaut.")
        # Fallback local si Config Server indisponible
        return {
            "spring.application.name": "calcul-maladie",
            "instance.port": 8000,
            "eureka.client.service-url.defaultZone": "http://localhost:8765/eureka/",
            "eureka.instance.hostName": "localhost",
            "api.terrains.url": "http://localhost:5000/api/Terrains",
            "api.resultat.url": "http://localhost:8760/maladie_resultat/resultat",  # via Gateway !
            "api.meteo.url": "http://localhost:8760/maladie_resultat/meteo",
        }

config = load_config()

# === Paramètres ===
APP_NAME = config.get("spring.application.name", "calcul-maladie")
INSTANCE_PORT = int(config.get("instance.port", 8000))
EUREKA_URL = config.get("eureka.client.service-url.defaultZone", "http://localhost:8765/eureka/")
HOST_NAME = config.get("eureka.instance.hostName", "localhost")

API_TERRAINS = config.get("api.terrains.url", "http://localhost:5000/api/Terrains")
API_RESULTAT = config.get("api.resultat.url", "http://localhost:8760/maladie_resultat/resultat")
API_DB_METEO = config.get("api.meteo.url", "http://localhost:8760/maladie_resultat/meteo")

# === Enregistrement Eureka ===
try:
    eureka_client.init(eureka_server=EUREKA_URL,
                       app_name=APP_NAME,
                       instance_port=INSTANCE_PORT,
                       instance_host=HOST_NAME,
                       renewal_interval_in_secs=10,
                       duration_in_secs=30)
    print(f"Microservice {APP_NAME} enregistré dans Eureka")
except Exception as e:
    print(f"Impossible de s'enregistrer dans Eureka : {e}")

pd.set_option('display.max_columns', None)
pd.set_option('display.width', 2000)
pd.set_option('display.max_rows', None) 








def select_logs_lats():
    #url = "http://localhost:5000/api/Terrains"
    url = API_TERRAINS
    
    response = requests.get(url)
    response.raise_for_status()  # erreur si HTTP != 200

    terrains = response.json()  # liste de dictionnaires
    rows = []

    for t in terrains:
        row = {
            "id": t.get("idTerrain"),
            "log": t.get("longi"),
            "lat": t.get("lat")
        }
        rows.append(row)
        print(f"ID: {row['id']}, long: {row['log']}, lat: {row['lat']}")

    return rows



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


def insert_Maladie(maladie, txt, date_seule, idt):
    #url = "http://localhost:3012/resultat"
    url=API_RESULTAT

    now = datetime.now().isoformat()
    if isinstance(date_seule, (datetime, date)):
        jour = date_seule.isoformat()
    else:
        jour = date_seule
        
    payload = {
        "maladie": maladie,
        "description": txt,
        "jour": jour,
        "idTerrain": idt,
        "createdAt": now,
        "updatedAt": now
    }

    response = requests.post(url, json=payload)

    if response.status_code == 201:
        return response.json()
    else:
        raise Exception(f"Erreur API : {response.status_code} - {response.text}")
    
def insert_meteo(df, terrain_id):
    #url = "http://localhost:3012/meteo"
    url = API_DB_METEO
    now = datetime.now().isoformat()  # toujours ISO pour JSON
    
        
    results = []

    for _, row in df.iterrows():
        # récupérer la date et convertir en ISO
        date_h = row["time"]
        if hasattr(date_h, "isoformat"):
            date_h = date_h.isoformat()
        payload = {
            "temperature_2m_c": row["temperature_2m (°C)"],
            "precipitation_mm": row["precipitation (mm)"],
            "wind_speed_10m_m_s": row["wind_speed_10m (m/s)"],
            "relative_humidity_2m_pct": row["relative_humidity_2m (%)"],
            "date_H": date_h,          # datetime ou string ISO
            "createdAt": now,
            "updatedAt": now,
            "idTerrain": terrain_id
        }

        response = requests.post(url, json=payload)

        if response.status_code == 201:
            results.append(response.json())
        else:
            raise Exception(
                f"Erreur API Meteo : {response.status_code} - {response.text}"
            )

    return results
    
def ForCalcule(df,minT,maxT,rh):
    interval = []
    s = 0
    DebFin=[]
    debut=-1
    fin=-1
    for i in range(len(df)):
        temp = df.iloc[i]["temperature_2m (°C)"]
        hum  = df.iloc[i]["relative_humidity_2m (%)"]
        
        if (temp >= minT and temp <= maxT and hum >= rh):
            if(s==0):
                debut=i
            s += 1
            
            #print(" oui ",s)
        else:
            #print(" non ",s)
            if s>0 :
                fin=i-1
                interval.append(s-1)
                DebFin.append([debut,fin])
                s = 0
                debut=-1
                fin=-1
    return s,i,debut,interval,DebFin

'''def testRecursive(rh,minT,maxT,min_hc,max_hc,df,idt,log,lat,nbr):
    interval = []
    s = 0
    DebFin=[]
    debut=-1
    fin=-1
    s,i,debut,interval,DebFin=ForCalcule(df,minT,maxT,rh)
    deuxiemeTentative=0
    if( s>0 and i==len(df)-1):
        
        fin=i
        DebFin.append([debut,fin])
        interval.append(s-1)
        # lancer une autre foix day+1 !!!!!!!!!!!!!!!
        #=>deuxiemeTentative
        deuxiemeTentative=1
        #traitement de jous de plus 
        #df2=api_meteo(log,lat,nbr+1)
        #s2,i2,debut2,interval2,DebFin2=ForCalcule(df2,minT,maxT,rh)'''

def fake_df2():
    # Jour suivant (24h)
    start = datetime(2025, 9, 10, 0, 0)
    times = [start + timedelta(hours=i) for i in range(24)]

    data = {
        "time": times,
        "temperature_2m (°C)": [18]*6 + [10]*18,  # conditions OK au début de journée
        "precipitation (mm)": [0]*24,
        "wind_speed_10m (m/s)": [2]*24,
        "relative_humidity_2m (%)": [90]*6 + [70]*18,  # humidité haute seulement le matin
    }

    return pd.DataFrame(data)

def testMaladie(exiteDB,df,idt,log,lat,nbr,rh,minT,maxT,min_hc,max_hc,maladieTxt,df2):
    interval = []
    s = 0
    DebFin=[]
    debut=-1
    fin=-1
    s,i,debut,interval,DebFin=ForCalcule(df,minT,maxT,rh)
    deuxiemeTentative=0
    if( s>0 and i==len(df)-1):
        
        fin=i
        DebFin.append([debut,fin])
        interval.append(s-1)
        # lancer une autre foix day+1 !!!!!!!!!!!!!!!
        print("=====>deuxiemeTentative !!!!!!!!!!!!!!!!!")
        deuxiemeTentative=1
        #traitement de jous de plus 
        #df2=api_meteo(log,lat,nbr+1)
        #s2,i2,debut2,interval2,DebFin2=ForCalcule(df2,minT,maxT,rh)
        
        
    print("DebFins:", DebFin)
    print("Intervals:", interval)
    existe=0
    v=-1
    for val in range (len(interval)):
        if (interval[val] >= min_hc and interval[val] <= max_hc) or (interval[val]>max_hc):
            print("⚠️ "+maladieTxt+" détectée")
            existe=1
            v=val
            break
    if(existe==1):
        valu = df.iloc[1]["time"]
        date_seule =  valu.date()
        #print("wwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwww")
        #print(date_seule)
        #print("wwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwww")
        debut=DebFin[v][0]
        fin=DebFin[v][1]
        valuD=df.iloc[debut]["time"]
        HD=valuD.strftime("%H:%M")
        valuF=df.iloc[fin]["time"]
        HF=valuF.strftime("%H:%M")
        txt=maladieTxt+" prévue le "+str(date_seule)+" à partir de l'heur "+str(HD)+" à l'heur "+ str(HF)+". Mesures préventives conseillées."
        print(txt)
        insert_Maladie(maladieTxt, txt, date_seule,idt)
        #dayss=date.today() + timedelta(days=nbr)
        if exiteDB==0:
            insert_meteo(df,idt)
        #insert_meteo(df,idt)
        return 1,df2
    else:
        if deuxiemeTentative==0:
            return 0,df2
        else:
            #traitement de jous de plus
            if df2.empty:
                df2=api_meteo(log,lat,nbr+1)
            #df2=fake_df2()
            s2,i2,debut2,interval2,DebFin2=ForCalcule(df2,minT,maxT,rh)
            if( s2>0 and i2==len(df2)-1):
                fin2=i2
                DebFin2.append([debut2,fin2])
                interval2.append(s2-1)
            if len(DebFin2) == 0:
                #print("oui")
                # rien trouvé dans df2 → pas de maladie
                return 0, df2
            if(DebFin2[0][0]!=0):
                #print("oui")
                return 0,df2
            else:
                print("taffique bien papa")
                x=interval2[0]+interval[len(interval)-1]
                if (x >= min_hc and x <= max_hc) or (x>max_hc):
                    print("⚠️ "+maladieTxt+" détectée")
                    valu1 = df.iloc[1]["time"]
                    date_seule1 = valu1.date()
                    valu2 = df2.iloc[1]["time"]
                    date_seule2 = valu2.date()
                    debut=DebFin[len(DebFin)-1][0]
                    fin=DebFin2[0][1]
                    valuD=df.iloc[debut]["time"]
                    HD=valuD.strftime("%H:%M")
                    valuF=df2.iloc[fin]["time"]
                    HF=valuF.strftime("%H:%M")
                    txt=maladieTxt+" prévue à partir de "+str(date_seule1)+" à l'heur "+str(HD)+" jusqu'à l'heur "+ str(HF)+" de "+str(date_seule2)+". Mesures préventives conseillées."
                    print(txt)
                    insert_Maladie(maladieTxt, txt, date_seule1,idt)
                    if exiteDB==0:
                        insert_meteo(df,idt)
                    #insert_meteo(df,idt)
                    insert_meteo(df2,idt)
                    #insert_Maladie(maladieTxt, txt, date_seule1,3)
                    #insert_meteo(df,3)
                    #insert_meteo(df2,3)
                    
                    return 1,df2
                else:
                    return 0,df2
    
        
          
       

    
    

def cacluleMaladie(exiteDB,df,idt,log,lat,nbr):
    df2= pd.DataFrame()
    print("------------- Test Brune---------------")
    rh = 85
    minT = 15
    maxT = 25
    min_hc = 4
    max_hc = 6
    maladieTxt="Rouille Brune"
    #testMaladie(exiteDB,df,idt,log,lat,nbr,rh,minT,maxT,min_hc,max_hc,maladieTxt,df2)
    mal,df2=testMaladie(exiteDB,df,idt,log,lat,nbr,rh,minT,maxT,min_hc,max_hc,maladieTxt,df2)
    print("---------------------------------------")
    if mal==0:
        print("------------- Test Jaune---------------")
        rh = 87
        minT = 7
        maxT = 18
        min_hc = 4
        max_hc = 6
        maladieTxt="Rouille Jaune"
        #testMaladie(exiteDB,df,idt,log,lat,nbr,rh,minT,maxT,min_hc,max_hc,maladieTxt,df2)
        mal,df2=testMaladie(exiteDB,df,idt,log,lat,nbr,rh,minT,maxT,min_hc,max_hc,maladieTxt,df2)
        print("---------------------------------------")
        if mal==0:
            print("----------Test Septoriose--------------")
            rh = 90
            minT =15
            maxT = 20
            min_hc = 20
            max_hc = 48
            maladieTxt="Rouille Septoriose"
            #testMaladie(exiteDB,df,idt,log,lat,nbr,rh,minT,maxT,min_hc,max_hc,maladieTxt,df2)
            mal,df2=testMaladie(exiteDB,df,idt,log,lat,nbr,rh,minT,maxT,min_hc,max_hc,maladieTxt,df2)
            print("---------------------------------------")
            if mal==0:
                print("------------- Test Noire---------------")
                rh = 90
                minT = 15
                maxT = 30
                min_hc = 6
                max_hc = 8
                maladieTxt="Rouille Noire"
                #testMaladie(exiteDB,df,idt,log,lat,nbr,rh,minT,maxT,min_hc,max_hc,maladieTxt,df2)
                mal,df2=testMaladie(exiteDB,df,idt,log,lat,nbr,rh,minT,maxT,min_hc,max_hc,maladieTxt,df2)
                print("---------------------------------------")
                if mal==0:
                    maladieTxt="Pas de maladie"
                    valu = df.iloc[1]["time"]
                    # Convertir en datetime si nécessaire
                    if isinstance(valu, str):
                        valu = pd.to_datetime(valu)
                    date_seule =  valu.date()
                    txt="Il n'a pas de maladie pour ce jour "+str(date_seule)
                    print(txt)
                    insert_Maladie(maladieTxt, txt, date_seule,idt)
                    if exiteDB==0:
                        insert_meteo(df,idt)
                    if df2.empty == False:
                        insert_meteo(df2,idt)
    

def fake_df():
    # Simuler un jour entier (24h)
    start = datetime(2025, 9, 9, 0, 0)
    times = [start + timedelta(hours=i) for i in range(24)]

    data = {
        "time": times,
        "temperature_2m (°C)": [10]*20 + [18]*4,  # conditions valables seulement en fin de journée
        "precipitation (mm)": [0]*24,
        "wind_speed_10m (m/s)": [2]*24,
        "relative_humidity_2m (%)": [60]*20 + [90]*4,  # humidité haute seulement sur les 4 dernières heures
    }

    df = pd.DataFrame(data)
    return df


def select_meteo_from_api(idt, jour):
    #url = f"http://localhost:3012/meteo/by-terrain-date/{idt}/{jour}"
    url = API_METEO+f"/by-terrain-date/{idt}/{jour}"
    
    response = requests.get(url)
    response.raise_for_status()

    rows = response.json()  # liste de dictionnaires MongoDB

    # Convertir en DataFrame
    df = pd.DataFrame(rows)

    if df.empty:
        return df  # même comportement que la fonction originale

    # Renommer les colonnes (identique à l’ancienne fonction)
    df = df.rename(columns={
        "date_H": "time",
        "temperature_2m_c": "temperature_2m (°C)",
        "precipitation_mm": "precipitation (mm)",
        "wind_speed_10m_m_s": "wind_speed_10m (m/s)",
        "relative_humidity_2m_pct": "relative_humidity_2m (%)"
    })

    # Garder uniquement les colonnes utiles (même ordre)
    df = df[[
        "time",
        "temperature_2m (°C)",
        "precipitation (mm)",
        "wind_speed_10m (m/s)",
        "relative_humidity_2m (%)"
    ]]

    return df


def mainPrincipale():
    nbr=1
    jour=date.today() + timedelta(days=nbr)
    rows=select_logs_lats()
    if not rows:
        print("Aucun terrain récupéré → fin du traitement")
        return
    for i in range (len(rows)):
        try:
            exiteDB=0
            print("---> i= "+str(i)+", idt: "+str(rows[i]['id']))
            df=select_meteo_from_api(rows[i]['id'],jour)
            if df.empty == False:
                exiteDB=1
                print("ce jour "+str(jour)+" existe dans DB")
            else:
                lat = rows[i]['lat']
                lon = rows[i]['log']  # ou 'long' selon votre nom de champ

                # Vérification des coordonnées
                if not (-90 <= lat <= 90) or not (-180 <= lon <= 180):
                    print(f"Coordonnées invalides pour id Terrain {rows[i]['id']}: lat={lat}, lon={lon}")
                    df = pd.DataFrame()  # créer un df vide pour ne rien passer à cacluleMaladie
                else:
                    print("ce jour "+str(jour)+" n'existe pas dans DB")
                    print(f"Traitement pour le Terrain d'id Terrain: {rows[i]['id']}: lat={lat}, lon={lon}")
                    df = api_meteo(lon, lat, 1)
                    
            if df.empty == False:
                print(df)
                cacluleMaladie(exiteDB,df,rows[i]['id'],rows[i]['log'],rows[i]['lat'],nbr)
        except Exception as e:
            print(f"Erreur générale pour id {rows[i]['id']}: {e}")
            
        print("==============================================================")

# === Main avec boucle quotidienne ===
current_day = datetime.now().date()
try:
    print("@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@  Main P @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@")
    # On mémorise le jour actuel
    current_day = datetime.now()
    print("Demarage de nouveau jour: ",current_day)  # Premier affichage
    current_day=current_day.date()
    print("new day: ",current_day)
    mainPrincipale()
    print("@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@  Fin P @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@")
except Exception as e:
    print(f"Erreur critique dans mainPrincipale: {e}")
    print("@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@  Exception P @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@")
while True:
    print("Dans while")
    #try:
    dayH=datetime.now()
    today = dayH.date()
    if today != current_day:
        print("@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@  Main  @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@")
        print("Demarage de nouveau jour: ",dayH) 
        print("new day: ",today)
        current_day = today
        try:
            mainPrincipale()
        except Exception as e:
            print(f"Erreur lors du recalcul quotidien : {e}")
        print("@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@  Fin  @@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@")
    print("dayH: ",dayH)
    print("today: ",today)
    time.sleep(60)  # vérifie toutes les minutes
        
    #except Exception as e:
        #print(f"Erreur critique dans mainPrincipale: {e}")