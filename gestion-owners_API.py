from typing import List, Optional

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel
import mysql.connector
from mysql.connector import Error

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


# === Lancement du serveur avec uvicorn directement dans le fichier ===
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("gestion-owners:app", host="127.0.0.1", port=8021, reload=False)

#taskkill /IM python.exe /T /F
#netstat -ano | findstr :8021
#uvicorn gestion-owners:app --host 127.0.0.1 --port 8021 --reload