(function () {
    const input = document.getElementById('event-search');
    const category = document.getElementById('category-filter');
    const suggestions = document.getElementById('search-suggestions');

    if (!input || !suggestions) return;

    let requestId = 0;

    function hideSuggestions() {
        suggestions.hidden = true;
        suggestions.innerHTML = '';
    }

    async function updateSuggestions() {
        const query = input.value.trim();
        if (!query) {
            hideSuggestions();
            return;
        }

        const currentRequest = ++requestId;
        const params = new URLSearchParams({ search: query });
        if (category && category.value) params.set('category', category.value);

        try {
            const response = await fetch(input.dataset.suggestionsUrl + '?' + params.toString(), {
                headers: { 'X-Requested-With': 'XMLHttpRequest' }
            });
            if (!response.ok || currentRequest !== requestId) return;
            const data = await response.json();

            suggestions.innerHTML = '';
            if (!data.events.length) {
                suggestions.innerHTML = '<div class="search-suggestion-empty">No matching events found</div>';
            } else {
                data.events.forEach(function (event) {
                    const link = document.createElement('a');
                    link.className = 'search-suggestion';
                    link.href = event.url;
                    link.innerHTML = '<strong></strong><small></small>';
                    link.querySelector('strong').textContent = event.title;
                    link.querySelector('small').textContent = event.category;
                    suggestions.appendChild(link);
                });
            }
            suggestions.hidden = false;
        } catch (error) {
            hideSuggestions();
        }
    }

    input.addEventListener('input', updateSuggestions);
    if (category) category.addEventListener('change', updateSuggestions);

    document.addEventListener('click', function (event) {
        if (!suggestions.contains(event.target) && event.target !== input) {
            hideSuggestions();
        }
    });

    document.addEventListener('keydown', function (event) {
        if (event.key === 'Escape') hideSuggestions();
    });
})();
