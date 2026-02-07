from typing import List, Optional
import requests
from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel
import mysql.connector
from mysql.connector import Error
import uvicorn
import py_eureka_client.eureka_client as eureka_client


# === Chargement de la configuration depuis Spring Cloud Config Server ===
def load_config():
    # Adaptez ici : nom de votre application dans Config Server et profile (default, dev, prod...)
    config_server_url = "http://localhost:8888/gestion-owners/default"  # {application}/{profile}
    
    try:
        response = requests.get(config_server_url)
        response.raise_for_status()
        data = response.json()
        # Les propriétés sont dans la première source
        props = data["propertySources"][0]["source"]
        print("Configuration chargée depuis Spring Cloud Config Server ✅")
        return props
    except Exception as e:
        print(f"Erreur chargement config depuis Config Server : {e}")
        print("Utilisation de valeurs par défaut (fallback local)")
        # === Valeurs par défaut si Config Server indisponible ===
        return {
            "spring.application.name": "gestion-owners",
            "server.port": 8021,
            "eureka.client.service-url.defaultZone": "http://localhost:8765/eureka/",  # URL de votre Eureka Server
            "eureka.instance.hostname": "localhost",
            # Config MySQL par défaut
            "spring.datasource.url": "jdbc:mysql://localhost:3306/tbena_spring_ms_gestion_owners",  # on extraira host/db
            "spring.datasource.username": "root",
            "spring.datasource.password": "",
        }

config = load_config()

# === Extraction des paramètres ===
APP_NAME = config.get("spring.application.name", "gestion-owners")
INSTANCE_PORT = int(config.get("server.port", 8021))
EUREKA_URL = config.get("eureka.client.service-url.defaultZone", "http://localhost:8765/eureka/")
HOST_NAME = config.get("eureka.instance.hostname", "localhost")

# === Extraction config MySQL depuis les props Spring (format jdbc typique) ===
jdbc_url = config.get("spring.datasource.url", "jdbc:mysql://localhost:3306/tbena_spring_ms_gestion_owners")
# Parse simple : jdbc:mysql://host:port/database
if jdbc_url.startswith("jdbc:mysql://"):
    parts = jdbc_url[13:].split("/")
    db_host_port = parts[0]
    db_name = parts[1].split("?")[0] if "?" in parts[1] else parts[1]
    db_host = db_host_port.split(":")[0]
    db_port = int(db_host_port.split(":")[1]) if ":" in db_host_port else 3306
else:
    db_host, db_name, db_port = "localhost", "tbena_spring_ms_gestion_owners", 3306

db_config = {
    "host": db_host,
    "port": db_port,
    "user": config.get("spring.datasource.username", "root"),
    "password": config.get("spring.datasource.password", ""),
    "database": db_name
}






app = FastAPI(
    title="API Gestion Owners et Stores",
    description="Endpoints CRUD pour les tables owners et store"
)

# === Configuration de la base de données (à adapter) ===
db_config = {
    "host": "localhost",
    "user": "root",          # changez si nécessaire
    "password": "",          # mettez votre mot de passe MySQL
    "database": "tbena_spring_ms_gestion_owners"  # nom de votre base
}

def get_db_connection():
    try:
        conn = mysql.connector.connect(**db_config)
        return conn
    except Error as e:
        raise HTTPException(status_code=500, detail=f"Erreur de connexion DB : {str(e)}")


# === Modèles Pydantic ===

class OwnerCreate(BaseModel):
    nom: str
    prenom: str
    tel: Optional[str] = None

class Owner(OwnerCreate):
    ido: int

class StoreCreate(BaseModel):
    nom: str
    adress: str
    tel: str
    ido: Optional[int] = None  # peut être null

class Store(StoreCreate):
    ids: int


# === CRUD pour Owners ===

@app.post("/owners", response_model=Owner, status_code=status.HTTP_201_CREATED)
def create_owner(owner: OwnerCreate):
    conn = get_db_connection()
    cursor = conn.cursor()
    query = "INSERT INTO owners (nom, prenom, tel) VALUES (%s, %s, %s)"
    values = (owner.nom, owner.prenom, owner.tel)
    try:
        cursor.execute(query, values)
        conn.commit()
        new_id = cursor.lastrowid
    except Error as e:
        conn.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        cursor.close()
        conn.close()
    return Owner(ido=new_id, **owner.dict())


@app.get("/owners", response_model=List[Owner])
def get_all_owners():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM owners")
    owners = cursor.fetchall()
    cursor.close()
    conn.close()
    return owners


@app.get("/owners/{ido}", response_model=Owner)
def get_owner(ido: int):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM owners WHERE ido = %s", (ido,))
    owner = cursor.fetchone()
    cursor.close()
    conn.close()
    if not owner:
        raise HTTPException(status_code=404, detail="Owner non trouvé")
    return owner


@app.put("/owners/{ido}", response_model=Owner)
def update_owner(ido: int, owner: OwnerCreate):
    conn = get_db_connection()
    cursor = conn.cursor()
    query = "UPDATE owners SET nom = %s, prenom = %s, tel = %s WHERE ido = %s"
    values = (owner.nom, owner.prenom, owner.tel, ido)
    try:
        cursor.execute(query, values)
        conn.commit()
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Owner non trouvé")
    except Error as e:
        conn.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        cursor.close()
        conn.close()
    return Owner(ido=ido, **owner.dict())


@app.delete("/owners/{ido}", status_code=status.HTTP_204_NO_CONTENT)
def delete_owner(ido: int):
    conn = get_db_connection()
    cursor = conn.cursor()
    # Protection : impossible de supprimer si des stores sont liés
    cursor.execute("SELECT COUNT(*) FROM store WHERE ido = %s", (ido,))
    if cursor.fetchone()[0] > 0:
        raise HTTPException(status_code=400, detail="Impossible de supprimer : des stores sont associés")
    
    cursor.execute("DELETE FROM owners WHERE ido = %s", (ido,))
    conn.commit()
    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Owner non trouvé")
    cursor.close()
    conn.close()
    return None


# === CRUD pour Store ===

@app.post("/stores", response_model=Store, status_code=status.HTTP_201_CREATED)
def create_store(store: StoreCreate):
    conn = get_db_connection()
    cursor = conn.cursor()
    query = "INSERT INTO store (nom, adress, tel, ido) VALUES (%s, %s, %s, %s)"
    values = (store.nom, store.adress, store.tel, store.ido)
    try:
        cursor.execute(query, values)
        conn.commit()
        new_id = cursor.lastrowid
    except Error as e:
        conn.rollback()
        if "foreign key constraint" in str(e).lower():
            raise HTTPException(status_code=400, detail="ido invalide (owner inexistant)")
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        cursor.close()
        conn.close()
    return Store(ids=new_id, **store.dict())


@app.get("/stores", response_model=List[Store])
def get_all_stores():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM store")
    stores = cursor.fetchall()
    cursor.close()
    conn.close()
    return stores


@app.get("/stores/{ids}", response_model=Store)
def get_store(ids: int):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM store WHERE ids = %s", (ids,))
    store = cursor.fetchone()
    cursor.close()
    conn.close()
    if not store:
        raise HTTPException(status_code=404, detail="Store non trouvé")
    return store


@app.put("/stores/{ids}", response_model=Store)
def update_store(ids: int, store: StoreCreate):
    conn = get_db_connection()
    cursor = conn.cursor()
    query = "UPDATE store SET nom = %s, adress = %s, tel = %s, ido = %s WHERE ids = %s"
    values = (store.nom, store.adress, store.tel, store.ido, ids)
    try:
        cursor.execute(query, values)
        conn.commit()
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Store non trouvé")
    except Error as e:
        conn.rollback()
        if "foreign key constraint" in str(e).lower():
            raise HTTPException(status_code=400, detail="ido invalide (owner inexistant)")
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        cursor.close()
        conn.close()
    return Store(ids=ids, **store.dict())


@app.delete("/stores/{ids}", status_code=status.HTTP_204_NO_CONTENT)
def delete_store(ids: int):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM store WHERE ids = %s", (ids,))
    conn.commit()
    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Store non trouvé")
    cursor.close()
    conn.close()
    return None



# === Enregistrement dans Eureka ===
# Variable globale pour éviter de lancer plusieurs fois
_eureka_initialized = False

@app.on_event("startup")
async def startup_event():
    global _eureka_initialized
    if _eureka_initialized:
        return

    try:
        # Utilise la version async de l'init
        await eureka_client.init_async(
            eureka_server=EUREKA_URL.rstrip("/eureka/"),  # ex: http://localhost:8761
            app_name=APP_NAME,
            instance_port=INSTANCE_PORT,
            instance_host=HOST_NAME,
            renewal_interval_in_secs=10,
            duration_in_secs=30
        )
        print(f"Microservice {APP_NAME} enregistré dans Eureka sur le port {INSTANCE_PORT} ✅")
        _eureka_initialized = True
    except Exception as e:
        print(f"Impossible de s'enregistrer dans Eureka : {e}")
        print("Le service continue sans Eureka (mode dégradé)")

@app.on_event("shutdown")
async def shutdown_event():
    if _eureka_initialized:
        await eureka_client.stop()
        print("Désenregistrement d'Eureka effectué")

# === Lancement du serveur avec uvicorn directement dans le fichier ===
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("gestion-owners:app", host="127.0.0.1", port=INSTANCE_PORT, reload=False)

#taskkill /IM python.exe /T /F
#netstat -ano | findstr :8021
#uvicorn gestion-owners:app --host 127.0.0.1 --port 8021 --reload
