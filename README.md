# TP2 — E-Tourism Knowledge Graph

A complete Knowledge Graph pipeline for e-Tourism in Algeria, with ontology design, RDF graph construction, advanced SPARQL querying, and a web-based exploration interface.

## 🌟 Features

- **Ontology Design (T-Box)**: Complete class hierarchy with Places, Hotels, Attractions, Restaurants
- **Knowledge Graph (A-Box)**: 332+ RDF triples covering Algerian tourism destinations
- **SPARQL Queries**: 7 advanced queries with FILTER, GROUP BY, HAVING, UNION
- **Web Interface**: Modern dark-themed dashboard with interactive visualizations
- **Graph Visualization**: Interactive network graph using vis.js
- **Entity Browser**: Linked Data browser with clickable URIs
- **Wikidata Integration**: Federated SPARQL queries to enrich data
- **RDF Upload**: Add new entities via web form

## 📁 Project Structure

```
kg_tp2_etourisme/
├── ontology/
│   └── etourism_ontology.ttl    # T-Box: Class hierarchy & properties
├── data/
│   └── etourism_kg.ttl          # A-Box: Entity instances (generated)
├── queries/
│   └── sparql_queries.rq        # 7 Advanced SPARQL queries
├── src/
│   ├── kg_pipeline.py           # Main KG construction pipeline
│   └── sparql_executor.py       # CLI query execution script
├── web/
│   ├── app.py                   # Flask application
│   ├── templates/
│   │   ├── index.html           # Main dashboard
│   │   ├── browse.html          # Entity browser
│   │   ├── resource.html        # Entity detail (RDF triples)
│   │   └── 404.html             # Error page
│   └── static/
│       ├── style.css            # Styling
│       └── script.js            # Frontend logic
├── report/
│   ├── main.tex                 # LaTeX report for Overleaf
│   └── images/                  # Screenshots for report
├── requirements.txt
└── README.md
```

## 🚀 Quick Start

### 1. Setup Environment

```bash
# Create virtual environment
python -m venv venv

# Activate (Windows)
.\venv\Scripts\activate

# Activate (Linux/Mac)
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Generate Knowledge Graph

```bash
python src/kg_pipeline.py
```

### 3. Run Web Application

```bash
python web/app.py
```

Open http://127.0.0.1:5000 in your browser.

## 🖥️ Web Interface Features

### Dashboard
- View all Hotels, Attractions, Restaurants
- Filter by City, Type, Price Range, Amenities
- Click cards to see entity details

### Graph View
- Interactive network visualization
- Nodes: Cities (red diamonds), Hotels (blue), Attractions (green), Restaurants (orange)
- Edges: Relationships (locatedIn, nearTo)

### SPARQL Explorer
- Execute custom SPARQL queries
- 7 pre-built sample queries
- Results displayed in formatted tables

### Entity Browser (`/browse`)
- Browse all entities grouped by type
- Search functionality
- Click to view RDF triples

### Entity Detail (`/resource/<entity_id>`)
- View all RDF triples for an entity
- Clickable URIs for navigation (Linked Data pattern)
- Shows incoming and outgoing relationships

### Wikidata Integration
- Federated SPARQL queries to Wikidata
- Fetch live population, images, descriptions
- 6 Algerian cities mapped to Wikidata IDs

### Add Entity
- Web form to add new Hotels, Attractions, Restaurants
- Saves directly to the knowledge graph

## 📊 Knowledge Graph Statistics

| Metric | Count |
|--------|-------|
| Total RDF Triples | 332+ |
| Cities | 6 |
| Hotels | 11 |
| Tourist Attractions | 8 |
| Restaurants | 7 |
| Amenity Types | 7 |

## 🔍 SPARQL Queries

| Query | Features | Description |
|-------|----------|-------------|
| Q1 | FILTER | Hotels with rating > 4.0 |
| Q2 | GROUP BY, COUNT | Count places per city |
| Q3 | AVG, UNION | Average rating by type |
| Q4 | ORDER BY, LIMIT | Top-rated attractions |
| Q5 | FILTER, REGEX | Budget-friendly places |
| Q6 | HAVING, COUNT | Luxury hotels with 3+ amenities |
| Q7 | UNION | All places in Algiers |

## 🏛️ Ontology Classes

```
Place (base class)
├── City
├── Accommodation
│   └── Hotel (with starRating)
├── TouristAttraction
└── Restaurant

Amenity
├── WiFi, Pool, Spa, Parking
├── Restaurant_Amenity, Gym
├── AirConditioning, BeachAccess
```

## 🌐 Wikidata Mappings

| City | Wikidata ID |
|------|-------------|
| Algiers | Q3561 |
| Oran | Q231331 |
| Constantine | Q187346 |
| Annaba | Q213944 |
| Tlemcen | Q233632 |
| Ghardaia | Q17601 |

## 📝 LaTeX Report

A complete LaTeX report is available in `report/main.tex` for use with Overleaf:

```bash
cd report
# Upload main.tex and images/ folder to Overleaf
```

## 🔧 Apache Jena Fuseki (Optional)

### Start Fuseki Server

```bash
cd apache-jena-fuseki-5.6.0

# Windows
.\fuseki-server.bat --update --file=..\data\etourism_kg.ttl /etourism

# Linux/Mac
./fuseki-server --update --file=../data/etourism_kg.ttl /etourism
```

Access Fuseki UI at http://localhost:3030

## ✅ Validation

```bash
# Verify ontology
python -c "from rdflib import Graph; g = Graph(); g.parse('ontology/etourism_ontology.ttl'); print(f'Ontology: {len(g)} triples')"

# Verify KG
python -c "from rdflib import Graph; g = Graph(); g.parse('data/etourism_kg.ttl'); print(f'KG: {len(g)} triples')"
```

## 📚 Technologies

- **Python 3.x** - Core language
- **RDFLib** - RDF graph management
- **Flask** - Web framework
- **SPARQLWrapper** - Remote SPARQL queries
- **vis.js** - Graph visualization
- **Apache Jena Fuseki** - SPARQL endpoint (optional)

## 📄 License

Academic use - TP2 Knowledge Graph & Web Semantics
