from alembic import op
import sqlalchemy as sa
from sqlalchemy import text
import json
import os
import re

# revision identifiers
revision = "20260328_import_communes"
down_revision = "20260327_01"
branch_labels = None
depends_on = None

def upgrade():

    migration_dir = os.path.dirname(os.path.abspath(__file__))

    geojson_path = os.path.abspath(
        os.path.join(migration_dir, "..", "..", "..", "database", "GeoJSON", "communes.json")
    )

    if not os.path.exists(geojson_path):
        print("[WARN] communes.json not found")
        return

    with open(geojson_path, encoding="utf-8") as f:
        data = json.load(f)

    rows = []

    for feat in data.get("features", []):
        props = feat.get("properties", {})

        gid1 = props.get("GID_1", "")
        nom_fr = props.get("NAME_2", "").strip()
        nom_ar = props.get("NL_NAME_2")

        m = re.search(r"\.(\d+)_", gid1)
        if not m:
            continue

        wilaya_code = str(int(m.group(1))).zfill(2)

        rows.append((wilaya_code, nom_fr, nom_ar))

    conn = op.get_bind()

    for wilaya_code, nom_fr, nom_ar in rows:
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

def downgrade():
    pass
