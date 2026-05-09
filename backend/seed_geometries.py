import os
import json
import re
from sqlalchemy import create_engine, text
from app.core.config import settings

def seed_geometries():
    database_url = str(settings.DATABASE_URL)
    engine = create_engine(database_url)
    
    # --- 1. Update Wilayas Geometries ---
    wilayas_json = "/database/GeoJSON/willayas.json"
    if os.path.exists(wilayas_json):
        print(f"Loading wilayas from {wilayas_json}...")
        with open(wilayas_json, encoding="utf-8") as f:
            data = json.load(f)
        
        with engine.begin() as conn:
            count = 0
            for feat in data.get("features", []):
                props = feat.get("properties", {})
                code = props.get("CC_1", "").zfill(2)
                geom = json.dumps(feat.get("geometry"))
                
                if not code: continue
                
                res = conn.execute(
                    text("UPDATE wilayas SET geom = ST_GeomFromGeoJSON(:geom) WHERE code = :code"),
                    {"geom": geom, "code": code}
                )
                if res.rowcount > 0:
                    count += 1
            print(f"Updated {count} wilaya geometries.")
    else:
        print(f"Wilayas file not found: {wilayas_json}")

    # --- 2. Update Communes Geometries ---
    communes_json = "/database/GeoJSON/communes.json"
    if os.path.exists(communes_json):
        print(f"Loading communes from {communes_json}...")
        with open(communes_json, encoding="utf-8") as f:
            data = json.load(f)
            
        with engine.begin() as conn:
            count = 0
            for feat in data.get("features", []):
                props = feat.get("properties", {})
                nom_fr = props.get("NAME_2", "").strip()
                gid1 = props.get("GID_1", "")
                geom = json.dumps(feat.get("geometry"))
                
                m = re.search(r"\.(\d+)_", gid1)
                if not m: continue
                wilaya_code = str(int(m.group(1))).zfill(2)
                
                # Update commune geom by matching name and wilaya code
                res = conn.execute(
                    text("""
                        UPDATE communes 
                        SET geom = ST_GeomFromGeoJSON(:geom)
                        WHERE nom_fr = :nom_fr 
                        AND wilaya_id = (SELECT id FROM wilayas WHERE code = :wcode)
                    """),
                    {"geom": geom, "nom_fr": nom_fr, "wcode": wilaya_code}
                )
                if res.rowcount > 0:
                    count += 1
            print(f"Updated {count} commune geometries.")
    else:
        print(f"Communes file not found: {communes_json}")

if __name__ == "__main__":
    seed_geometries()
