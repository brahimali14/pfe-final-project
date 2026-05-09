"""phase p1 integrity constraints and role normalization

Revision ID: 20260323_02
Revises: 20260323_01
Create Date: 2026-03-23 18:10:00.000000
"""

from typing import Sequence, Union

from alembic import op


revision: str = "20260323_02"
down_revision: Union[str, Sequence[str], None] = "20260323_01"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(
        """
        INSERT INTO roles (name, description_fr, description_ar)
        SELECT 'controleur', 'Contrôleur validation', 'مراقب التحقق'
        WHERE NOT EXISTS (
            SELECT 1 FROM roles WHERE LOWER(name) = 'controleur'
        );
        """
    )

    op.execute(
        """
        DO $$
        BEGIN
            IF EXISTS (
                SELECT 1 FROM exploitations
                WHERE (latitude IS NOT NULL AND (latitude < -90 OR latitude > 90))
                   OR (longitude IS NOT NULL AND (longitude < -180 OR longitude > 180))
                   OR (nb_exploitants_eac IS NOT NULL AND nb_exploitants_eac < 0)
                   OR (nb_menages IS NOT NULL AND nb_menages < 0)
                   OR (superficie_batie IS NOT NULL AND superficie_batie < 0)
                   OR (superficie_non_batie IS NOT NULL AND superficie_non_batie < 0)
            ) THEN
                RAISE EXCEPTION 'Cannot add exploitations CHECK constraints: invalid existing data detected';
            END IF;

            IF EXISTS (SELECT 1 FROM blocks WHERE superficie IS NOT NULL AND superficie < 0) THEN
                RAISE EXCEPTION 'Cannot add blocks CHECK constraints: invalid existing data detected';
            END IF;

            IF EXISTS (
                SELECT 1 FROM superficies
                WHERE (surface_sec IS NOT NULL AND surface_sec < 0)
                   OR (surface_irrigue IS NOT NULL AND surface_irrigue < 0)
            ) THEN
                RAISE EXCEPTION 'Cannot add superficies CHECK constraints: invalid existing data detected';
            END IF;

            IF EXISTS (
                SELECT 1 FROM cultures
                WHERE (surface_sec IS NOT NULL AND surface_sec < 0)
                   OR (surface_irrigue IS NOT NULL AND surface_irrigue < 0)
                   OR (surface_intercalaire IS NOT NULL AND surface_intercalaire < 0)
            ) THEN
                RAISE EXCEPTION 'Cannot add cultures CHECK constraints: invalid existing data detected';
            END IF;

            IF EXISTS (SELECT 1 FROM arbres WHERE nombre IS NOT NULL AND nombre < 0) THEN
                RAISE EXCEPTION 'Cannot add arbres CHECK constraints: invalid existing data detected';
            END IF;

            IF EXISTS (
                SELECT 1 FROM irrigation
                WHERE surface IS NOT NULL AND surface < 0
            ) THEN
                RAISE EXCEPTION 'Cannot add irrigation CHECK constraints: invalid existing data detected';
            END IF;

            IF EXISTS (
                SELECT 1 FROM ouvrages_eau
                WHERE nombre IS NOT NULL AND nombre < 0
            ) THEN
                RAISE EXCEPTION 'Cannot add ouvrages_eau CHECK constraints: invalid existing data detected';
            END IF;

            IF EXISTS (
                SELECT 1 FROM cheptel
                WHERE (nombre_total IS NOT NULL AND nombre_total < 0)
                   OR (nb_femelle IS NOT NULL AND nb_femelle < 0)
            ) THEN
                RAISE EXCEPTION 'Cannot add cheptel CHECK constraints: invalid existing data detected';
            END IF;

            IF EXISTS (
                SELECT 1 FROM bovins
                WHERE nombre IS NOT NULL AND nombre < 0
            ) THEN
                RAISE EXCEPTION 'Cannot add bovins CHECK constraints: invalid existing data detected';
            END IF;

            IF EXISTS (
                SELECT 1 FROM aviculture
                WHERE (nb_ponte IS NOT NULL AND nb_ponte < 0)
                   OR (nb_chaire IS NOT NULL AND nb_chaire < 0)
            ) THEN
                RAISE EXCEPTION 'Cannot add aviculture CHECK constraints: invalid existing data detected';
            END IF;

            IF EXISTS (
                SELECT 1 FROM apiculture
                WHERE (nb_ruches_total IS NOT NULL AND nb_ruches_total < 0)
                   OR (nb_ruches_pleine IS NOT NULL AND nb_ruches_pleine < 0)
            ) THEN
                RAISE EXCEPTION 'Cannot add apiculture CHECK constraints: invalid existing data detected';
            END IF;
        END
        $$;
        """
    )

    op.execute(
        """
        DO $$
        BEGIN
            IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'ck_exploitations_latitude_range') THEN
                ALTER TABLE exploitations
                ADD CONSTRAINT ck_exploitations_latitude_range
                CHECK (latitude IS NULL OR latitude BETWEEN -90 AND 90);
            END IF;

            IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'ck_exploitations_longitude_range') THEN
                ALTER TABLE exploitations
                ADD CONSTRAINT ck_exploitations_longitude_range
                CHECK (longitude IS NULL OR longitude BETWEEN -180 AND 180);
            END IF;

            IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'ck_exploitations_nb_exploitants_eac_non_negative') THEN
                ALTER TABLE exploitations
                ADD CONSTRAINT ck_exploitations_nb_exploitants_eac_non_negative
                CHECK (nb_exploitants_eac IS NULL OR nb_exploitants_eac >= 0);
            END IF;

            IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'ck_exploitations_nb_menages_non_negative') THEN
                ALTER TABLE exploitations
                ADD CONSTRAINT ck_exploitations_nb_menages_non_negative
                CHECK (nb_menages IS NULL OR nb_menages >= 0);
            END IF;

            IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'ck_exploitations_superficie_batie_non_negative') THEN
                ALTER TABLE exploitations
                ADD CONSTRAINT ck_exploitations_superficie_batie_non_negative
                CHECK (superficie_batie IS NULL OR superficie_batie >= 0);
            END IF;

            IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'ck_exploitations_superficie_non_batie_non_negative') THEN
                ALTER TABLE exploitations
                ADD CONSTRAINT ck_exploitations_superficie_non_batie_non_negative
                CHECK (superficie_non_batie IS NULL OR superficie_non_batie >= 0);
            END IF;

            IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'ck_blocks_superficie_non_negative') THEN
                ALTER TABLE blocks
                ADD CONSTRAINT ck_blocks_superficie_non_negative
                CHECK (superficie IS NULL OR superficie >= 0);
            END IF;

            IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'ck_superficies_surface_sec_non_negative') THEN
                ALTER TABLE superficies
                ADD CONSTRAINT ck_superficies_surface_sec_non_negative
                CHECK (surface_sec IS NULL OR surface_sec >= 0);
            END IF;

            IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'ck_superficies_surface_irrigue_non_negative') THEN
                ALTER TABLE superficies
                ADD CONSTRAINT ck_superficies_surface_irrigue_non_negative
                CHECK (surface_irrigue IS NULL OR surface_irrigue >= 0);
            END IF;

            IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'ck_cultures_surface_sec_non_negative') THEN
                ALTER TABLE cultures
                ADD CONSTRAINT ck_cultures_surface_sec_non_negative
                CHECK (surface_sec IS NULL OR surface_sec >= 0);
            END IF;

            IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'ck_cultures_surface_irrigue_non_negative') THEN
                ALTER TABLE cultures
                ADD CONSTRAINT ck_cultures_surface_irrigue_non_negative
                CHECK (surface_irrigue IS NULL OR surface_irrigue >= 0);
            END IF;

            IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'ck_cultures_surface_intercalaire_non_negative') THEN
                ALTER TABLE cultures
                ADD CONSTRAINT ck_cultures_surface_intercalaire_non_negative
                CHECK (surface_intercalaire IS NULL OR surface_intercalaire >= 0);
            END IF;

            IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'ck_arbres_nombre_non_negative') THEN
                ALTER TABLE arbres
                ADD CONSTRAINT ck_arbres_nombre_non_negative
                CHECK (nombre IS NULL OR nombre >= 0);
            END IF;

            IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'ck_irrigation_surface_non_negative') THEN
                ALTER TABLE irrigation
                ADD CONSTRAINT ck_irrigation_surface_non_negative
                CHECK (surface IS NULL OR surface >= 0);
            END IF;

            IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'ck_ouvrages_eau_nombre_non_negative') THEN
                ALTER TABLE ouvrages_eau
                ADD CONSTRAINT ck_ouvrages_eau_nombre_non_negative
                CHECK (nombre IS NULL OR nombre >= 0);
            END IF;

            IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'ck_cheptel_nombre_total_non_negative') THEN
                ALTER TABLE cheptel
                ADD CONSTRAINT ck_cheptel_nombre_total_non_negative
                CHECK (nombre_total IS NULL OR nombre_total >= 0);
            END IF;

            IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'ck_cheptel_nb_femelle_non_negative') THEN
                ALTER TABLE cheptel
                ADD CONSTRAINT ck_cheptel_nb_femelle_non_negative
                CHECK (nb_femelle IS NULL OR nb_femelle >= 0);
            END IF;

            IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'ck_bovins_nombre_non_negative') THEN
                ALTER TABLE bovins
                ADD CONSTRAINT ck_bovins_nombre_non_negative
                CHECK (nombre IS NULL OR nombre >= 0);
            END IF;

            IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'ck_aviculture_nb_ponte_non_negative') THEN
                ALTER TABLE aviculture
                ADD CONSTRAINT ck_aviculture_nb_ponte_non_negative
                CHECK (nb_ponte IS NULL OR nb_ponte >= 0);
            END IF;

            IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'ck_aviculture_nb_chaire_non_negative') THEN
                ALTER TABLE aviculture
                ADD CONSTRAINT ck_aviculture_nb_chaire_non_negative
                CHECK (nb_chaire IS NULL OR nb_chaire >= 0);
            END IF;

            IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'ck_apiculture_nb_ruches_total_non_negative') THEN
                ALTER TABLE apiculture
                ADD CONSTRAINT ck_apiculture_nb_ruches_total_non_negative
                CHECK (nb_ruches_total IS NULL OR nb_ruches_total >= 0);
            END IF;

            IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'ck_apiculture_nb_ruches_pleine_non_negative') THEN
                ALTER TABLE apiculture
                ADD CONSTRAINT ck_apiculture_nb_ruches_pleine_non_negative
                CHECK (nb_ruches_pleine IS NULL OR nb_ruches_pleine >= 0);
            END IF;
        END
        $$;
        """
    )

    op.execute(
        """
        DO $$
        BEGIN
            IF EXISTS (
                SELECT 1
                FROM exploitations e
                WHERE (
                    SELECT COALESCE(SUM(COALESCE(b.superficie, 0)), 0)
                    FROM blocks b
                    WHERE b.exploitation_id = e.id
                ) > (COALESCE(e.superficie_batie, 0) + COALESCE(e.superficie_non_batie, 0))
            ) THEN
                RAISE EXCEPTION 'Cannot enable block surface coherence rule: existing block totals exceed exploitation derived total';
            END IF;
        END
        $$;
        """
    )

    op.execute(
        """
        CREATE OR REPLACE FUNCTION validate_exploitation_blocks_surface(target_exploitation_id INT)
        RETURNS VOID
        LANGUAGE plpgsql
        AS $$
        DECLARE
            derived_total NUMERIC(14,2);
            blocks_total NUMERIC(14,2);
        BEGIN
            IF target_exploitation_id IS NULL THEN
                RETURN;
            END IF;

            SELECT COALESCE(superficie_batie, 0) + COALESCE(superficie_non_batie, 0)
            INTO derived_total
            FROM exploitations
            WHERE id = target_exploitation_id;

            IF derived_total IS NULL THEN
                RETURN;
            END IF;

            SELECT COALESCE(SUM(COALESCE(superficie, 0)), 0)
            INTO blocks_total
            FROM blocks
            WHERE exploitation_id = target_exploitation_id;

            IF blocks_total > derived_total THEN
                RAISE EXCEPTION
                    'La somme des superficies des blocs (%) dépasse la superficie totale dérivée de l''exploitation (%) pour exploitation_id=%',
                    blocks_total,
                    derived_total,
                    target_exploitation_id;
            END IF;
        END;
        $$;
        """
    )

    op.execute(
        """
        CREATE OR REPLACE FUNCTION trg_validate_blocks_surface()
        RETURNS TRIGGER
        LANGUAGE plpgsql
        AS $$
        BEGIN
            IF TG_OP = 'DELETE' THEN
                PERFORM validate_exploitation_blocks_surface(OLD.exploitation_id);
                RETURN OLD;
            END IF;

            PERFORM validate_exploitation_blocks_surface(NEW.exploitation_id);

            IF TG_OP = 'UPDATE' AND OLD.exploitation_id IS DISTINCT FROM NEW.exploitation_id THEN
                PERFORM validate_exploitation_blocks_surface(OLD.exploitation_id);
            END IF;

            RETURN NEW;
        END;
        $$;
        """
    )

    op.execute(
        """
        CREATE OR REPLACE FUNCTION trg_validate_exploitation_surface_update()
        RETURNS TRIGGER
        LANGUAGE plpgsql
        AS $$
        BEGIN
            PERFORM validate_exploitation_blocks_surface(NEW.id);
            RETURN NEW;
        END;
        $$;
        """
    )

    op.execute("DROP TRIGGER IF EXISTS trg_blocks_surface_coherence ON blocks;")
    op.execute(
        """
        CREATE TRIGGER trg_blocks_surface_coherence
        AFTER INSERT OR UPDATE OR DELETE ON blocks
        FOR EACH ROW
        EXECUTE FUNCTION trg_validate_blocks_surface();
        """
    )

    op.execute("DROP TRIGGER IF EXISTS trg_exploitations_surface_coherence ON exploitations;")
    op.execute(
        """
        CREATE TRIGGER trg_exploitations_surface_coherence
        AFTER INSERT OR UPDATE OF superficie_batie, superficie_non_batie ON exploitations
        FOR EACH ROW
        EXECUTE FUNCTION trg_validate_exploitation_surface_update();
        """
    )


def downgrade() -> None:
    op.execute("DROP TRIGGER IF EXISTS trg_exploitations_surface_coherence ON exploitations;")
    op.execute("DROP TRIGGER IF EXISTS trg_blocks_surface_coherence ON blocks;")
    op.execute("DROP FUNCTION IF EXISTS trg_validate_exploitation_surface_update();")
    op.execute("DROP FUNCTION IF EXISTS trg_validate_blocks_surface();")
    op.execute("DROP FUNCTION IF EXISTS validate_exploitation_blocks_surface(INT);")

    op.execute("ALTER TABLE apiculture DROP CONSTRAINT IF EXISTS ck_apiculture_nb_ruches_pleine_non_negative;")
    op.execute("ALTER TABLE apiculture DROP CONSTRAINT IF EXISTS ck_apiculture_nb_ruches_total_non_negative;")
    op.execute("ALTER TABLE aviculture DROP CONSTRAINT IF EXISTS ck_aviculture_nb_chaire_non_negative;")
    op.execute("ALTER TABLE aviculture DROP CONSTRAINT IF EXISTS ck_aviculture_nb_ponte_non_negative;")
    op.execute("ALTER TABLE bovins DROP CONSTRAINT IF EXISTS ck_bovins_nombre_non_negative;")
    op.execute("ALTER TABLE cheptel DROP CONSTRAINT IF EXISTS ck_cheptel_nb_femelle_non_negative;")
    op.execute("ALTER TABLE cheptel DROP CONSTRAINT IF EXISTS ck_cheptel_nombre_total_non_negative;")
    op.execute("ALTER TABLE ouvrages_eau DROP CONSTRAINT IF EXISTS ck_ouvrages_eau_nombre_non_negative;")
    op.execute("ALTER TABLE irrigation DROP CONSTRAINT IF EXISTS ck_irrigation_surface_non_negative;")
    op.execute("ALTER TABLE arbres DROP CONSTRAINT IF EXISTS ck_arbres_nombre_non_negative;")
    op.execute("ALTER TABLE cultures DROP CONSTRAINT IF EXISTS ck_cultures_surface_intercalaire_non_negative;")
    op.execute("ALTER TABLE cultures DROP CONSTRAINT IF EXISTS ck_cultures_surface_irrigue_non_negative;")
    op.execute("ALTER TABLE cultures DROP CONSTRAINT IF EXISTS ck_cultures_surface_sec_non_negative;")
    op.execute("ALTER TABLE superficies DROP CONSTRAINT IF EXISTS ck_superficies_surface_irrigue_non_negative;")
    op.execute("ALTER TABLE superficies DROP CONSTRAINT IF EXISTS ck_superficies_surface_sec_non_negative;")
    op.execute("ALTER TABLE blocks DROP CONSTRAINT IF EXISTS ck_blocks_superficie_non_negative;")
    op.execute("ALTER TABLE exploitations DROP CONSTRAINT IF EXISTS ck_exploitations_superficie_non_batie_non_negative;")
    op.execute("ALTER TABLE exploitations DROP CONSTRAINT IF EXISTS ck_exploitations_superficie_batie_non_negative;")
    op.execute("ALTER TABLE exploitations DROP CONSTRAINT IF EXISTS ck_exploitations_nb_menages_non_negative;")
    op.execute("ALTER TABLE exploitations DROP CONSTRAINT IF EXISTS ck_exploitations_nb_exploitants_eac_non_negative;")
    op.execute("ALTER TABLE exploitations DROP CONSTRAINT IF EXISTS ck_exploitations_longitude_range;")
    op.execute("ALTER TABLE exploitations DROP CONSTRAINT IF EXISTS ck_exploitations_latitude_range;")

    op.execute("DELETE FROM user_roles WHERE role_id IN (SELECT id FROM roles WHERE LOWER(name) = 'controleur');")
    op.execute("DELETE FROM roles WHERE LOWER(name) = 'controleur';")
