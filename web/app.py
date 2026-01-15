"""
E-Tourism Knowledge Graph Web Application
==========================================
Flask web app for visualizing and interacting with the KG.

Features:
- Dashboard with cities, hotels, attractions, restaurants
- Interactive graph visualization
- SPARQL query playground
- Entity detail view
- RDF entity upload
- Federated Wikidata queries
"""

from flask import Flask, render_template, jsonify, request
from rdflib import Graph, Namespace, Literal, URIRef
from rdflib.namespace import RDF, RDFS, XSD
from pathlib import Path
import re

# =============================================================================
# CONFIGURATION
# =============================================================================

app = Flask(__name__, template_folder='templates', static_folder='static')

ETOURISM = Namespace("http://example.org/etourism#")
PROJECT_ROOT = Path(__file__).parent.parent
KG_PATH = PROJECT_ROOT / "data" / "etourism_kg.ttl"

# Load graph once at startup
print(f"Loading KG from: {KG_PATH}")
kg = Graph()
kg.parse(str(KG_PATH), format="turtle")
kg.bind("etourism", ETOURISM)
print(f"Graph contains {len(kg)} triples")

# Wikidata mappings for Algerian cities (verified IDs)
WIKIDATA_CITIES = {
    "Algiers": "Q3561",       # Capital city
    "Oran": "Q231331",        # Second largest city
    "Constantine": "Q187346",# Third largest city
    "Annaba": "Q213944",      # Fourth largest city  
    "Tlemcen": "Q233632",     # Historic city
    "Ghardaia": "Q17601"      # M'zab Valley city
}


# =============================================================================
# HELPER FUNCTIONS  
# =============================================================================

def get_entity_details(entity_type):
    """Get all entities of a given type with their properties."""
    results = []
    type_uri = ETOURISM[entity_type]
    
    for entity in kg.subjects(RDF.type, type_uri):
        item = {
            "uri": str(entity).split("#")[-1],
            "name": "",
            "description": "",
            "rating": None,
            "priceRange": "",
            "city": "",
            "starRating": None,
            "type": entity_type,
            "amenities": []
        }
        
        for name in kg.objects(entity, ETOURISM.name):
            item["name"] = str(name)
            break
        for desc in kg.objects(entity, ETOURISM.description):
            item["description"] = str(desc)
            break
        for rating in kg.objects(entity, ETOURISM.rating):
            try:
                item["rating"] = float(str(rating))
            except:
                pass
            break
        for price in kg.objects(entity, ETOURISM.priceRange):
            item["priceRange"] = str(price)
            break
        for city_uri in kg.objects(entity, ETOURISM.locatedIn):
            for city_name in kg.objects(city_uri, ETOURISM.name):
                item["city"] = str(city_name)
                break
            break
        for stars in kg.objects(entity, ETOURISM.starRating):
            try:
                item["starRating"] = int(str(stars))
            except:
                pass
            break
        
        # Get amenities
        for amenity_uri in kg.objects(entity, ETOURISM.hasAmenity):
            amenity_id = str(amenity_uri).split("#")[-1]
            item["amenities"].append(amenity_id)
        
        results.append(item)
    
    results.sort(key=lambda x: x["rating"] or 0, reverse=True)
    return results


def get_single_entity(entity_id):
    """Get detailed information for a single entity."""
    entity_uri = ETOURISM[entity_id]
    
    result = {
        "uri": entity_id,
        "fullUri": str(entity_uri),
        "name": "",
        "description": "",
        "rating": None,
        "priceRange": "",
        "city": "",
        "cityUri": "",
        "starRating": None,
        "type": "",
        "amenities": [],
        "nearTo": [],
        "wikidataId": None,
        "allProperties": []
    }
    
    # Get type
    for t in kg.objects(entity_uri, RDF.type):
        type_str = str(t).split("#")[-1]
        if type_str in ["Hotel", "Restaurant", "TouristAttraction", "City"]:
            result["type"] = type_str
            break
    
    # Get all properties
    for pred, obj in kg.predicate_objects(entity_uri):
        pred_name = str(pred).split("#")[-1]
        obj_value = str(obj).split("#")[-1] if "#" in str(obj) else str(obj)
        result["allProperties"].append({"predicate": pred_name, "object": obj_value})
        
        if pred == ETOURISM.name:
            result["name"] = str(obj)
        elif pred == ETOURISM.description:
            result["description"] = str(obj)
        elif pred == ETOURISM.rating:
            try:
                result["rating"] = float(str(obj))
            except:
                pass
        elif pred == ETOURISM.priceRange:
            result["priceRange"] = str(obj)
        elif pred == ETOURISM.starRating:
            try:
                result["starRating"] = int(str(obj))
            except:
                pass
        elif pred == ETOURISM.locatedIn:
            result["cityUri"] = str(obj).split("#")[-1]
            for city_name in kg.objects(obj, ETOURISM.name):
                result["city"] = str(city_name)
                break
        elif pred == ETOURISM.hasAmenity:
            amenity_id = str(obj).split("#")[-1]
            for amenity_name in kg.objects(obj, ETOURISM.amenityName):
                result["amenities"].append({"id": amenity_id, "name": str(amenity_name)})
                break
        elif pred == ETOURISM.nearTo:
            near_id = str(obj).split("#")[-1]
            for near_name in kg.objects(obj, ETOURISM.name):
                result["nearTo"].append({"id": near_id, "name": str(near_name)})
                break
    
    # Get Wikidata ID for cities
    if result["type"] == "City" and result["name"] in WIKIDATA_CITIES:
        result["wikidataId"] = WIKIDATA_CITIES[result["name"]]
    elif result["city"] in WIKIDATA_CITIES:
        result["wikidataId"] = WIKIDATA_CITIES[result["city"]]
    
    return result


def get_graph_data():
    """Get nodes and edges for graph visualization."""
    nodes = []
    edges = []
    node_ids = set()
    
    type_colors = {
        "City": "#e74c3c",
        "Hotel": "#3498db",
        "TouristAttraction": "#27ae60",
        "Restaurant": "#f39c12"
    }
    
    for entity_type, color in type_colors.items():
        type_uri = ETOURISM[entity_type]
        for entity in kg.subjects(RDF.type, type_uri):
            entity_id = str(entity).split("#")[-1]
            if entity_id in node_ids:
                continue
            
            name = ""
            for n in kg.objects(entity, ETOURISM.name):
                name = str(n)
                break
            
            if name:
                nodes.append({
                    "id": entity_id,
                    "label": name,
                    "group": entity_type,
                    "color": color
                })
                node_ids.add(entity_id)
    
    for subj, obj in kg.subject_objects(ETOURISM.locatedIn):
        subj_id = str(subj).split("#")[-1]
        obj_id = str(obj).split("#")[-1]
        if subj_id in node_ids and obj_id in node_ids:
            edges.append({
                "from": subj_id,
                "to": obj_id,
                "label": "locatedIn",
                "color": "#7f8c8d"
            })
    
    for subj, obj in kg.subject_objects(ETOURISM.nearTo):
        subj_id = str(subj).split("#")[-1]
        obj_id = str(obj).split("#")[-1]
        if subj_id in node_ids and obj_id in node_ids:
            edges.append({
                "from": subj_id,
                "to": obj_id,
                "label": "nearTo",
                "color": "#9b59b6",
                "dashes": True
            })
    
    return {"nodes": nodes, "edges": edges}


def get_statistics():
    """Get KG statistics."""
    return {
        "total_triples": len(kg),
        "cities": len(list(kg.subjects(RDF.type, ETOURISM.City))),
        "hotels": len(list(kg.subjects(RDF.type, ETOURISM.Hotel))),
        "attractions": len(list(kg.subjects(RDF.type, ETOURISM.TouristAttraction))),
        "restaurants": len(list(kg.subjects(RDF.type, ETOURISM.Restaurant)))
    }


def save_graph():
    """Save the graph to file."""
    kg.serialize(destination=str(KG_PATH), format="turtle")


def get_entity_triples(entity_id):
    """Get all RDF triples for an entity in a format suitable for the entity browser."""
    entity_uri = ETOURISM[entity_id]
    
    # Check if entity exists
    if not any(kg.predicate_objects(entity_uri)):
        return None
    
    result = {
        "uri": entity_id,
        "fullUri": str(entity_uri),
        "outgoing": [],  # Triples where this entity is the subject
        "incoming": [],  # Triples where this entity is the object
        "label": entity_id,  # Display name
        "type": None
    }
    
    # Get outgoing triples (subject -> predicate -> object)
    for pred, obj in kg.predicate_objects(entity_uri):
        pred_local = str(pred).split("#")[-1] if "#" in str(pred) else str(pred).split("/")[-1]
        
        # Check if object is a URI (resource) or a literal
        if isinstance(obj, URIRef):
            obj_local = str(obj).split("#")[-1] if "#" in str(obj) else str(obj).split("/")[-1]
            obj_full = str(obj)
            is_etourism = "etourism#" in str(obj)
            
            result["outgoing"].append({
                "predicate": pred_local,
                "predicateFull": str(pred),
                "object": obj_local,
                "objectFull": obj_full,
                "isLink": is_etourism,  # Only link to our entities
                "isLiteral": False
            })
            
            # Set type and label
            if pred == RDF.type and is_etourism:
                result["type"] = obj_local
            if pred == ETOURISM.name:
                result["label"] = str(obj)
        else:
            # Literal value
            result["outgoing"].append({
                "predicate": pred_local,
                "predicateFull": str(pred),
                "object": str(obj),
                "objectFull": str(obj),
                "isLink": False,
                "isLiteral": True,
                "datatype": str(obj.datatype).split("#")[-1] if hasattr(obj, 'datatype') and obj.datatype else "string"
            })
            
            if pred == ETOURISM.name:
                result["label"] = str(obj)
    
    # Get incoming triples (other entities that reference this one)
    for subj, pred in kg.subject_predicates(entity_uri):
        if isinstance(subj, URIRef):
            subj_local = str(subj).split("#")[-1] if "#" in str(subj) else str(subj).split("/")[-1]
            pred_local = str(pred).split("#")[-1] if "#" in str(pred) else str(pred).split("/")[-1]
            is_etourism = "etourism#" in str(subj)
            
            # Get the subject's name if it's in our ontology
            subj_name = subj_local
            for name in kg.objects(subj, ETOURISM.name):
                subj_name = str(name)
                break
            
            result["incoming"].append({
                "subject": subj_local,
                "subjectFull": str(subj),
                "subjectName": subj_name,
                "predicate": pred_local,
                "predicateFull": str(pred),
                "isLink": is_etourism
            })
    
    return result


def get_all_entities():
    """Get list of all entities for the search/browse feature."""
    entities = []
    
    entity_types = ["City", "Hotel", "TouristAttraction", "Restaurant", "Amenity"]
    
    for entity_type in entity_types:
        type_uri = ETOURISM[entity_type]
        for entity in kg.subjects(RDF.type, type_uri):
            entity_id = str(entity).split("#")[-1]
            name = entity_id
            for n in kg.objects(entity, ETOURISM.name):
                name = str(n)
                break
            if not name:
                for n in kg.objects(entity, ETOURISM.amenityName):
                    name = str(n)
                    break
            entities.append({
                "uri": entity_id,
                "fullUri": str(entity),
                "name": name,
                "type": entity_type
            })
    
    entities.sort(key=lambda x: x["name"])
    return entities


# =============================================================================
# ROUTES
# =============================================================================

@app.route('/')
def index():
    """Main dashboard page."""
    stats = get_statistics()
    return render_template('index.html', stats=stats)



@app.route('/api/cities')
def api_cities():
    return jsonify(get_entity_details("City"))


@app.route('/api/hotels')
def api_hotels():
    return jsonify(get_entity_details("Hotel"))


@app.route('/api/attractions')
def api_attractions():
    return jsonify(get_entity_details("TouristAttraction"))


@app.route('/api/restaurants')
def api_restaurants():
    return jsonify(get_entity_details("Restaurant"))


@app.route('/api/graph')
def api_graph():
    return jsonify(get_graph_data())


@app.route('/api/entity/<entity_id>')
def api_entity(entity_id):
    """Get detailed info for a single entity."""
    return jsonify(get_single_entity(entity_id))


@app.route('/api/sparql', methods=['POST'])
def api_sparql():
    """Execute a SPARQL query."""
    try:
        query = request.json.get('query', '')
        results = []
        
        qres = kg.query(query)
        headers = [str(v) for v in qres.vars] if qres.vars else []
        
        for row in qres:
            row_data = {}
            for i, h in enumerate(headers):
                val = row[i]
                row_data[h] = str(val) if val is not None else None
            results.append(row_data)
        
        return jsonify({
            "success": True,
            "headers": headers,
            "results": results,
            "count": len(results)
        })
            
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({"success": False, "error": str(e)}), 400


@app.route('/api/wikidata/<city_name>')
def api_wikidata(city_name):
    """Get Wikidata info for a city using federated query."""
    try:
        from SPARQLWrapper import SPARQLWrapper, JSON
        
        if city_name not in WIKIDATA_CITIES:
            return jsonify({"success": False, "error": f"Unknown city: {city_name}"}), 404
        
        wikidata_id = WIKIDATA_CITIES[city_name]
        
        sparql = SPARQLWrapper("https://query.wikidata.org/sparql")
        sparql.setQuery(f"""
            SELECT ?label ?description ?population ?image ?coordinates WHERE {{
                wd:{wikidata_id} rdfs:label ?label .
                FILTER(LANG(?label) = "en")
                
                OPTIONAL {{ wd:{wikidata_id} schema:description ?description . FILTER(LANG(?description) = "en") }}
                OPTIONAL {{ wd:{wikidata_id} wdt:P1082 ?population . }}
                OPTIONAL {{ wd:{wikidata_id} wdt:P18 ?image . }}
                OPTIONAL {{ wd:{wikidata_id} wdt:P625 ?coordinates . }}
            }}
            LIMIT 1
        """)
        sparql.setReturnFormat(JSON)
        sparql.addCustomHttpHeader("User-Agent", "ETourismKGExplorer/1.0")
        
        results = sparql.query().convert()
        
        if results["results"]["bindings"]:
            binding = results["results"]["bindings"][0]
            return jsonify({
                "success": True,
                "wikidataId": wikidata_id,
                "wikidataUrl": f"https://www.wikidata.org/wiki/{wikidata_id}",
                "label": binding.get("label", {}).get("value", ""),
                "description": binding.get("description", {}).get("value", ""),
                "population": binding.get("population", {}).get("value", ""),
                "image": binding.get("image", {}).get("value", ""),
                "coordinates": binding.get("coordinates", {}).get("value", "")
            })
        else:
            return jsonify({"success": True, "wikidataId": wikidata_id, "message": "No data found"})
            
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({"success": False, "error": str(e)}), 500


@app.route('/api/entity', methods=['POST'])
def api_add_entity():
    """Add a new entity to the knowledge graph."""
    try:
        data = request.json
        
        # Validate required fields
        required = ['type', 'name', 'id']
        for field in required:
            if not data.get(field):
                return jsonify({"success": False, "error": f"Missing required field: {field}"}), 400
        
        entity_type = data['type']
        entity_id = re.sub(r'[^a-zA-Z0-9]', '', data['id'])  # Sanitize ID
        
        if entity_type not in ['Hotel', 'Restaurant', 'TouristAttraction']:
            return jsonify({"success": False, "error": "Invalid entity type"}), 400
        
        entity_uri = ETOURISM[entity_id]
        
        # Check if entity already exists
        if (entity_uri, RDF.type, None) in kg:
            return jsonify({"success": False, "error": "Entity with this ID already exists"}), 400
        
        # Add type
        kg.add((entity_uri, RDF.type, ETOURISM[entity_type]))
        
        # Add name
        kg.add((entity_uri, ETOURISM.name, Literal(data['name'], datatype=XSD.string)))
        
        # Add optional fields
        if data.get('description'):
            kg.add((entity_uri, ETOURISM.description, Literal(data['description'], datatype=XSD.string)))
        
        if data.get('rating'):
            try:
                kg.add((entity_uri, ETOURISM.rating, Literal(float(data['rating']), datatype=XSD.float)))
            except:
                pass
        
        if data.get('priceRange'):
            kg.add((entity_uri, ETOURISM.priceRange, Literal(data['priceRange'], datatype=XSD.string)))
        
        if data.get('city'):
            city_uri = ETOURISM[data['city']]
            kg.add((entity_uri, ETOURISM.locatedIn, city_uri))
        
        if entity_type == 'Hotel' and data.get('starRating'):
            try:
                kg.add((entity_uri, ETOURISM.starRating, Literal(int(data['starRating']), datatype=XSD.integer)))
            except:
                pass
        
        # Save to file
        save_graph()
        
        return jsonify({
            "success": True,
            "message": f"Entity '{data['name']}' added successfully",
            "uri": str(entity_uri),
            "tripleCount": len(kg)
        })
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({"success": False, "error": str(e)}), 500


@app.route('/api/stats')
def api_stats():
    return jsonify(get_statistics())


@app.route('/api/search')
def api_search():
    """Get all entities for the search/browse feature."""
    return jsonify(get_all_entities())


@app.route('/api/resource/<entity_id>')
def api_resource(entity_id):
    """Get all triples for an entity (for the entity browser)."""
    result = get_entity_triples(entity_id)
    if result is None:
        return jsonify({"error": "Entity not found"}), 404
    return jsonify(result)


@app.route('/resource/<entity_id>')
def resource_page(entity_id):
    """Entity browser page - shows all triples for an entity with clickable URIs."""
    entity = get_entity_triples(entity_id)
    if entity is None:
        return render_template('404.html', entity_id=entity_id), 404
    stats = get_statistics()
    return render_template('resource.html', entity=entity, stats=stats)


@app.route('/browse')
def browse_page():
    """Browse all entities in the Knowledge Graph."""
    entities = get_all_entities()
    stats = get_statistics()
    return render_template('browse.html', entities=entities, stats=stats)


# =============================================================================
# MAIN
# =============================================================================

if __name__ == '__main__':
    print("\nStarting web server...")
    print("Open http://127.0.0.1:5000 in your browser")
    print("Browse entities at http://127.0.0.1:5000/browse")
    app.run(debug=True, host='127.0.0.1', port=5000)
