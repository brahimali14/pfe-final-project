import os
import json
import re
from sqlalchemy import create_engine, text
from app.core.config import settings

def seed_communes():
    database_url = str(settings.DATABASE_URL)
    engine = create_engine(database_url)
    
    geojson_path = "/database/GeoJSON/communes.json"
    if not os.path.exists(geojson_path):
        print(f"File not found: {geojson_path}")
        return
        
    with open(geojson_path, encoding="utf-8") as f:
        data = json.load(f)
        
    rows = []
    for feat in data.get("features", []):
        props = feat.get("properties", {})
        gid1 = props.get("GID_1", "")
        nom_fr = props.get("NAME_2", "").strip()
        nom_ar_raw = props.get("NL_NAME_2")
        nom_ar = nom_ar_raw if nom_ar_raw and nom_ar_raw.strip() not in ("NA", "N/A", "", "None") else None
        
        m = re.search(r"\.(\d+)_", gid1)
        if not m:
            continue
        wilaya_code = str(int(m.group(1))).zfill(2)
        rows.append((wilaya_code, nom_fr, nom_ar))
        
    print(f"Parsed {len(rows)} communes from GeoJSON.")
    
    with engine.begin() as conn:
        for wilaya_code, nom_fr, nom_ar in rows:
            # Check if commune exists first to prevent duplicates
            res = conn.execute(
                text("""
                    SELECT 1 FROM communes c
                    JOIN wilayas w ON c.wilaya_id = w.id
                    WHERE w.code = :wilaya_code AND c.nom_fr = :nom_fr
                """),
                {"wilaya_code": wilaya_code, "nom_fr": nom_fr}
            ).fetchone()
            
            if res:
                continue
                
            conn.execute(
                text("""
                    INSERT INTO communes (wilaya_id, nom_fr, nom_ar)
                    SELECT id, :nom_fr, :nom_ar
                    FROM wilayas
                    WHERE code = :wilaya_code
                """),
                {
                    "nom_fr": nom_fr,
                    "nom_ar": nom_ar,
                    "wilaya_code": wilaya_code,
                },
            )
            
    print("Communes seeded successfully!")

if __name__ == "__main__":
    seed_communes()
