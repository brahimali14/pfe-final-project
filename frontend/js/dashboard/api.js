const ApiService = (() => {
    const BASE_URL = (window.AGRIDASH_API_BASE || '') + '/api/v1/dashboard';

    const _CLIENT_ONLY_KEYS = new Set(['lang']);

    const serializeFilters = (filters) => {
        const params = new URLSearchParams();
        for (const [key, value] of Object.entries(filters)) {
            if (_CLIENT_ONLY_KEYS.has(key)) continue;
            if (value !== null && value !== undefined && value !== '') {
                params.append(key, value);
            }
        }
        return params;
    };

    const fetchData = async (endpoint, filters = {}) => {
        const queryString = serializeFilters(filters).toString();
        const url = queryString
            ? `${BASE_URL}${endpoint}?${queryString}`
            : `${BASE_URL}${endpoint}`;

        try {
            const response = await fetch(url, {
                method: 'GET',
                headers: {
                    'Accept': 'application/json',
                    'Content-Type': 'application/json'
                }
            });

            if (!response.ok) {
                throw new Error(`API request failed with status ${response.status}`);
            }

            return await response.json();
        } catch (error) {
            console.error('API Service Error:', error);
            return null;
        }
    };

    return {
        fetchData
    };
})();
