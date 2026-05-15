# Diagrammes de Collaboration Détaillés

> Les diagrammes de collaboration (UML Communication Diagrams) montrent les interactions entre objets avec des messages numérotés indiquant l'ordre temporel.

---

## 1. Diagramme de Collaboration — Authentification Complète

```mermaid
graph LR
    %% Acteurs
    User((Utilisateur))
    
    %% Composants
    Browser[Navigateur Web]
    Cache[sessionStorage<br/>+ localStorage]
    Nginx[nginx Proxy<br/>127.0.0.1]
    AuthRoute[Auth Router<br/>/api/auth/*]
    AuthService[Auth Service<br/>JWT + bcrypt]
    UserModel[User Model<br/>SQLAlchemy]
    SessionModel[Session Model<br/>+ Redis]
    DB[(PostgreSQL<br/>users + sessions)]
    Redis[((Redis<br/>Cache Sessions))]

    %% Relations avec messages numérotés
    User --|"1: saisit email + password"| Browser
    Browser --|"2: POST /api/auth/login"| Nginx
    Nginx --|"3: proxy_pass :8000"| AuthRoute
    AuthRoute --|"4: authenticate_user()"| AuthService
    AuthService --|"5: get_by_email()"| UserModel
    UserModel --|"6: SELECT * FROM users"| DB
    DB --|"7: user row + hash"| UserModel
    UserModel --|"8: user object"| AuthService
    AuthService --|"9: verify_password(hash)"| AuthService
    AuthService --|"10: create_session()"| SessionModel
    SessionModel --|"11: INSERT user_sessions"| DB
    SessionModel --|"12: SET session:id"| Redis
    SessionModel --|"13: session token"| AuthService
    AuthService --|"14: access + refresh JWT"| AuthRoute
    AuthRoute --|"15: 200 OK + tokens"| Nginx
    Nginx --|"16: response"| Browser
    Browser --|"17: setTokens()"| Cache
    
    style User fill:#e8eaf6,stroke:#283593,stroke-width:2px
    style DB fill:#e3f2fd,stroke:#1565c0
    style Redis fill:#ffebee,stroke:#c62828
```

---

## 2. Diagramme de Collaboration — Création d'un Exploitant

```mermaid
graph LR
    %% Acteurs
    Agent((Agent<br/>Terrain))
    
    %% Composants
    Page[Page<br/>exploitants.html]
    CrudForm[CrudForm.js<br/>renderForm()]
    ApiClient[api.js<br/>request()]
    Nginx[nginx Proxy]
    ExpRoute[Exploitants Router<br/>/api/exploitants/]
    ExpService[Exploitants Service<br/>business logic]
    ExpSchema[Pydantic Schema<br/>validation]
    ExpModel[Exploitant Model<br/>SQLAlchemy]
    DB[(PostgreSQL<br/>exploitants)]
    Audit[Audit Service<br/>journalisation]

    %% Messages
    Agent --|"1: clic Ajouter exploitant"| Page
    Page --|"2: showExploitantForm()"| CrudForm
    CrudForm --|"3: renderForm(schema)"| Page
    Page --|"4: remplir champs + submit"| Agent
    Agent --|"5: clic Sauvegarder"| Page
    Page --|"6: submitExploitant()"| ApiClient
    ApiClient --|"7: POST /api/exploitants/"| Nginx
    Nginx --|"8: proxy :8000"| ExpRoute
    ExpRoute --|"9: create_exploitant()"| ExpService
    
    ExpService --|"10: validate(data)"| ExpSchema
    ExpSchema --|"11: data validée"| ExpService
    
    ExpService --|"12: create(data)"| ExpModel
    ExpModel --|"13: INSERT INTO exploitants"| DB
    DB --|"14: new exploitant id"| ExpModel
    ExpModel --|"15: exploitant object"| ExpService
    
    ExpService --|"16: log_action(create)"| Audit
    Audit --|"17: INSERT audit_log"| DB
    
    ExpService --|"18: 201 Created"| ExpRoute
    ExpRoute --|"19: response"| Nginx
    Nginx --|"20: response"| ApiClient
    ApiClient --|"21: data"| Page
    Page --|"22: closeModal()"| Page
    Page --|"23: reloadTable()"| Page
    Page --|"24: showSuccess()"| Agent
    
    style Agent fill:#e8eaf6,stroke:#283593,stroke-width:2px
    style DB fill:#e3f2fd,stroke:#1565c0
```

---

## 3. Diagramme de Collaboration — Wizard Recensement (Processus Complet)

```mermaid
graph TB
    %% Acteurs
    Agent((Agent<br/>Terrain))
    
    %% Composants
    Wizard[wizard-core.js<br/>moteur étapes]
    WizardUI[census-wizard.html<br/>interface wizard]
    WizardStep[étapes 1-10<br/>modules JS]
    ApiClient[api.js]
    Nginx[nginx]
    
    RecRoute[Recensements Router<br/>/api/recensements/]
    CultRoute[Cultures Router<br/>/api/cultures/]
    ChepRoute[Cheptel Router<br/>/api/cheptel/]
    EquipRoute[Équipements Router<br/>/api/batiments/]
    EauRoute[Eau Router<br/>/api/ouvrages-eau/]
    FinRoute[Financement Router<br/>/api/financements/]
    AssurRoute[Assurances Router<br/>/api/assurances/]
    EnvRoute[Environnement Router<br/>/api/environnement/]
    WorkflowRoute[Workflow Router<br/>/api/dossier-workflow/]
    
    RecService[Recensement Service]
    CultService[Cultures Service]
    ChepService[Cheptel Service]
    WorkflowService[Workflow Service]
    
    DB[(PostgreSQL<br/>toutes tables)]
    Audit[Audit Log]

    %% Phase 1: Création du dossier
    Agent --|"1: choisir exploitation<br/>+ campagne"| WizardUI
    WizardUI --|"2: startRecensement()"| Wizard
    Wizard --|"3: POST /api/recensements/"| ApiClient
    ApiClient --|"4: proxy"| Nginx
    Nginx --|"5: create_recensement()"| RecRoute
    RecRoute --|"6: create()"| RecService
    RecService --|"7: INSERT recensements"| DB
    DB --|"8: {id, status:brouillon}"| RecService
    RecService --|"9: log"| Audit
    RecService --|"10: 201 Created"| RecRoute
    RecRoute --|"11: response"| Nginx
    Nginx --|"12: response"| ApiClient
    ApiClient --|"13: dossier créé"| Wizard
    Wizard --|"14: init(id, 10 steps)"| WizardUI
    WizardUI --|"15: étape 1 affichée"| Agent

    %% Phase 2: Remplir les étapes (1-10)
    Agent --|"16: remplit étape N"| WizardUI
    WizardUI --|"17: collectValues()"| WizardStep
    WizardStep --|"18: validate()"| Wizard
    Wizard --|"19: PUT/POST selon étape"| ApiClient
    
    ApiClient --|"20.1: PUT recensements"| Nginx
    Nginx --|"20.2: update"| RecRoute
    RecRoute --|"20.3: save"| RecService
    RecService --|"20.4: UPDATE recensements"| DB
    
    ApiClient --|"21.1: POST cultures"| Nginx
    Nginx --|"21.2: create"| CultRoute
    CultRoute --|"21.3: save"| CultService
    CultService --|"21.4: INSERT cultures"| DB
    
    ApiClient --|"22.1: POST cheptel"| Nginx
    Nginx --|"22.2: create"| ChepRoute
    ChepRoute --|"22.3: save"| ChepService
    ChepService --|"22.4: INSERT cheptel"| DB
    
    DB --|"23: saved ok"| Wizard
    Wizard --|"24: nextStep()"| WizardUI
    WizardUI --|"25: étape suivante"| Agent
    
    %% Phase 3: Validation et soumission
    Agent --|"26: clic Valider + Soumettre"| WizardUI
    WizardUI --|"27: submitRecensement()"| Wizard
    Wizard --|"28: POST submit/{id}"| ApiClient
    ApiClient --|"29: proxy"| Nginx
    Nginx --|"30: submit"| WorkflowRoute
    WorkflowRoute --|"31: submit_dossier()"| WorkflowService
    WorkflowService --|"32: INSERT workflow_transition<br/>brouillon → soumis"| DB
    WorkflowService --|"33: UPDATE recensements<br/>status_id = soumis"| DB
    WorkflowService --|"34: log"| Audit
    WorkflowService --|"35: 200 OK"| WorkflowRoute
    WorkflowRoute --|"36: response"| Nginx
    Nginx --|"37: response"| ApiClient
    ApiClient --|"38: success"| Wizard
    Wizard --|"39: showMessage()"| WizardUI
    WizardUI --|"40: dossier soumis !"| Agent

    style Agent fill:#e8eaf6,stroke:#283593,stroke-width:2px
    style DB fill:#e3f2fd,stroke:#1565c0
```

---

## 4. Diagramme de Collaboration — Workflow Validation Complète

```mermaid
graph TB
    %% Acteurs
    Ctr((Contrôleur))
    Sup((Superviseur))
    
    %% Composants Frontend
    PageRec[recensements.html]
    PageDet[détails dossier]
    ApiClient[api.js]
    Nginx[nginx]
    
    %% Composants Backend
    RecRoute[Recensements<br/>/api/recensements/]
    WFroute[Workflow<br/>/api/dossier-workflow/]
    AnomRoute[Anomalies<br/>/api/anomalies/]
    
    RecService[Recensement Service]
    WFservice[Workflow Service]
    AnomService[Anomaly Service]
    
    ModelsRec[Models<br/>Recensement]
    ModelsWF[Models<br/>WorkflowTransition]
    ModelsAnom[Models<br/>DataAnomaly]
    
    DB[(PostgreSQL)]
    Audit[Audit Log]
    
    %% Notification
    Notif[Notification<br/>frontend toast]

    %% 1: Contrôleur révise le dossier
    Ctr --|"1: ouvre liste dossiers soumis"| PageRec
    PageRec --|"2: loadRecensements(status=soumis)"| ApiClient
    ApiClient --|"3: GET /api/recensements/"| Nginx
    Nginx --|"4: get_by_status()"| RecRoute
    RecRoute --|"5: list(status)"| RecService
    RecService --|"6: query"| ModelsRec
    ModelsRec --|"7: SELECT WHERE status=soumis"| DB
    DB --|"8: [{id, exploitant, date}]"| ModelsRec
    ModelsRec --|"9: rows"| RecService
    RecService --|"10: list"| RecRoute
    RecRoute --|"11: 200 + JSON"| Nginx
    Nginx --|"12: response"| ApiClient
    ApiClient --|"13: rows"| PageRec
    PageRec --|"14: renderTable"| PageRec
    PageRec --|"15: liste affichée"| Ctr

    %% 2: Voir détails complets
    Ctr --|"16: clic sur dossier"| PageDet
    PageDet --|"17: GET /api/recensements/{id}"| ApiClient
    ApiClient --|"18: proxy"| Nginx
    Nginx --|"19: get_complet()"| RecRoute
    RecRoute --|"20: get_with_relations()"| RecService
    RecService --|"21: SELECT recensements<br/>SELECT cultures<br/>SELECT cheptel<br/>SELECT batiments<br/>SELECT eau<br/>SELECT financements"| DB
    DB --|"22: données complètes"| RecService
    RecService --|"23: dossier complet"| RecRoute
    RecRoute --|"24: 200 + full JSON"| Nginx
    Nginx --|"25: response"| ApiClient
    ApiClient --|"26: data"| PageDet
    PageDet --|"27: renderDetails()"| PageDet
    PageDet --|"28: dossier affiché"| Ctr

    %% 3: Approuver
    Ctr --|"29: clic Approuver"| PageDet
    PageDet --|"30: POST /dossier-workflow/{id}/approve"| ApiClient
    ApiClient --|"31: proxy"| Nginx
    Nginx --|"32: approve_dossier()"| WFroute
    WFroute --|"33: approve()"| WFservice
    
    WFservice --|"34: INSERT workflow_transition<br/>soumis → approuvé"| ModelsWF
    ModelsWF --|"35: INSERT"| DB
    
    WFservice --|"36: UPDATE recensements<br/>status = approuvé"| ModelsRec
    ModelsRec --|"37: UPDATE"| DB
    
    WFservice --|"38: log approve"| Audit
    Audit --|"39: INSERT audit_log"| DB
    
    WFservice --|"40: 200 OK"| WFroute
    WFroute --|"41: response"| Nginx
    Nginx --|"42: response"| ApiClient
    ApiClient --|"43: success"| PageDet
    PageDet --|"44: statut = Approuvé"| PageDet
    PageDet --|"45: ✅ dossier approuvé"| Ctr

    %% 4: Rejeter (branche alternative)
    Ctr --|"46: clic Rejeter + motif"| PageDet
    PageDet --|"47: POST /dossier-workflow/{id}/reject"| ApiClient
    ApiClient --|"48: proxy"| Nginx
    Nginx --|"49: reject_dossier()"| WFroute
    WFroute --|"50: reject(motif)"| WFservice
    
    WFservice --|"51: INSERT transition<br/>soumis → rejeté"| ModelsWF
    ModelsWF --|"52: INSERT"| DB
    WFservice --|"53: UPDATE recensements<br/>status = rejeté"| ModelsRec
    ModelsRec --|"54: UPDATE"| DB
    WFservice --|"55: log reject"| Audit
    
    WFservice --|"56: 200"| WFroute
    WFroute --|"57: response"| Nginx
    Nginx --|"58: response"| ApiClient
    ApiClient --|"59: success"| PageDet
    PageDet --|"60: notify agent"| Notif
    PageDet --|"61: ❌ dossier rejeté"| Ctr

    %% 5: Superviseur - Validation groupée
    Sup --|"62: sélectionne lots"| PageRec
    PageRec --|"63: POST /dossier-workflow/approve-batch"| ApiClient
    ApiClient --|"64: proxy"| Nginx
    Nginx --|"65: approve_batch()"| WFroute
    WFroute --|"66: batch_approve(ids)"| WFservice
    WFservice --|"67: FOR each id<br/>INSERT transition<br/>UPDATE recensement"| DB
    DB --|"68: all ok"| WFservice
    WFservice --|"69: batch result"| WFroute
    WFroute --|"70: 200"| Nginx
    Nginx --|"71: response"| ApiClient
    ApiClient --|"72: result"| PageRec
    PageRec --|"73: X dossiers approuvés"| Sup

    style Ctr fill:#e8eaf6,stroke:#283593,stroke-width:2px
    style Sup fill:#e8eaf6,stroke:#283593,stroke-width:2px
    style DB fill:#e3f2fd,stroke:#1565c0
    style Notif fill:#fff9c4,stroke:#f9a825
```

---

## 5. Diagramme de Collaboration — SIG Carte Interactive

```mermaid
graph TB
    %% Acteurs
    User((Utilisateur))
    
    %% Composants
    Leaflet[Leaflet.js<br/>Carte interactive]
    LayerControl[Contrôleur<br/>de couches]
    Popup[Popups<br/>d'information]
    GeoJSONLayer[L.geoJSON<br/>couche vectorielle]
    
    ApiClient[api.js]
    Nginx[nginx]
    
    ExpRoute[Exploitations<br/>/api/exploitations/geojson]
    WilRoute[Wilayas<br/>/api/wilayas/geojson]
    ComRoute[Communes<br/>/api/communes/]
    
    SpatialService[Service Spatial<br/>PostGIS queries]
    
    PG[PostgreSQL<br/>+ PostGIS]
    
    %% Navigation
    SessionStorage[sessionStorage<br/>focus_exploitant]
    HashRouter[hash router<br/>backend.js]

    %% 1: Chargement de la carte
    User --|"1: ouvre page SIG"| Leaflet
    Leaflet --|"2: initMap()"| Leaflet
    Leaflet --|"3: L.map(container)"| Leaflet
    
    Leaflet --|"4: GET /api/exploitations/geojson"| ApiClient
    ApiClient --|"5: proxy"| Nginx
    Nginx --|"6: get_geojson()"| ExpRoute
    ExpRoute --|"7: get_exploitations_geojson()"| SpatialService
    SpatialService --|"8: ST_AsGeoJSON(geom)<br/>FROM exploitations<br/>WHERE geom && bbox"| PG
    PG --|"9: FeatureCollection"| SpatialService
    SpatialService --|"9b: FeatureCollection"| ExpRoute
    ExpRoute --|"10: 200 GeoJSON"| Nginx
    Nginx --|"11: response"| ApiClient
    ApiClient --|"12: GeoJSON data"| GeoJSONLayer
    
    Leaflet --|"13: GET /api/wilayas/geojson"| ApiClient
    ApiClient --|"14: proxy"| Nginx
    Nginx --|"15: get_wilayas_geojson()"| WilRoute
    WilRoute --|"16: get_geojson()"| SpatialService
    SpatialService --|"17: ST_AsGeoJSON(geom)<br/>FROM wilayas"| PG
    PG --|"18: polygons"| SpatialService
    SpatialService --|"19: GeoJSON"| WilRoute
    WilRoute --|"20: 200"| Nginx
    Nginx --|"21: response"| ApiClient
    ApiClient --|"22: wilayas data"| LayerControl
    
    LayerControl --|"23: L.geoJSON(data, style)"| Leaflet
    GeoJSONLayer --|"24: addTo(map)<br/>cluster/marqueurs"| Leaflet
    Leaflet --|"25: 🌍 carte chargée"| User

    %% 2: Intéraction - Clic sur marqueur
    User --|"26: clic sur exploitation"| Leaflet
    Leaflet --|"27: get feature properties"| GeoJSONLayer
    GeoJSONLayer --|"28: {id, nom, exploitant, ...}"| Leaflet
    Leaflet --|"29: bindPopup(html)"| Popup
    Popup --|"30: 🪟 popup: nom + boutons"| User

    %% 3: Navigation contextuelle
    User --|"31: clic Voir exploitant"| Popup
    Popup --|"32: SIGNav.goExploitant(id)"| SessionStorage
    SessionStorage --|"33: set focus_exploitant"| SessionStorage
    SessionStorage --|"34: hash = #exploitants"| HashRouter
    HashRouter --|"35: loadPage(exploitants)"| HashRouter
    HashRouter --|"36: 🔄 redirection"| User

    %% 4: Filtrage
    User --|"37: sélection wilaya"| LayerControl
    LayerControl --|"38: GET geojson?wilaya_id=X"| ApiClient
    ApiClient --|"39: proxy"| Nginx
    Nginx --|"40: filtered query"| ExpRoute
    ExpRoute --|"41: WHERE wilaya_id=X"| SpatialService
    SpatialService --|"42: requête filtrée"| PG
    PG --|"43: résultats filtrés"| SpatialService
    SpatialService --|"44: GeoJSON"| ExpRoute
    ExpRoute --|"45: 200"| Nginx
    Nginx --|"46: response"| ApiClient
    ApiClient --|"47: new data"| GeoJSONLayer
    GeoJSONLayer --|"48: remove + add layer"| Leaflet
    Leaflet --|"49: 🗺️ carte mise à jour"| User

    style User fill:#e8eaf6,stroke:#283593,stroke-width:2px
    style PG fill:#e3f2fd,stroke:#1565c0
    style SessionStorage fill:#fff9c4,stroke:#f9a825
```

---

## 6. Diagramme de Collaboration — Monitoring Complet

```mermaid
graph TB
    %% Acteurs
    Sup((Superviseur))
    
    %% Frontend
    Dash[dashboard.html<br/>KPI charts]
    AuditPage[audit-logs.html<br/>logs table]
    AnomPage[anomaly-detection.html<br/>anomalies list]
    MonitPage[login-monitoring.html<br/>connexions]
    
    ApiClient[api.js]
    Nginx[nginx]
    
    %% Backend
    ExpRoute[Exploitations API]
    RecRoute[Recensements API]
    AuditRoute[Audit Logs API<br/>/api/audit]
    AnomRoute[Anomalies API<br/>/api/anomalies]
    MonitRoute[Login Monitoring<br/>/api/login-monitoring]
    
    AuditService[Audit Service]
    AnomService[Anomaly Detection<br/>Service]
    MonitorService[Login Attempt<br/>Service]
    
    DB[(PostgreSQL)]
    
    %% 1: Dashboard KPI
    Sup --|"1: ouvre dashboard"| Dash
    Dash --|"2: loadKPIs()"| Dash
    
    Dash --|"3: GET /api/exploitations/?limit=0"| ApiClient
    ApiClient --|"4: COUNT"| ExpRoute
    ExpRoute --|"5: SELECT COUNT(*)"| DB
    DB --|"6: {total: 1500}"| ExpRoute
    ExpRoute --|"7: total"| ApiClient
    ApiClient --|"8: total expl"| Dash
    
    Dash --|"9: GET /api/recensements/?limit=0"| ApiClient
    ApiClient --|"10: COUNT group by status"| RecRoute
    RecRoute --|"11: SELECT status, COUNT(*)"| DB
    DB --|"12: [{brouillon:N}, {soumis:N}, ...]"| RecRoute
    RecRoute --|"13: stats"| ApiClient
    ApiClient --|"14: stats recensements"| Dash
    
    Dash --|"15: renderCharts()"| Dash
    Dash --|"16: 📊 KPIs affichés"| Sup

    %% 2: Journaux d'audit
    Sup --|"17: ouvre audit logs"| AuditPage
    AuditPage --|"18: GET /api/audit?skip=0&limit=100"| ApiClient
    ApiClient --|"19: proxy"| Nginx
    Nginx --|"20: get_logs()"| AuditRoute
    AuditRoute --|"21: get_logs(skip, limit)"| AuditService
    AuditService --|"22: SELECT * FROM audit_log<br/>ORDER BY created_at DESC<br/>LIMIT 100"| DB
    DB --|"23: [{user, action, table, ts, ...}]"| AuditService
    AuditService --|"24: logs"| AuditRoute
    AuditRoute --|"25: 200 + logs"| Nginx
    Nginx --|"26: response"| ApiClient
    ApiClient --|"27: logs data"| AuditPage
    AuditPage --|"28: renderTable()"| AuditPage
    AuditPage --|"29: 📋 logs affichés"| Sup

    %% 3: Anomalies
    Note[💡 Détection automatique<br/>s'exécute en tâche de fond]
    
    AnomService --|"30: detect_anomalies()"| AnomService
    AnomService --|"31: Règle 1: superficie > parcelle"| DB
    AnomService --|"32: Règle 2: date < campagne start"| DB
    AnomService --|"33: Règle 3: doublons exploitants"| DB
    DB --|"34: résultats"| AnomService
    AnomService --|"35: INSERT data_anomalies"| DB
    DB --|"36: anomalies créées"| AnomService
    
    Sup --|"37: ouvre anomalies"| AnomPage
    AnomPage --|"38: GET /api/anomalies"| ApiClient
    ApiClient --|"39: proxy"| Nginx
    Nginx --|"40: get_anomalies()"| AnomRoute
    AnomRoute --|"41: get_unreviewed()"| AnomService
    AnomService --|"42: SELECT * FROM data_anomalies<br/>WHERE reviewed=false"| DB
    DB --|"43: [{id, type, severity, ...}]"| AnomService
    AnomService --|"44: anomalies"| AnomRoute
    AnomRoute --|"45: 200 + list"| Nginx
    Nginx --|"46: response"| ApiClient
    ApiClient --|"47: anomalies"| AnomPage
    AnomPage --|"48: render()"| AnomPage
    AnomPage --|"49: ⚠️ N anomalies"| Sup

    %% 4: Révision d'anomalie
    Sup --|"50: clic Réviser anomalie"| AnomPage
    AnomPage --|"51: POST /api/anomalies/{id}/review"| ApiClient
    ApiClient --|"52: proxy"| Nginx
    Nginx --|"53: review(id, true)"| AnomRoute
    AnomRoute --|"54: set_reviewed()"| AnomService
    AnomService --|"55: UPDATE data_anomalies<br/>SET reviewed=true"| DB
    DB --|"56: OK"| AnomService
    AnomService --|"57: log"| AuditService
    AuditService --|"58: INSERT audit_log"| DB
    AnomService --|"59: 200"| AnomRoute
    AnomRoute --|"60: response"| Nginx
    Nginx --|"61: response"| ApiClient
    ApiClient --|"62: success"| AnomPage
    AnomPage --|"63: ✅ anomalie révisée"| Sup

    %% 5: Monitoring connexions
    Sup --|"64: ouvre monitoring"| MonitPage
    MonitPage --|"65: GET /api/login-monitoring/attempts"| ApiClient
    ApiClient --|"66: proxy"| Nginx
    Nginx --|"67: get_attempts()"| MonitRoute
    MonitRoute --|"68: list_attempts()"| MonitorService
    MonitorService --|"69: SELECT * FROM user_login_attempts<br/>ORDER BY attempted_at DESC"| DB
    DB --|"70: [{email, ip, success, ...}]"| MonitorService
    MonitorService --|"71: attempts"| MonitRoute
    MonitRoute --|"72: 200 + list"| Nginx
    Nginx --|"73: response"| ApiClient
    ApiClient --|"74: data"| MonitPage
    MonitPage --|"75: renderTable()"| MonitPage
    MonitPage --|"76: 📊 tentatives affichées"| Sup

    style Sup fill:#e8eaf6,stroke:#283593,stroke-width:2px
    style DB fill:#e3f2fd,stroke:#1565c0
    style Note fill:#fff9c4,stroke:#f9a825
```

---

## 7. Diagramme de Collaboration — Administration Complète

```mermaid
graph TB
    %% Acteurs
    Admin((Administrateur))
    
    %% Frontend
    UserPage[users.html<br/>gestion utilisateurs]
    RefPage[references.html<br/>référentiels]
    DbPage[admin-db.html<br/>sauvegarde]
    ApiClient[api.js]
    Nginx[nginx]
    
    %% Backend
    AuthRoute[Auth Router<br/>/api/auth/*]
    RefRoute[References Router<br/>/api/wilayas/ etc]
    DbRoute[Admin DB Router<br/>/api/admin/db]
    
    AuthService[Auth Service]
    RBAC[RBAC Core]
    BackupService[Backup Service]
    
    UserModel[User Model]
    RoleModel[Role Model]
    TerritoryModel[Territory Model]
    PermissionModel[Permission Model]
    
    DB[(PostgreSQL)]
    FileSystem[Système de fichiers<br/>backups/]

    %% 1: CRUD Utilisateurs
    Admin --|"1: ouvre users.html"| UserPage
    UserPage --|"2: GET /api/auth/users"| ApiClient
    ApiClient --|"3: proxy"| Nginx
    Nginx --|"4: list_users()"| AuthRoute
    AuthRoute --|"5: get_users()"| AuthService
    AuthService --|"6: SELECT users + roles"| UserModel
    UserModel --|"7: JOIN user_roles"| DB
    DB --|"8: [{id, email, role, ...}]"| AuthService
    AuthService --|"9: users list"| AuthRoute
    AuthRoute --|"10: 200"| Nginx
    Nginx --|"11: response"| ApiClient
    ApiClient --|"12: users data"| UserPage
    UserPage --|"13: renderTable"| UserPage
    UserPage --|"14: liste utilisateurs"| Admin

    %% 2: Créer utilisateur + assigner rôle
    Admin --|"15: clic Ajouter + formulaire"| UserPage
    UserPage --|"16: POST /api/auth/register"| ApiClient
    ApiClient --|"17: proxy"| Nginx
    Nginx --|"18: register(data)"| AuthRoute
    AuthRoute --|"19: register_user()"| AuthService
    
    AuthService --|"20: hash password"| AuthService
    AuthService --|"21: INSERT users"| UserModel
    UserModel --|"22: INSERT"| DB
    DB --|"23: user created"| UserModel
    UserModel --|"24: user object"| AuthService
    
    AuthService --|"25: assign_role(user_id, role_id)"| RBAC
    RBAC --|"26: INSERT user_roles"| RoleModel
    RoleModel --|"27: INSERT"| DB
    DB --|"28: role assigned"| RBAC
    RBAC --|"29: ok"| AuthService
    
    AuthService --|"30: 201 Created"| AuthRoute
    AuthRoute --|"31: response"| Nginx
    Nginx --|"32: response"| ApiClient
    ApiClient --|"33: success"| UserPage
    UserPage --|"34: ✅ utilisateur créé"| Admin

    %% 3: Affecter territoire
    Admin --|"35: sélection wilaya/commune"| UserPage
    UserPage --|"36: POST /api/auth/users/{id}/territories"| ApiClient
    ApiClient --|"37: proxy"| Nginx
    Nginx --|"38: add_territory()"| AuthRoute
    AuthRoute --|"39: add_territory()"| RBAC
    RBAC --|"40: INSERT user_territories"| TerritoryModel
    TerritoryModel --|"41: INSERT"| DB
    DB --|"42: saved"| RBAC
    RBAC --|"43: 200"| AuthRoute
    AuthRoute --|"44: response"| Nginx
    Nginx --|"45: response"| ApiClient
    ApiClient --|"46: success"| UserPage
    UserPage --|"47: 🗺️ territoire affecté"| Admin

    %% 4: Gérer permissions
    Admin --|"48: modifier permissions"| UserPage
    UserPage --|"49: PUT /api/auth/users/{id}/permissions"| ApiClient
    ApiClient --|"50: proxy"| Nginx
    Nginx --|"51: update_permissions()"| AuthRoute
    AuthRoute --|"52: set_permissions()"| RBAC
    RBAC --|"53: UPSERT user_permissions"| PermissionModel
    PermissionModel --|"54: UPDATE/INSERT"| DB
    DB --|"55: ok"| RBAC
    RBAC --|"56: 200"| AuthRoute
    AuthRoute --|"57: response"| Nginx
    Nginx --|"58: response"| ApiClient
    ApiClient --|"59: success"| UserPage
    UserPage --|"60: ✅ permissions mises à jour"| Admin

    %% 5: Gérer référentiels
    Admin --|"61: ouvre référentiels"| RefPage
    RefPage --|"62: GET /api/wilayas/"| ApiClient
    RefPage --|"63: GET /api/communes/"| ApiClient
    RefPage --|"64: GET /api/type_cultures/"| ApiClient
    ApiClient --|"65: proxy"| Nginx
    Nginx --|"66: get references"| RefRoute
    RefRoute --|"67: SELECT all"| DB
    DB --|"68: lists"| RefRoute
    RefRoute --|"69: 200 + data"| Nginx
    Nginx --|"70: response"| ApiClient
    ApiClient --|"71: ref data"| RefPage
    RefPage --|"72: generic-crud render"| RefPage
    Admin --|"73: édite / ajoute / supprime"| RefPage
    RefPage --|"74: POST/PUT/DELETE"| ApiClient
    ApiClient --|"75: proxy"| Nginx
    Nginx --|"76: modify ref"| RefRoute
    RefRoute --|"77: CRUD op"| DB
    DB --|"78: done"| RefRoute
    RefRoute --|"79: 200"| Nginx
    Nginx --|"80: response"| ApiClient
    ApiClient --|"81: success"| RefPage
    RefPage --|"82: ✅ référentiel mis à jour"| Admin

    %% 6: Sauvegarde BDD
    Admin --|"83: clic Sauvegarder"| DbPage
    DbPage --|"84: POST /api/admin/db/backup"| ApiClient
    ApiClient --|"85: proxy"| Nginx
    Nginx --|"86: create_backup()"| DbRoute
    DbRoute --|"87: run_pg_dump()"| BackupService
    BackupService --|"88: pg_dump -U postgres db_name<br/> > backup_20260509.sql.gz"| FileSystem
    FileSystem --|"89: file saved"| BackupService
    BackupService --|"90: file_path"| DbRoute
    DbRoute --|"91: 200 + download link"| Nginx
    Nginx --|"92: response"| ApiClient
    ApiClient --|"93: blob"| DbPage
    DbPage --|"94: download file"| DbPage
    DbPage --|"95: 💾 backup téléchargé"| Admin

    style Admin fill:#e8eaf6,stroke:#283593,stroke-width:2px
    style DB fill:#e3f2fd,stroke:#1565c0
    style FileSystem fill:#fff9c4,stroke:#f9a825
```

---

## 8. Diagramme de Collaboration — Déploiement Infrastructure

```mermaid
graph TB
    Dev((Développeur))
    Prod((Utilisateur<br/>Production))
    
    subgraph GIT[Git Repository]
        Code[Code Source<br/>backend/ + frontend/]
        Compose[docker-compose.yml<br/>docker-compose.prod.yml]
        SSL[ssl/ certs]
    end
    
    subgraph HOST[Docker Host Machine]
        subgraph COMPOSE[Docker Compose]
            subgraph FrontendService[frontend - nginx:1.25-alpine]
                NginxC[nginx.conf]
                Port80[Port 80 → HTTPS redirect]
                Port443[Port 443 → SSL]
                StaticFiles[/usr/share/nginx/html<br/>index.html + pages/ + js/ + css/]
            end
            
            subgraph BackendService[backend - python:3.11-slim]
                Gunicorn[gunicorn<br/>4 uvicorn workers]
                FastAPIApp[FastAPI app<br/>app.main:app]
                HealthCheck[/health endpoint]
            end
            
            subgraph DatabaseService[db - postgis/postgis:16]
                Postgres[PostgreSQL 16]
                PostGIS[PostGIS 3.4]
                Port5432[Port 5432]
            end
            
            subgraph CacheService[redis - redis:7-alpine]
                RedisServer[Redis Server]
                Port6379[Port 6379]
            end
            
            subgraph CronService[backup-cron - postgres:16-alpine]
                PGDump[pg_dump daily<br/>02:00 UTC]
                Retention[Rétention<br/>30 jours]
            end
        end
        
        subgraph Volumes[Docker Volumes]
            Pgdata[(pgdata<br/>données PostgreSQL)]
            Backups[(backups<br/>archives .sql.gz)]
            AppCode[/app<br/>code backend mounté]
            FrontendCode[/usr/share/nginx/html<br/>frontend mounté]
        end
        
        subgraph Network[Réseau Interne]
            NetBackend[backend:8000]
            NetDB[db:5432]
            NetRedis[redis:6379]
        end
    end

    %% Développement
    Dev --|"1: git push"| Code
    Code --|"2: docker compose build"| BackendService
    Code --|"3: docker compose build"| FrontendService
    Compose --|"4: docker compose up -d"| HOST
    SSL --|"5: mount SSL certs"| FrontendService

    %% Dépendances démarrage
    DatabaseService -->|"6: health check"| HOST
    CacheService -->|"7: health check"| HOST
    BackendService -->|"8: depends_on db+redis"| DatabaseService
    BackendService -->|"9: depends_on"| CacheService
    FrontendService -->|"10: depends_on backend"| BackendService

    %% Communication runtime
    FrontendService -->|"11: proxy_pass /api/"| BackendService
    BackendService -->|"12: SQLAlchemy"| DatabaseService
    BackendService -->|"13: redis-py"| CacheService
    BackendService -->|"14: health"| HealthCheck
    
    DatabaseService -->|"15: pg_dump"| CronService
    CronService -->|"16: écrire archive"| Backups
    DatabaseService -.->|"17: stocker données"| Pgdata
    
    %% Volumes bind mount
    BackendService -.->|"18: hot-reload"| AppCode
    FrontendService -.->|"19: serve static"| FrontendCode

    %% Production
    Prod --|"20: https://localhost"| FrontendService
    FrontendService -->|"21: 443 → SSL → static"| StaticFiles
    FrontendService -->|"22: /api/* → :8000"| FastAPIApp
    FastAPIApp -->|"23: SQL queries"| Postgres
    FastAPIApp -->|"24: cache/session"| RedisServer

    style Dev fill:#e8eaf6,stroke:#283593,stroke-width:2px
    style Prod fill:#e8eaf6,stroke:#283593,stroke-width:2px
    style Pgdata fill:#e3f2fd,stroke:#1565c0
    style Backups fill:#fff9c4,stroke:#f9a825
```

---

## Résumé des Flux par Diagramme

| # | Diagramme | Participants | Messages | Flux principal |
|---|-----------|-------------|----------|----------------|
| 1 | Authentification | 9 | 17 | User → Browser → Nginx → AuthRoute → AuthService → DB → Redis |
| 2 | Créer Exploitant | 9 | 24 | Agent → Page → CrudForm → ApiClient → Nginx → Route → Service → DB |
| 3 | Wizard Recensement | 10 | 40 | Agent → WizardUI → Wizard → ApiClient → Multi-routes → Multi-services → DB |
| 4 | Workflow Validation | 11 | 73 | Contrôleur/Superviseur → Pages → ApiClient → WFroute → WFservice → DB |
| 5 | SIG Carte | 10 | 49 | User → Leaflet → ApiClient → Routes → SpatialService → PostGIS |
| 6 | Monitoring | 10 | 76 | Superviseur → Pages → ApiClient → Routes → Services → DB |
| 7 | Administration | 10 | 95 | Admin → Pages → ApiClient → Routes → AuthService/RBAC → DB |
| 8 | Infrastructure | 12+ | 24 | Dev/Prod → Docker → Services → Volumes → Réseau |
