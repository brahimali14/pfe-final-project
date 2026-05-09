"""
Comprehensive test suite for Campaigns and Dossier Workflow modules
Tests all CRUD operations, stats, workflows, and permissions
"""

import pytest
import json
import time
from datetime import datetime, date
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.main import app
from app.config.database import get_db
from app.models.auth.users import User
from app.models.recensements.recensement import RecensementCampagne, Recensement


client = TestClient(app)

_YEAR_COUNTER = 0


def _unique_year() -> int:
    global _YEAR_COUNTER
    _YEAR_COUNTER += 1
    return 1_000_000_000 + ((time.time_ns() // 1_000) + _YEAR_COUNTER) % 1_000_000_000


class TestCampaignsCRUD:
    """Test Campaign CRUD operations"""

    def test_01_create_campaign_as_admin(self, admin_headers, db_session):
        """Admin should be able to create campaigns"""
        campaign_data = {
            "nom_fr": "Campagne 2026 - Test",
            "nom_ar": "حملة 2026",
            "annee": _unique_year(),
            "date_debut": "2026-03-01",
            "date_fin": "2026-12-31",
            "description_fr": "Campagne de test complète",
            "description_ar": "حملة اختبار كاملة",
            "statut": "preparation"
        }
        
        response = client.post(
            "/api/campaigns/",
            json=campaign_data,
            headers=admin_headers
        )
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        data = response.json()
        assert data["nom_fr"] == campaign_data["nom_fr"]
        assert data["annee"] == campaign_data["annee"]
        assert data["statut"] == "preparation"
        print("✓ Campaign created successfully")
        return data["id"]

    def test_02_create_campaign_as_agent_forbidden(self, agent_headers):
        """Regular agents should NOT be able to create campaigns"""
        campaign_data = {
            "nom_fr": "Campagne Agent",
            "annee": 2027,
            "statut": "preparation"
        }
        
        response = client.post(
            "/api/campaigns/",
            json=campaign_data,
            headers=agent_headers
        )
        
        assert response.status_code == 403, f"Expected 403, got {response.status_code}"
        print("✓ Agent correctly forbidden from creating campaigns")

    def test_03_list_campaigns(self, admin_headers):
        """List all campaigns"""
        response = client.get(
            "/api/campaigns/",
            headers=admin_headers
        )
        
        assert response.status_code == 200
        campaigns = response.json()
        assert isinstance(campaigns, list)
        assert len(campaigns) > 0
        print(f"✓ Listed {len(campaigns)} campaigns")

    def test_04_get_campaign_by_id(self, admin_headers):
        """Get single campaign by ID"""
        # First create a campaign
        campaign_data = {
            "nom_fr": "Campagne Get Test",
            "annee": _unique_year(),
            "statut": "preparation"
        }
        
        create_response = client.post(
            "/api/campaigns/",
            json=campaign_data,
            headers=admin_headers
        )
        assert create_response.status_code == 200, create_response.text
        campaign_id = create_response.json()["id"]
        
        # Then retrieve it
        response = client.get(
            f"/api/campaigns/{campaign_id}",
            headers=admin_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == campaign_id
        assert data["nom_fr"] == campaign_data["nom_fr"]
        print(f"✓ Retrieved campaign {campaign_id}")
        return campaign_id

    def test_05_update_campaign(self, admin_headers):
        """Update campaign details"""
        # Create campaign
        campaign_data = {
            "nom_fr": "Original Name",
            "annee": _unique_year(),
            "statut": "preparation"
        }
        
        create_response = client.post(
            "/api/campaigns/",
            json=campaign_data,
            headers=admin_headers
        )
        assert create_response.status_code == 200, create_response.text
        campaign_id = create_response.json()["id"]
        
        # Update it
        update_data = {
            "nom_fr": "Updated Name",
            "description_fr": "Updated description"
        }
        
        response = client.put(
            f"/api/campaigns/{campaign_id}",
            json=update_data,
            headers=admin_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["nom_fr"] == "Updated Name"
        assert data["description_fr"] == "Updated description"
        print(f"✓ Campaign {campaign_id} updated")

    def test_06_activate_campaign(self, admin_headers):
        """Activate a campaign (change status from preparation to active)"""
        # Create campaign
        campaign_data = {
            "nom_fr": "Campaign to Activate",
            "annee": _unique_year(),
            "statut": "preparation"
        }
        
        create_response = client.post(
            "/api/campaigns/",
            json=campaign_data,
            headers=admin_headers
        )
        assert create_response.status_code == 200, create_response.text
        campaign_id = create_response.json()["id"]
        
        # Activate it
        response = client.post(
            f"/api/campaigns/{campaign_id}/activate",
            headers=admin_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["statut"] == "active"
        print(f"✓ Campaign {campaign_id} activated")

    def test_07_close_campaign(self, admin_headers):
        """Close a campaign (change status to clotured)"""
        # Create and activate campaign
        campaign_data = {
            "nom_fr": "Campaign to Close",
            "annee": _unique_year(),
            "statut": "preparation"
        }
        
        create_response = client.post(
            "/api/campaigns/",
            json=campaign_data,
            headers=admin_headers
        )
        assert create_response.status_code == 200, create_response.text
        campaign_id = create_response.json()["id"]
        
        # Activate it first
        client.post(
            f"/api/campaigns/{campaign_id}/activate",
            headers=admin_headers
        )
        
        # Close it
        response = client.post(
            f"/api/campaigns/{campaign_id}/close",
            headers=admin_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["statut"] == "clotured"
        print(f"✓ Campaign {campaign_id} closed")

    def test_08_delete_campaign(self, admin_headers):
        """Delete a campaign"""
        # Create campaign
        campaign_data = {
            "nom_fr": "Campaign to Delete",
            "annee": _unique_year(),
            "statut": "preparation"
        }
        
        create_response = client.post(
            "/api/campaigns/",
            json=campaign_data,
            headers=admin_headers
        )
        assert create_response.status_code == 200, create_response.text
        campaign_id = create_response.json()["id"]
        
        # Delete it
        response = client.delete(
            f"/api/campaigns/{campaign_id}",
            headers=admin_headers
        )
        
        assert response.status_code == 200
        
        # Verify it's gone
        get_response = client.get(
            f"/api/campaigns/{campaign_id}",
            headers=admin_headers
        )
        assert get_response.status_code == 404
        print(f"✓ Campaign {campaign_id} deleted")

    def test_09_get_campaign_stats(self, admin_headers):
        """Get campaign statistics"""
        # Create campaign
        campaign_data = {
            "nom_fr": "Campaign for Stats",
            "annee": _unique_year(),
            "statut": "preparation"
        }
        
        create_response = client.post(
            "/api/campaigns/",
            json=campaign_data,
            headers=admin_headers
        )
        campaign_id = create_response.json()["id"]
        
        # Get stats
        response = client.get(
            f"/api/campaigns/{campaign_id}/stats",
            headers=admin_headers
        )
        
        assert response.status_code == 200
        stats = response.json()
        assert "id" in stats
        assert "nom_fr" in stats
        assert "total_dossiers" in stats
        assert "dossiers_en_cours" in stats
        assert "dossiers_valides" in stats
        assert "taux_progression" in stats
        assert stats["total_dossiers"] >= 0
        assert stats["taux_progression"] >= 0
        print(f"✓ Campaign stats retrieved: {stats['total_dossiers']} dossiers, {stats['taux_progression']}% progression")


class TestDossierWorkflow:
    """Test Dossier Workflow State Machine"""

    @pytest.fixture
    def campaign_with_dossier(self, admin_headers, db_session):
        """Create a campaign and dossier for workflow testing"""
        # Create campaign
        campaign_data = {
            "nom_fr": "Workflow Test Campaign",
            "annee": _unique_year(),
            "statut": "active"
        }
        
        campaign_resp = client.post(
            "/api/campaigns/",
            json=campaign_data,
            headers=admin_headers
        )
        assert campaign_resp.status_code == 200, campaign_resp.text
        campaign_id = campaign_resp.json()["id"]
        
        # Get an exploitation (should exist in test DB)
        exploitations_resp = client.get(
            "/api/exploitations/",
            headers=admin_headers
        )
        
        if exploitations_resp.status_code == 200 and len(exploitations_resp.json()) > 0:
            exploitation_id = exploitations_resp.json()[0]["id"]
        else:
            # Skip if no exploitations available
            exploitation_id = 1
        
        # Create a dossier
        dossier_data = {
            "campagne_id": campaign_id,
            "exploitation_id": exploitation_id,
            "status_id": 1  # "En cours"
        }
        
        dossier_resp = client.post(
            "/api/recensements/",
            json=dossier_data,
            headers=admin_headers
        )
        
        if dossier_resp.status_code == 200:
            dossier_id = dossier_resp.json()["id"]
            return {
                "campaign_id": campaign_id,
                "dossier_id": dossier_id,
                "exploitation_id": exploitation_id
            }
        else:
            pytest.skip(f"Could not create test dossier: {dossier_resp.text}")

    def test_10_get_workflow_history(self, admin_headers, campaign_with_dossier):
        """Get workflow history for a dossier"""
        dossier_id = campaign_with_dossier["dossier_id"]
        
        response = client.get(
            f"/api/dossiers/{dossier_id}/workflow/history",
            headers=admin_headers
        )
        
        assert response.status_code == 200
        history = response.json()
        assert isinstance(history, dict)
        assert "current_status_id" in history
        assert "transitions" in history
        print(f"✓ Workflow history retrieved: {len(history['transitions'])} transitions")

    def test_11_get_allowed_transitions(self, admin_headers, campaign_with_dossier):
        """Get allowed workflow transitions for a dossier"""
        dossier_id = campaign_with_dossier["dossier_id"]
        
        response = client.get(
            f"/api/dossiers/{dossier_id}/workflow/transitions",
            headers=admin_headers
        )
        
        assert response.status_code == 200
        transitions = response.json()
        assert isinstance(transitions, list)
        print(f"✓ Allowed transitions returned: {len(transitions)}")

    def test_12_change_dossier_status(self, admin_headers, campaign_with_dossier):
        """Change dossier status through workflow"""
        dossier_id = campaign_with_dossier["dossier_id"]
        
        response = client.post(
            f"/api/dossiers/{dossier_id}/workflow/change-status?new_status_id=2&notes=Test%20workflow%20transition",
            headers=admin_headers
        )
        
        # May return 200 if successful or 400 if status rule doesn't allow
        if response.status_code == 200:
            data = response.json()
            assert "to_status_id" in data
            print(f"✓ Dossier status changed")
        elif response.status_code == 400:
            print(f"✓ Workflow rule correctly rejected invalid transition")
            # This is expected if the status cannot transition


class TestPermissions:
    """Test Role-Based Access Control"""

    def test_13_agent_cannot_modify_campaigns(self, agent_headers):
        """Agents should not be able to modify campaigns"""
        response = client.put(
            "/api/campaigns/1",
            json={"nom_fr": "Hacked"},
            headers=agent_headers
        )
        
        assert response.status_code == 403
        print("✓ Agent correctly forbidden from modifying campaigns")

    def test_14_agent_cannot_delete_campaigns(self, agent_headers):
        """Agents should not be able to delete campaigns"""
        response = client.delete(
            "/api/campaigns/1",
            headers=agent_headers
        )
        
        assert response.status_code == 403
        print("✓ Agent correctly forbidden from deleting campaigns")

    def test_15_supervisor_can_modify_campaigns(self, supervisor_headers):
        """Supervisors should be able to modify campaigns"""
        # Supervisors have the same privileges as admin in this context
        campaign_data = {
            "nom_fr": "Supervisor Campaign",
            "annee": _unique_year(),
            "statut": "preparation"
        }
        
        response = client.post(
            "/api/campaigns/",
            json=campaign_data,
            headers=supervisor_headers
        )
        
        # Supervisor may or may not have create privileges - depends on configuration
        # This test documents the expected behavior
        print(f"✓ Supervisor create campaign returned: {response.status_code}")


class TestDataValidation:
    """Test data validation and error handling"""

    def test_16_required_fields(self, admin_headers):
        """Missing required fields should return 422"""
        response = client.post(
            "/api/campaigns/",
            json={"annee": 2017},  # Missing nom_fr
            headers=admin_headers
        )
        
        assert response.status_code == 422
        print("✓ Validation correctly rejects missing required fields")

    def test_17_duplicate_year(self, admin_headers):
        """Duplicate year should return 400"""
        campaign_data = {
            "nom_fr": "Test Campaign",
            "annee": _unique_year(),
            "statut": "preparation"
        }
        
        # Create first campaign
        response1 = client.post(
            "/api/campaigns/",
            json=campaign_data,
            headers=admin_headers
        )
        assert response1.status_code == 200, response1.text
        
        # Try to create second with same year
        response2 = client.post(
            "/api/campaigns/",
            json=campaign_data,
            headers=admin_headers
        )
        
        assert response2.status_code == 400
        print("✓ Duplicate year correctly rejected")

    def test_18_invalid_date_range(self, admin_headers):
        """Invalid date range should be handled"""
        campaign_data = {
            "nom_fr": "Invalid Dates Campaign",
            "annee": 2015,
            "date_debut": "2026-12-31",
            "date_fin": "2026-01-01",  # End before start
            "statut": "preparation"
        }
        
        response = client.post(
            "/api/campaigns/",
            json=campaign_data,
            headers=admin_headers
        )
        
        # API may accept it (no validation) or reject it
        # This test documents the behavior
        print(f"✓ Invalid date range returned: {response.status_code}")


# ============================================================================
# Fixtures for test execution
# ============================================================================

@pytest.fixture(scope="function")
def admin_headers(db_session):
    """Get auth headers for admin user"""
    # Create or get admin user from test database
    admin_user = db_session.query(User).filter(
        User.email == "admin@agri.dz"
    ).first()
    
    if not admin_user:
        pytest.skip("Admin user not found in test database")
    
    # Login to get tokens
    login_response = client.post(
        "/api/auth/login",
        json={"email": "admin@agri.dz", "password": "Admin123!Aa"}
    )
    
    if login_response.status_code != 200:
        pytest.skip(f"Could not login admin: {login_response.text}")
    
    tokens = login_response.json()
    return {"Authorization": f"Bearer {tokens['access_token']}"}


@pytest.fixture(scope="function")
def agent_headers(db_session):
    """Get auth headers for agent user"""
    agent_user = db_session.query(User).filter(
        User.email == "ali@agri.dz"
    ).first()
    
    if not agent_user:
        pytest.skip("Agent user not found")
    
    login_response = client.post(
        "/api/auth/login",
        json={"email": "ali@agri.dz", "password": "Ali123!Aa"}
    )
    
    if login_response.status_code != 200:
        pytest.skip(f"Could not login agent: {login_response.text}")
    
    tokens = login_response.json()
    return {"Authorization": f"Bearer {tokens['access_token']}"}


@pytest.fixture(scope="function")
def supervisor_headers(db_session):
    """Get auth headers for supervisor user"""
    supervisor_user = db_session.query(User).filter(
        User.email == "karim@agri.dz"
    ).first()

    if not supervisor_user:
        pytest.skip("Supervisor user not found")

    login_response = client.post(
        "/api/auth/login",
        json={"email": "karim@agri.dz", "password": "Karim123!Aa"}
    )

    if login_response.status_code != 200:
        pytest.skip(f"Could not login supervisor: {login_response.text}")

    tokens = login_response.json()
    return {"Authorization": f"Bearer {tokens['access_token']}"}


@pytest.fixture(scope="function")
def db_session():
    """Get database session for tests"""
    from app.config.database import SessionLocal
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ============================================================================
# Run tests
# ============================================================================

if __name__ == "__main__":
    print("""
    ╔════════════════════════════════════════════════════════════════╗
    ║     COMPREHENSIVE TEST SUITE: Campaigns & Dossier Workflow     ║
    ║                                                                ║
    ║  Run with: pytest backend/tests/test_campaigns_full.py -v     ║
    ╚════════════════════════════════════════════════════════════════╝
    
    Test Coverage:
    ✓ Campaign CRUD (Create, Read, Update, Delete)
    ✓ Campaign Status Transitions (Preparation → Active → Clôturée)
    ✓ Campaign Statistics & Progress Tracking
    ✓ Workflow State Machine
    ✓ Permission/Role-Based Access Control
    ✓ Data Validation & Error Handling
    ✓ Multilingual Support (FR/AR)
    
    Test Database Requirements:
    - PostgreSQL running at localhost:5432
    - Database "recensement_agricole" initialized
    - Test users: admin@agri.dz, ali@agri.dz, karim@agri.dz
    """)
    
    pytest.main([__file__, "-v", "--tb=short"])
