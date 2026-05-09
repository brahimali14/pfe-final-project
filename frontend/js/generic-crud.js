/**
 * generic-crud.js — Reusable CRUD page generator
 * 
 * Eliminates duplication across exploitants, exploitations, users pages
 * Provides a standardized lifecycle for CRUD pages: list, create, edit, delete
 * 
 * Usage:
 *   const page = window.GenericCRUD.create({
 *       endpoint: '/exploitants/',
 *       schema: window.FormSchemas.exploitant,
 *       tbodyId: 'exploitants-tbody',
 *       paginationId: 'exploitants-pagination',
 *       columns: [...],
 *       modalId: 'exploitant-modal',
 *       formBodyId: 'exploitant-form-body',
 *       ...handlers/
 *   });
 *   window.PageMount = () => page.load();
 *   window.PageUnmount = () => page.unload();
 */

const GenericCRUD = (() => {

    function create(config = {}) {
        // Config extraction
        const endpoint = config.endpoint || '/items/';
        const schema = config.schema || { fields: [] };
        const tbodyId = config.tbodyId || 'tbody';
        const paginationId = config.paginationId || 'pagination';
        const modalId = config.modalId || 'modal';
        const formBodyId = config.formBodyId || 'form-body';
        const columns = config.columns || [];
        const actions = config.actions || [];
        
        // Optional handlers (can override behavior)
        const handlers = {
            beforeLoad: config.beforeLoad || (() => {}),
            afterLoad: config.afterLoad || (() => {}),
            beforeSave: config.beforeSave || ((payload) => payload),
            afterSave: config.afterSave || (() => {}),
            beforeDelete: config.beforeDelete || ((id) => true),
            afterDelete: config.afterDelete || (() => {}),
            prepareRow: config.prepareRow || ((row) => row),
        };

        // Internal state
        let state = {
            alive: false,
            editingId: null,
            pageRows: [],
            page: 1,
            limit: config.limit || 50,
            total: 0,
        };

        // ─ TABLE RENDERING ─
        function renderTable(rows = []) {
            const tbody = document.getElementById(tbodyId);
            if (!tbody || !window.CrudTable) return;
            
            const prepared = rows.map(r => handlers.prepareRow(r));
            window.CrudTable.renderTable({
                tbody,
                rows: prepared,
                rowIdField: 'id',
                emptyMessage: window.t ? window.t('no_data') : 'Aucune donnée',
                columns,
                actions,
            });
        }

        function renderPageination() {
            const container = document.getElementById(paginationId);
            if (!container || !window.Crud) return;
            window.Crud.renderPagination(container, {
                page: state.page,
                limit: state.limit,
                total: state.total,
                onChange: (nextPage) => {
                    state.page = nextPage;
                    load();
                },
            });
        }

        // ─ DATA LOADING ─
        async function load() {
            if (!state.alive) return;
            
            const tbody = document.getElementById(tbodyId);
            if (!tbody) return;
            
            tbody.innerHTML = '<tr><td colspan="' + (columns.length + 1) + '" class="table-state-cell"><i class="fas fa-spinner fa-spin app-spinner-inline"></i></td></tr>';
            
            try {
                handlers.beforeLoad();
                
                const result = await window.Crud.loadPage(endpoint, {
                    page: state.page,
                    limit: state.limit,
                });
                
                if (!state.alive) return;
                
                state.pageRows = result.rows || [];
                state.total = result.total || 0;
                
                renderTable(state.pageRows);
                renderPageination();
                
                handlers.afterLoad();
            } catch (e) {
                const msg = (e && e.message) || 'Erreur lors du chargement';
                tbody.innerHTML = '<tr><td colspan="' + (columns.length + 1) + '" class="table-state-cell error-state"><i class="fas fa-exclamation-triangle"></i> ' + window.CrudTable.escapeHtml(msg) + '</td></tr>';
                if (window.Api && typeof window.Api.logError === 'function') {
                    window.Api.logError({ message: msg, context: 'load_' + endpoint });
                }
            }
        }

        // ─ MODAL MANAGEMENT ─
        async function showForm(row = null) {
            const modal = document.getElementById(modalId);
            const formBody = document.getElementById(formBodyId);
            if (!modal || !formBody || !window.CrudForm) return;
            
            state.editingId = row && row.id ? row.id : null;
            const isEdit = !!state.editingId;
            
            // Update modal title if present
            const titleEl = modal.querySelector('[id*="-title"]');
            if (titleEl) {
                titleEl.textContent = isEdit
                    ? (window.t ? window.t('edit_item') : 'Modifier')
                    : (window.t ? window.t('add_item') : 'Ajouter');
            }
            
            // Render form
            const data = row || {};
            await window.CrudForm.renderForm(formBody, schema, data);
            modal.style.display = 'block';
        }

        function closeForm() {
            const modal = document.getElementById(modalId);
            if (modal) modal.style.display = 'none';
            state.editingId = null;
        }

        // ─ FORM SUBMISSION ─
        async function submitForm(event) {
            event.preventDefault();
            if (!state.alive) return;
            
            const isEdit = !!state.editingId;
            const mode = isEdit ? 'edit' : 'create';
            
            const raw = window.CrudForm.collectValues(schema);
            const errors = window.CrudForm.validate(schema, raw, mode);
            
            if (errors.length) {
                if (window.UI && typeof window.UI.showError === 'function') {
                    window.UI.showError(errors[0]);
                }
                return;
            }
            
            let payload = handlers.beforeSave(raw, mode);
            
            const btn = event.target.querySelector('button[type="submit"]');
            if (btn) {
                const original = btn.innerHTML;
                btn.disabled = true;
                try {
                    const saved = await window.Crud.submitForm(
                        endpoint,
                        payload,
                        isEdit ? 'PUT' : 'POST',
                        { id: state.editingId || null }
                    );
                    
                    handlers.afterSave(saved, mode);
                    closeForm();
                    await load();
                    
                    if (window.UI && typeof window.UI.showSuccess === 'function') {
                        window.UI.showSuccess(window.t ? window.t('save_success') : 'Sauvegardé');
                    }
                } catch (e) {
                    if (window.Api && typeof window.Api.logError === 'function') {
                        window.Api.logError({ message: (e && e.message) || 'Save failed', context: 'submit_' + endpoint, mode });
                    }
                } finally {
                    if (btn) btn.innerHTML = original;
                    if (btn) btn.disabled = false;
                }
            }
        }

        // ─ DELETE ─
        async function deleteItem(id) {
            if (!confirm(window.t ? window.t('confirm_delete') : 'Êtes-vous sûr ?')) return;
            
            try {
                if (handlers.beforeDelete && !handlers.beforeDelete(id)) return;
                
                await window.Crud.deleteItem(endpoint, id);
                
                handlers.afterDelete(id);
                await load();
                
                if (window.UI && typeof window.UI.showSuccess === 'function') {
                    window.UI.showSuccess(window.t ? window.t('delete_success') : 'Supprimé');
                }
            } catch (e) {
                if (window.Api && typeof window.Api.logError === 'function') {
                    window.Api.logError({ message: (e && e.message) || 'Delete failed', context: 'delete_' + endpoint });
                }
            }
        }

        // ─ FILTER (local) ─
        function filter(query = '') {
            const lowercaseQuery = query.toLowerCase();
            const filtered = state.pageRows.filter(row => {
                return Object.values(row).some(v => 
                    String(v).toLowerCase().includes(lowercaseQuery)
                );
            });
            renderTable(filtered);
        }

        // ─ LIFECYCLE ─
        function mount() {
            state.alive = true;
            load();
        }

        function unmount() {
            state.alive = false;
            state.editingId = null;
            const modal = document.getElementById(modalId);
            if (modal) modal.style.display = 'none';
        }

        // Public API
        return {
            load,
            showForm,
            closeForm,
            submitForm,
            deleteItem,
            filter,
            mount,
            unmount,
            getState: () => ({}),  // Shallow copy for inspection
            getRows: () => [...state.pageRows],
            getEditingId: () => state.editingId,
        };
    }

    return {
        create,
    };
})();

window.GenericCRUD = GenericCRUD;
