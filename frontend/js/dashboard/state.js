/**
 * Filter State Management Module
 * Manages global filter state and notifies subscribers of changes
 */
const FilterState = (() => {
    // Internal state
    let state = {
        campagne_id: null,
        wilaya_id: null,
        commune_id: null,
        lang: 'fr' // Default language
    };

    // Subscribers list for observer pattern
    const subscribers = new Set();

    /**
     * Notifies all subscribers of state changes
     * @private
     */
    const _notify = () => {
        const currentState = getState();
        subscribers.forEach(callback => {
            try {
                callback(currentState);
            } catch (error) {
                console.error('Error in state subscriber:', error);
            }
        });
    };

    /**
     * Gets a copy of the current state
     * @returns {Object} Current state
     */
    const getState = () => ({ ...state });

    /**
     * Sets state partially or completely
     * @param {Object} partialState - Partial state object to merge
     */
    const setState = (partialState) => {
        state = { ...state, ...partialState };
        
        // Handle document attributes for language changes
        if (partialState.lang) {
            document.documentElement.lang = state.lang;
            document.documentElement.dir = state.lang === 'ar' ? 'rtl' : 'ltr';
        }
        
        _notify();
    };

    /**
     * Subscribes a listener to state changes
     * @param {Function} callback - Function to call when state changes
     * @returns {Function} Unsubscribe function
     */
    const subscribe = (callback) => {
        subscribers.add(callback);
        // Return unsubscribe function
        return () => subscribers.delete(callback);
    };

    /**
     * Resets state to initial values
     */
    const resetState = () => {
        state = {
            campagne_id: null,
            wilaya_id: null,
            commune_id: null,
            lang: 'fr'
        };
        _notify();
    };

    // Public API
    return {
        getState,
        setState,
        subscribe,
        resetState
    };
})();