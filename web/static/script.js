// =============================================================================
// E-TOURISM KG EXPLORER - JAVASCRIPT
// =============================================================================

// State
let allData = {
    hotels: [],
    attractions: [],
    restaurants: [],
    cities: []
};

// Sample SPARQL queries
const sampleQueries = {
    q1: `PREFIX : <http://example.org/etourism#>
PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>

SELECT ?hotelName ?rating ?starRating ?cityName
WHERE {
    ?hotel rdf:type :Hotel ;
           :name ?hotelName ;
           :rating ?rating ;
           :starRating ?starRating ;
           :locatedIn ?city .
    ?city :name ?cityName .
    FILTER (?rating > 4.0)
}
ORDER BY DESC(?rating)`,

    q2: `PREFIX : <http://example.org/etourism#>
PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>

SELECT ?cityName (COUNT(?place) AS ?placeCount)
WHERE {
    ?place :locatedIn ?city .
    ?city :name ?cityName .
}
GROUP BY ?cityName
ORDER BY DESC(?placeCount)`,

    q3: `PREFIX : <http://example.org/etourism#>
PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>

SELECT ?placeType (AVG(?rating) AS ?avgRating) (COUNT(?place) AS ?count)
WHERE {
    {
        ?place rdf:type :Hotel ; :rating ?rating .
        BIND("Hotel" AS ?placeType)
    } UNION {
        ?place rdf:type :TouristAttraction ; :rating ?rating .
        BIND("TouristAttraction" AS ?placeType)
    } UNION {
        ?place rdf:type :Restaurant ; :rating ?rating .
        BIND("Restaurant" AS ?placeType)
    }
}
GROUP BY ?placeType
ORDER BY DESC(?avgRating)`,

    q4: `PREFIX : <http://example.org/etourism#>
PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>

SELECT ?attractionName ?rating ?cityName
WHERE {
    ?attraction rdf:type :TouristAttraction ;
                :name ?attractionName ;
                :rating ?rating ;
                :locatedIn ?city .
    ?city :name ?cityName .
}
ORDER BY DESC(?rating)`,

    q5: `PREFIX : <http://example.org/etourism#>

SELECT ?place1Name ?place2Name
WHERE {
    ?place1 :nearTo ?place2 ;
            :name ?place1Name .
    ?place2 :name ?place2Name .
}`,

    q6: `PREFIX : <http://example.org/etourism#>
PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>

SELECT ?hotelName ?cityName ?rating (COUNT(?amenity) AS ?amenityCount)
WHERE {
    ?hotel rdf:type :Hotel ;
           :name ?hotelName ;
           :rating ?rating ;
           :priceRange ?price ;
           :locatedIn ?city ;
           :hasAmenity ?amenity .
    ?city :name ?cityName .
    FILTER(STR(?price) = "Luxury")
}
GROUP BY ?hotelName ?cityName ?rating
HAVING (COUNT(?amenity) >= 3)
ORDER BY DESC(?rating)`,

    q7: `PREFIX : <http://example.org/etourism#>
PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>

SELECT ?placeName ?placeType ?rating
WHERE {
    ?city a :City ; :name ?cityName .
    FILTER(STR(?cityName) = "Algiers")
    {
        ?place rdf:type :Hotel ;
               :locatedIn ?city ;
               :name ?placeName ;
               :rating ?rating .
        BIND("Hotel" AS ?placeType)
    }
    UNION
    {
        ?place rdf:type :TouristAttraction ;
               :locatedIn ?city ;
               :name ?placeName ;
               :rating ?rating .
        BIND("Attraction" AS ?placeType)
    }
    UNION
    {
        ?place rdf:type :Restaurant ;
               :locatedIn ?city ;
               :name ?placeName ;
               :rating ?rating .
        BIND("Restaurant" AS ?placeType)
    }
}
ORDER BY ?placeType DESC(?rating)`
};

// =============================================================================
// TAB NAVIGATION
// =============================================================================

document.querySelectorAll('.tab-btn').forEach(btn => {
    btn.addEventListener('click', () => {
        // Remove active from all
        document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
        document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));
        
        // Add active to clicked
        btn.classList.add('active');
        const tabId = btn.dataset.tab;
        document.getElementById(tabId).classList.add('active');
        
        // Initialize graph when tab is shown
        if (tabId === 'graph') {
            initGraph();
        }
    });
});

// =============================================================================
// DATA LOADING
// =============================================================================

async function loadData() {
    const container = document.getElementById('cardsContainer');
    container.innerHTML = '<div class="loading">Loading data</div>';
    
    try {
        const [hotels, attractions, restaurants, cities] = await Promise.all([
            fetch('/api/hotels').then(r => r.json()),
            fetch('/api/attractions').then(r => r.json()),
            fetch('/api/restaurants').then(r => r.json()),
            fetch('/api/cities').then(r => r.json())
        ]);
        
        allData = { hotels, attractions, restaurants, cities };
        
        // Populate city filter
        const cityFilter = document.getElementById('cityFilter');
        const uniqueCities = [...new Set([...hotels, ...attractions, ...restaurants].map(p => p.city).filter(c => c))];
        uniqueCities.forEach(city => {
            cityFilter.innerHTML += `<option value="${city}">${city}</option>`;
        });
        
        renderCards();
    } catch (error) {
        container.innerHTML = `<div class="error-message">Error loading data: ${error.message}</div>`;
    }
}

function renderCards() {
    const container = document.getElementById('cardsContainer');
    const cityFilter = document.getElementById('cityFilter').value;
    const typeFilter = document.getElementById('typeFilter').value;
    const priceFilter = document.getElementById('priceFilter').value;
    const amenityFilter = document.getElementById('amenityFilter').value;
    
    let items = [];
    
    // Collect items based on type filter
    if (!typeFilter || typeFilter === 'hotels') {
        items.push(...allData.hotels.map(h => ({ ...h, type: 'hotel' })));
    }
    if (!typeFilter || typeFilter === 'attractions') {
        items.push(...allData.attractions.map(a => ({ ...a, type: 'attraction' })));
    }
    if (!typeFilter || typeFilter === 'restaurants') {
        items.push(...allData.restaurants.map(r => ({ ...r, type: 'restaurant' })));
    }
    
    // Apply filters
    if (cityFilter) {
        items = items.filter(i => i.city === cityFilter);
    }
    if (priceFilter) {
        items = items.filter(i => i.priceRange === priceFilter);
    }
    if (amenityFilter) {
        // Filter by amenity - only applies to hotels which have amenities
        items = items.filter(i => {
            if (!i.amenities || i.amenities.length === 0) return false;
            return i.amenities.some(a => a.toLowerCase().includes(amenityFilter.toLowerCase()));
        });
    }
    
    // Sort by rating
    items.sort((a, b) => (b.rating || 0) - (a.rating || 0));
    
    // Render cards
    if (items.length === 0) {
        container.innerHTML = '<div class="placeholder">No items match your filters</div>';
        return;
    }
    
    container.innerHTML = items.map(item => createCard(item)).join('');
}

function createCard(item) {
    const typeLabels = {
        hotel: 'Hotel',
        attraction: 'Attraction',
        restaurant: 'Restaurant'
    };
    
    const stars = item.starRating ? '⭐'.repeat(item.starRating) : '';
    const ratingDisplay = item.rating ? `<span class="meta-item"><span class="rating">★</span> ${item.rating.toFixed(1)}</span>` : '';
    const priceDisplay = item.priceRange ? `<span class="price-badge ${item.priceRange}">${item.priceRange}</span>` : '';
    const starsDisplay = stars ? `<span class="meta-item stars">${stars}</span>` : '';
    const amenityCount = item.amenities && item.amenities.length > 0 ? `<span class="meta-item">🏷️ ${item.amenities.length} amenities</span>` : '';
    
    return `
        <div class="card ${item.type}" onclick="showEntityDetails('${item.uri}')">
            <div class="card-header">
                <h3 class="card-title">${item.name}</h3>
                <span class="card-badge ${item.type}">${typeLabels[item.type]}</span>
            </div>
            ${item.city ? `<div class="card-city">📍 ${item.city}</div>` : ''}
            <p class="card-description">${item.description || 'No description available'}</p>
            <div class="card-meta">
                ${ratingDisplay}
                ${priceDisplay}
                ${starsDisplay}
                ${amenityCount}
            </div>
            <div class="view-details">🔍 Click for details</div>
        </div>
    `;
}


// Filter event listeners
document.getElementById('cityFilter').addEventListener('change', renderCards);
document.getElementById('typeFilter').addEventListener('change', renderCards);
document.getElementById('priceFilter').addEventListener('change', renderCards);
document.getElementById('amenityFilter').addEventListener('change', renderCards);

// =============================================================================
// GRAPH VISUALIZATION
// =============================================================================

let graphInitialized = false;

async function initGraph() {
    if (graphInitialized) return;
    
    const container = document.getElementById('graphContainer');
    container.innerHTML = '<div class="loading">Loading graph</div>';
    
    try {
        const response = await fetch('/api/graph');
        const data = await response.json();
        
        // Configure vis.js
        const nodes = new vis.DataSet(data.nodes.map(n => ({
            id: n.id,
            label: n.label,
            color: {
                background: n.color,
                border: n.color,
                highlight: { background: n.color, border: '#fff' }
            },
            font: { color: '#fff', size: 12 },
            shape: n.group === 'City' ? 'diamond' : 'dot',
            size: n.group === 'City' ? 25 : 15
        })));
        
        const edges = new vis.DataSet(data.edges.map(e => ({
            from: e.from,
            to: e.to,
            label: e.label,
            color: { color: e.color, highlight: '#fff' },
            dashes: e.dashes || false,
            font: { color: '#94a3b8', size: 10 },
            arrows: 'to'
        })));
        
        const options = {
            nodes: {
                borderWidth: 2,
                shadow: true
            },
            edges: {
                width: 1,
                shadow: true,
                smooth: { type: 'continuous' }
            },
            physics: {
                forceAtlas2Based: {
                    gravitationalConstant: -50,
                    centralGravity: 0.01,
                    springLength: 150,
                    springConstant: 0.08
                },
                solver: 'forceAtlas2Based',
                stabilization: { iterations: 100 }
            },
            interaction: {
                hover: true,
                tooltipDelay: 200
            }
        };
        
        container.innerHTML = '';
        new vis.Network(container, { nodes, edges }, options);
        graphInitialized = true;
        
    } catch (error) {
        container.innerHTML = `<div class="error-message">Error loading graph: ${error.message}</div>`;
    }
}

// =============================================================================
// SPARQL EXPLORER
// =============================================================================

document.getElementById('runQuery').addEventListener('click', runSparqlQuery);

document.getElementById('sampleQueries').addEventListener('change', (e) => {
    const queryId = e.target.value;
    if (queryId && sampleQueries[queryId]) {
        document.getElementById('sparqlQuery').value = sampleQueries[queryId];
    }
});

async function runSparqlQuery() {
    const query = document.getElementById('sparqlQuery').value;
    const resultsDiv = document.getElementById('queryResults');
    const countSpan = document.getElementById('resultCount');
    
    resultsDiv.innerHTML = '<div class="loading">Executing query</div>';
    countSpan.textContent = '';
    
    try {
        const response = await fetch('/api/sparql', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ query })
        });
        
        const data = await response.json();
        
        if (!data.success) {
            resultsDiv.innerHTML = `<div class="error-message">${data.error}</div>`;
            return;
        }
        
        if (data.results.length === 0) {
            resultsDiv.innerHTML = '<div class="placeholder">No results found</div>';
            countSpan.textContent = '(0 results)';
            return;
        }
        
        countSpan.textContent = `(${data.count} results)`;
        
        // Build table
        let html = '<table><thead><tr>';
        data.headers.forEach(h => {
            html += `<th>${h}</th>`;
        });
        html += '</tr></thead><tbody>';
        
        data.results.forEach(row => {
            html += '<tr>';
            data.headers.forEach(h => {
                let val = row[h] || '';
                // Clean up URIs
                if (val.includes('#')) {
                    val = val.split('#').pop();
                }
                // Truncate long values
                if (val.length > 50) {
                    val = val.substring(0, 47) + '...';
                }
                html += `<td>${val}</td>`;
            });
            html += '</tr>';
        });
        
        html += '</tbody></table>';
        resultsDiv.innerHTML = html;
        
    } catch (error) {
        resultsDiv.innerHTML = `<div class="error-message">Error: ${error.message}</div>`;
    }
}

// =============================================================================
// INITIALIZATION
// =============================================================================

document.addEventListener('DOMContentLoaded', () => {
    loadData();
    initModal();
    initWikidata();
    initAddEntity();
});

// =============================================================================
// ENTITY DETAIL MODAL
// =============================================================================

function initModal() {
    const modal = document.getElementById('entityModal');
    const closeBtn = modal.querySelector('.modal-close');
    
    closeBtn.addEventListener('click', () => {
        modal.classList.remove('show');
    });
    
    modal.addEventListener('click', (e) => {
        if (e.target === modal) {
            modal.classList.remove('show');
        }
    });
    
    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape') {
            modal.classList.remove('show');
        }
    });
}

async function showEntityDetails(entityId) {
    const modal = document.getElementById('entityModal');
    const body = document.getElementById('entityModalBody');
    
    body.innerHTML = '<div class="loading">Loading entity details</div>';
    modal.classList.add('show');
    
    try {
        const response = await fetch(`/api/entity/${entityId}`);
        const entity = await response.json();
        
        const typeColors = {
            'Hotel': '#3498db',
            'TouristAttraction': '#27ae60',
            'Restaurant': '#f39c12',
            'City': '#e74c3c'
        };
        
        let html = `
            <div class="entity-header">
                <h2>${entity.name}</h2>
                <span class="entity-type-badge" style="background: ${typeColors[entity.type]}20; color: ${typeColors[entity.type]}">${entity.type}</span>
            </div>
        `;
        
        if (entity.description) {
            html += `<p style="color: var(--text-muted); margin-bottom: 1rem;">${entity.description}</p>`;
        }
        
        html += '<div class="entity-properties">';
        
        if (entity.rating) {
            html += `<div class="property-row"><span class="property-name">Rating</span><span class="property-value">⭐ ${entity.rating.toFixed(1)}</span></div>`;
        }
        if (entity.starRating) {
            html += `<div class="property-row"><span class="property-name">Star Rating</span><span class="property-value">${'⭐'.repeat(entity.starRating)}</span></div>`;
        }
        if (entity.priceRange) {
            html += `<div class="property-row"><span class="property-name">Price Range</span><span class="property-value">${entity.priceRange}</span></div>`;
        }
        if (entity.city) {
            html += `<div class="property-row"><span class="property-name">Located In</span><span class="property-value">${entity.city}</span></div>`;
        }
        html += `<div class="property-row"><span class="property-name">URI</span><span class="property-value" style="font-family: monospace; font-size: 0.8rem;">${entity.fullUri}</span></div>`;
        
        html += '</div>';
        
        // Amenities
        if (entity.amenities && entity.amenities.length > 0) {
            html += '<div class="related-section"><h4>🏷️ Amenities</h4><div class="related-tags">';
            entity.amenities.forEach(a => {
                html += `<span class="related-tag">${a.name}</span>`;
            });
            html += '</div></div>';
        }
        
        // Nearby places
        if (entity.nearTo && entity.nearTo.length > 0) {
            html += '<div class="related-section"><h4>📍 Nearby</h4><div class="related-tags">';
            entity.nearTo.forEach(n => {
                html += `<span class="related-tag" onclick="showEntityDetails('${n.id}')">${n.name}</span>`;
            });
            html += '</div></div>';
        }
        
        // Links
        html += '<div class="entity-links">';
        if (entity.wikidataId) {
            html += `<a href="https://www.wikidata.org/wiki/${entity.wikidataId}" target="_blank" class="entity-link">🌐 Wikidata</a>`;
        }
        html += '</div>';
        
        body.innerHTML = html;
        
    } catch (error) {
        body.innerHTML = `<div class="error-message">Error loading entity: ${error.message}</div>`;
    }
}

// =============================================================================
// WIKIDATA FEDERATED QUERIES
// =============================================================================

function initWikidata() {
    document.querySelectorAll('.city-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            document.querySelectorAll('.city-btn').forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            fetchWikidataInfo(btn.dataset.city);
        });
    });
}

async function fetchWikidataInfo(cityName) {
    const resultDiv = document.getElementById('wikidataResult');
    resultDiv.innerHTML = '<div class="loading">Fetching data from Wikidata</div>';
    
    try {
        const response = await fetch(`/api/wikidata/${cityName}`);
        const data = await response.json();
        
        if (!data.success) {
            resultDiv.innerHTML = `<div class="error-message">${data.error}</div>`;
            return;
        }
        
        let html = '<div class="wikidata-card">';
        
        if (data.image) {
            html += `<img src="${data.image}" class="wikidata-image" alt="${data.label}">`;
        } else {
            html += '<div style="background: var(--bg-hover); border-radius: 0.5rem; display: flex; align-items: center; justify-content: center; min-height: 150px;">No image</div>';
        }
        
        html += '<div class="wikidata-info">';
        html += `<h4>${data.label || cityName}</h4>`;
        html += `<p>${data.description || 'No description available'}</p>`;
        
        html += '<div class="wikidata-stats">';
        if (data.population) {
            const pop = parseInt(data.population).toLocaleString();
            html += `<div class="wiki-stat"><div class="wiki-stat-value">${pop}</div><div class="wiki-stat-label">Population</div></div>`;
        }
        html += `<div class="wiki-stat"><div class="wiki-stat-value">${data.wikidataId}</div><div class="wiki-stat-label">Wikidata ID</div></div>`;
        html += '</div>';
        
        html += `<div style="margin-top: 1rem;"><a href="${data.wikidataUrl}" target="_blank" class="entity-link">🔗 View on Wikidata</a></div>`;
        
        html += '</div></div>';
        
        // Show the SPARQL query used
        html += `
            <div style="margin-top: 1.5rem; padding: 1rem; background: var(--bg-card); border-radius: 0.5rem;">
                <h4 style="margin-bottom: 0.5rem;">📝 Federated SPARQL Query Used</h4>
                <pre style="font-size: 0.75rem; color: var(--text-muted); overflow-x: auto;">SELECT ?label ?description ?population ?image
WHERE {
    wd:${data.wikidataId} rdfs:label ?label .
    FILTER(LANG(?label) = "en")
    OPTIONAL { wd:${data.wikidataId} schema:description ?description . }
    OPTIONAL { wd:${data.wikidataId} wdt:P1082 ?population . }
    OPTIONAL { wd:${data.wikidataId} wdt:P18 ?image . }
}</pre>
            </div>
        `;
        
        resultDiv.innerHTML = html;
        
    } catch (error) {
        resultDiv.innerHTML = `<div class="error-message">Error: ${error.message}</div>`;
    }
}

// =============================================================================
// ADD ENTITY FORM
// =============================================================================

function initAddEntity() {
    const form = document.getElementById('addEntityForm');
    const typeSelect = document.getElementById('entityType');
    const starRatingGroup = document.getElementById('starRatingGroup');
    
    // Show/hide star rating based on type
    typeSelect.addEventListener('change', () => {
        starRatingGroup.style.display = typeSelect.value === 'Hotel' ? 'block' : 'none';
    });
    
    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        const resultDiv = document.getElementById('addEntityResult');
        resultDiv.innerHTML = '<div class="loading">Adding entity to knowledge graph</div>';
        
        const entityData = {
            type: document.getElementById('entityType').value,
            id: document.getElementById('entityId').value,
            name: document.getElementById('entityName').value,
            description: document.getElementById('entityDescription').value,
            rating: document.getElementById('entityRating').value,
            priceRange: document.getElementById('entityPrice').value,
            city: document.getElementById('entityCity').value,
            starRating: document.getElementById('entityStarRating').value
        };
        
        try {
            const response = await fetch('/api/entity', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(entityData)
            });
            
            const data = await response.json();
            
            if (data.success) {
                resultDiv.innerHTML = `
                    <div class="success-message">
                        ✅ ${data.message}<br>
                        <small>URI: ${data.uri}</small><br>
                        <small>Total triples: ${data.tripleCount}</small>
                    </div>
                `;
                form.reset();
                // Reload data to show new entity
                loadData();
            } else {
                resultDiv.innerHTML = `<div class="error-message">❌ ${data.error}</div>`;
            }
            
        } catch (error) {
            resultDiv.innerHTML = `<div class="error-message">Error: ${error.message}</div>`;
        }
    });
}
