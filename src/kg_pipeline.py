"""
E-Tourism Knowledge Graph Pipeline
===================================
TP2 - Knowledge Graph Engineering

This module implements a complete KG pipeline:
1. Load ontology (T-Box)
2. Instantiate entities (A-Box)
3. Build RDF graph programmatically
4. Serialize to Turtle format
5. Optionally publish to Fuseki endpoint
"""

import os
from pathlib import Path
from rdflib import Graph, Namespace, Literal, URIRef
from rdflib.namespace import RDF, RDFS, OWL, XSD

# =============================================================================
# CONFIGURATION
# =============================================================================

# Namespace for our e-tourism ontology
ETOURISM = Namespace("http://example.org/etourism#")

# Project paths
PROJECT_ROOT = Path(__file__).parent.parent
ONTOLOGY_PATH = PROJECT_ROOT / "ontology" / "etourism_ontology.ttl"
OUTPUT_PATH = PROJECT_ROOT / "data" / "etourism_kg.ttl"

# Fuseki configuration (when available)
FUSEKI_ENDPOINT = "http://localhost:3030/etourism/data"


# =============================================================================
# PIPELINE FUNCTIONS
# =============================================================================

def load_ontology(graph: Graph) -> Graph:
    """
    Load the T-Box ontology into the graph.
    
    Args:
        graph: RDFLib Graph object
        
    Returns:
        Graph with ontology loaded
    """
    print(f"[1/5] Loading ontology from: {ONTOLOGY_PATH}")
    graph.parse(ONTOLOGY_PATH, format="turtle")
    print(f"      Loaded {len(graph)} triples from ontology")
    return graph


def create_cities(graph: Graph) -> dict:
    """
    Create city instances (A-Box).
    
    Returns:
        Dictionary mapping city names to their URIs
    """
    print("[2/5] Creating city instances...")
    
    cities_data = [
        {
            "id": "Algiers",
            "name": "Algiers",
            "description": "Capital city of Algeria, located on the Mediterranean coast. Known for its white buildings and rich history.",
            "rating": 4.5
        },
        {
            "id": "Oran",
            "name": "Oran",
            "description": "Second largest city in Algeria, famous for Rai music and Spanish colonial architecture.",
            "rating": 4.3
        },
        {
            "id": "Constantine",
            "name": "Constantine",
            "description": "City of bridges, built on a dramatic gorge. One of the oldest cities in the world.",
            "rating": 4.4
        },
        {
            "id": "Annaba",
            "name": "Annaba",
            "description": "Coastal city in northeastern Algeria, known for beautiful beaches and Roman ruins of Hippo Regius.",
            "rating": 4.2
        },
        {
            "id": "Tlemcen",
            "name": "Tlemcen",
            "description": "Historic city in northwestern Algeria, center of Islamic art and architecture with stunning mosques.",
            "rating": 4.4
        },
        {
            "id": "Ghardaia",
            "name": "Ghardaia",
            "description": "UNESCO World Heritage oasis city in the M'Zab Valley, known for unique Mozabite architecture.",
            "rating": 4.6
        }
    ]
    
    cities = {}
    for city in cities_data:
        uri = ETOURISM[city["id"]]
        cities[city["id"]] = uri
        graph.add((uri, RDF.type, ETOURISM.City))
        graph.add((uri, ETOURISM.name, Literal(city["name"], datatype=XSD.string)))
        graph.add((uri, ETOURISM.description, Literal(city["description"], datatype=XSD.string)))
        graph.add((uri, ETOURISM.rating, Literal(city["rating"], datatype=XSD.float)))
    
    print(f"      Created {len(cities)} cities")
    return cities


def create_hotels(graph: Graph, cities: dict) -> list:
    """
    Create hotel instances with amenities.
    
    Args:
        graph: RDFLib Graph object
        cities: Dictionary of city URIs
        
    Returns:
        List of hotel URIs
    """
    print("[3/5] Creating hotel instances...")
    
    hotels_data = [
        {
            "id": "HotelElDjazair",
            "name": "Hotel El Djazair",
            "description": "Historic 5-star luxury hotel in the heart of Algiers, formerly known as Hotel St. George.",
            "city": "Algiers",
            "rating": 4.7,
            "starRating": 5,
            "priceRange": "Luxury",
            "amenities": ["WiFi", "Pool", "Spa", "Restaurant_Amenity", "Parking"]
        },
        {
            "id": "SofitelAlgiers",
            "name": "Sofitel Algiers Hamma Garden",
            "description": "Modern luxury hotel with stunning bay views and international standards.",
            "city": "Algiers",
            "rating": 4.6,
            "starRating": 5,
            "priceRange": "Luxury",
            "amenities": ["WiFi", "Pool", "Spa", "Restaurant_Amenity", "AirConditioning"]
        },
        {
            "id": "HotelRoyalOran",
            "name": "Hotel Royal Oran",
            "description": "Elegant hotel in Oran city center with panoramic sea views.",
            "city": "Oran",
            "rating": 4.2,
            "starRating": 4,
            "priceRange": "Mid-Range",
            "amenities": ["WiFi", "Restaurant_Amenity", "Parking", "AirConditioning"]
        },
        {
            "id": "SheratonOran",
            "name": "Sheraton Oran",
            "description": "International chain hotel with beach access and modern amenities.",
            "city": "Oran",
            "rating": 4.5,
            "starRating": 5,
            "priceRange": "Luxury",
            "amenities": ["WiFi", "Pool", "BeachAccess", "Spa", "Restaurant_Amenity"]
        },
        {
            "id": "MarriottConstantine",
            "name": "Marriott Constantine",
            "description": "Premium hotel overlooking the famous bridges of Constantine.",
            "city": "Constantine",
            "rating": 4.3,
            "starRating": 4,
            "priceRange": "Mid-Range",
            "amenities": ["WiFi", "Restaurant_Amenity", "Parking", "AirConditioning"]
        },
        {
            "id": "HotelSeybouse",
            "name": "Hotel Seybouse International",
            "description": "Modern 4-star hotel in Annaba with Mediterranean views and business facilities.",
            "city": "Annaba",
            "rating": 4.1,
            "starRating": 4,
            "priceRange": "Mid-Range",
            "amenities": ["WiFi", "Pool", "Restaurant_Amenity", "Parking", "AirConditioning"]
        },
        {
            "id": "HotelSabri",
            "name": "Hotel Sabri",
            "description": "Beachfront resort in Annaba offering direct beach access and water sports.",
            "city": "Annaba",
            "rating": 4.0,
            "starRating": 3,
            "priceRange": "Budget",
            "amenities": ["WiFi", "BeachAccess", "Restaurant_Amenity", "Parking"]
        },
        {
            "id": "HotelLesZianides",
            "name": "Hotel Les Zianides",
            "description": "Charming hotel in Tlemcen old town, near historic mosques and souks.",
            "city": "Tlemcen",
            "rating": 4.2,
            "starRating": 3,
            "priceRange": "Budget",
            "amenities": ["WiFi", "Restaurant_Amenity", "Parking"]
        },
        {
            "id": "HotelRenaissance",
            "name": "Hotel Renaissance Tlemcen",
            "description": "Luxury hotel with traditional Andalusian architecture and modern amenities.",
            "city": "Tlemcen",
            "rating": 4.5,
            "starRating": 5,
            "priceRange": "Luxury",
            "amenities": ["WiFi", "Pool", "Spa", "Restaurant_Amenity", "AirConditioning"]
        },
        {
            "id": "HotelMZab",
            "name": "Hotel M'Zab",
            "description": "Traditional guesthouse in Ghardaia with authentic Mozabite hospitality.",
            "city": "Ghardaia",
            "rating": 4.3,
            "starRating": 3,
            "priceRange": "Budget",
            "amenities": ["WiFi", "Restaurant_Amenity", "AirConditioning"]
        }
    ]
    
    hotel_uris = []
    for hotel in hotels_data:
        uri = ETOURISM[hotel["id"]]
        hotel_uris.append(uri)
        
        graph.add((uri, RDF.type, ETOURISM.Hotel))
        graph.add((uri, ETOURISM.name, Literal(hotel["name"], datatype=XSD.string)))
        graph.add((uri, ETOURISM.description, Literal(hotel["description"], datatype=XSD.string)))
        graph.add((uri, ETOURISM.rating, Literal(hotel["rating"], datatype=XSD.float)))
        graph.add((uri, ETOURISM.starRating, Literal(hotel["starRating"], datatype=XSD.integer)))
        graph.add((uri, ETOURISM.priceRange, Literal(hotel["priceRange"], datatype=XSD.string)))
        graph.add((uri, ETOURISM.locatedIn, cities[hotel["city"]]))
        
        # Add amenities
        for amenity in hotel["amenities"]:
            graph.add((uri, ETOURISM.hasAmenity, ETOURISM[amenity]))
    
    print(f"      Created {len(hotel_uris)} hotels")
    return hotel_uris


def create_attractions(graph: Graph, cities: dict) -> list:
    """
    Create tourist attraction instances.
    
    Args:
        graph: RDFLib Graph object
        cities: Dictionary of city URIs
        
    Returns:
        List of attraction URIs
    """
    print("[4/5] Creating tourist attraction instances...")
    
    attractions_data = [
        {
            "id": "Casbah",
            "name": "Casbah of Algiers",
            "description": "UNESCO World Heritage Site. Historic citadel with Ottoman palaces and winding streets.",
            "city": "Algiers",
            "rating": 4.8,
            "priceRange": "Budget"
        },
        {
            "id": "NotreDameAfrique",
            "name": "Notre Dame d'Afrique",
            "description": "Iconic basilica overlooking the Bay of Algiers, built in Neo-Byzantine style.",
            "city": "Algiers",
            "rating": 4.6,
            "priceRange": "Budget"
        },
        {
            "id": "SantaCruzFort",
            "name": "Santa Cruz Fort",
            "description": "Spanish fortress offering panoramic views of Oran and the Mediterranean.",
            "city": "Oran",
            "rating": 4.4,
            "priceRange": "Budget"
        },
        {
            "id": "SidiBouMedieneBridge",
            "name": "Sidi M'Cid Bridge",
            "description": "Spectacular suspension bridge over the Rhumel Gorge, symbol of Constantine.",
            "city": "Constantine",
            "rating": 4.7,
            "priceRange": "Budget"
        },
        {
            "id": "HippoRegius",
            "name": "Hippo Regius Ruins",
            "description": "Ancient Roman ruins and basilica of Saint Augustine, one of Africa's most important archaeological sites.",
            "city": "Annaba",
            "rating": 4.5,
            "priceRange": "Budget"
        },
        {
            "id": "GrandeMosqueeTlemcen",
            "name": "Grande Mosquée de Tlemcen",
            "description": "12th century Almoravid mosque, masterpiece of Islamic architecture in the Maghreb.",
            "city": "Tlemcen",
            "rating": 4.7,
            "priceRange": "Budget"
        },
        {
            "id": "MansourahRuins",
            "name": "Mansourah Ruins",
            "description": "Medieval fortified city ruins with impressive minaret from the Marinid dynasty.",
            "city": "Tlemcen",
            "rating": 4.3,
            "priceRange": "Budget"
        },
        {
            "id": "MZabValley",
            "name": "M'Zab Valley",
            "description": "UNESCO World Heritage Site featuring five fortified cities with unique Ibadi architecture.",
            "city": "Ghardaia",
            "rating": 4.9,
            "priceRange": "Budget"
        }
    ]
    
    attraction_uris = []
    for attraction in attractions_data:
        uri = ETOURISM[attraction["id"]]
        attraction_uris.append(uri)
        
        graph.add((uri, RDF.type, ETOURISM.TouristAttraction))
        graph.add((uri, ETOURISM.name, Literal(attraction["name"], datatype=XSD.string)))
        graph.add((uri, ETOURISM.description, Literal(attraction["description"], datatype=XSD.string)))
        graph.add((uri, ETOURISM.rating, Literal(attraction["rating"], datatype=XSD.float)))
        graph.add((uri, ETOURISM.priceRange, Literal(attraction["priceRange"], datatype=XSD.string)))
        graph.add((uri, ETOURISM.locatedIn, cities[attraction["city"]]))
    
    print(f"      Created {len(attraction_uris)} tourist attractions")
    return attraction_uris


def create_restaurants(graph: Graph, cities: dict) -> list:
    """
    Create restaurant instances.
    
    Args:
        graph: RDFLib Graph object
        cities: Dictionary of city URIs
        
    Returns:
        List of restaurant URIs
    """
    print("[5/5] Creating restaurant instances...")
    
    restaurants_data = [
        {
            "id": "RestaurantElDjenina",
            "name": "El Djenina",
            "description": "Traditional Algerian cuisine in a beautiful garden setting near the Casbah.",
            "city": "Algiers",
            "rating": 4.5,
            "priceRange": "Mid-Range"
        },
        {
            "id": "LesTerrassesOran",
            "name": "Les Terrasses",
            "description": "Mediterranean seafood restaurant with stunning sea views in Oran.",
            "city": "Oran",
            "rating": 4.3,
            "priceRange": "Mid-Range"
        },
        {
            "id": "LePalaisConstantine",
            "name": "Le Palais du Bey",
            "description": "Fine dining in a historic palace setting overlooking Constantine.",
            "city": "Constantine",
            "rating": 4.6,
            "priceRange": "Luxury"
        },
        {
            "id": "RestaurantLaCornicheAnnaba",
            "name": "La Corniche",
            "description": "Seafood restaurant on Annaba's corniche with fresh catches and sunset views.",
            "city": "Annaba",
            "rating": 4.2,
            "priceRange": "Mid-Range"
        },
        {
            "id": "RestaurantDarDiaf",
            "name": "Dar Diaf",
            "description": "Traditional Tlemcen cuisine in a restored Ottoman house with courtyard.",
            "city": "Tlemcen",
            "rating": 4.4,
            "priceRange": "Mid-Range"
        },
        {
            "id": "RestaurantElHouria",
            "name": "El Houria",
            "description": "Popular local restaurant serving couscous and traditional Algerian dishes.",
            "city": "Oran",
            "rating": 4.1,
            "priceRange": "Budget"
        },
        {
            "id": "RestaurantBeniIsguen",
            "name": "Restaurant Beni Isguen",
            "description": "Traditional Mozabite cuisine in the heart of the M'Zab Valley.",
            "city": "Ghardaia",
            "rating": 4.3,
            "priceRange": "Budget"
        }
    ]
    
    restaurant_uris = []
    for restaurant in restaurants_data:
        uri = ETOURISM[restaurant["id"]]
        restaurant_uris.append(uri)
        
        graph.add((uri, RDF.type, ETOURISM.Restaurant))
        graph.add((uri, ETOURISM.name, Literal(restaurant["name"], datatype=XSD.string)))
        graph.add((uri, ETOURISM.description, Literal(restaurant["description"], datatype=XSD.string)))
        graph.add((uri, ETOURISM.rating, Literal(restaurant["rating"], datatype=XSD.float)))
        graph.add((uri, ETOURISM.priceRange, Literal(restaurant["priceRange"], datatype=XSD.string)))
        graph.add((uri, ETOURISM.locatedIn, cities[restaurant["city"]]))
    
    print(f"      Created {len(restaurant_uris)} restaurants")
    return restaurant_uris


def add_proximity_relations(graph: Graph) -> None:
    """
    Add nearTo relationships between nearby places.
    """
    print("      Adding proximity relationships...")
    
    # Algiers - Casbah is near Notre Dame d'Afrique
    graph.add((ETOURISM.Casbah, ETOURISM.nearTo, ETOURISM.NotreDameAfrique))
    graph.add((ETOURISM.HotelElDjazair, ETOURISM.nearTo, ETOURISM.Casbah))
    graph.add((ETOURISM.SofitelAlgiers, ETOURISM.nearTo, ETOURISM.NotreDameAfrique))
    
    # Oran
    graph.add((ETOURISM.SheratonOran, ETOURISM.nearTo, ETOURISM.SantaCruzFort))
    graph.add((ETOURISM.HotelRoyalOran, ETOURISM.nearTo, ETOURISM.LesTerrassesOran))
    
    # Constantine
    graph.add((ETOURISM.MarriottConstantine, ETOURISM.nearTo, ETOURISM.SidiBouMedieneBridge))
    
    # Annaba
    graph.add((ETOURISM.HotelSeybouse, ETOURISM.nearTo, ETOURISM.HippoRegius))
    
    # Tlemcen
    graph.add((ETOURISM.HotelLesZianides, ETOURISM.nearTo, ETOURISM.GrandeMosqueeTlemcen))
    graph.add((ETOURISM.GrandeMosqueeTlemcen, ETOURISM.nearTo, ETOURISM.MansourahRuins))
    
    # Ghardaia
    graph.add((ETOURISM.HotelMZab, ETOURISM.nearTo, ETOURISM.MZabValley))


def serialize_graph(graph: Graph) -> None:
    """
    Serialize the complete graph to Turtle format.
    
    Args:
        graph: RDFLib Graph object to serialize
    """
    print(f"\nSerializing graph to: {OUTPUT_PATH}")
    
    # Ensure output directory exists
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    
    # Bind prefixes for readable output
    graph.bind("etourism", ETOURISM)
    graph.bind("rdf", RDF)
    graph.bind("rdfs", RDFS)
    graph.bind("owl", OWL)
    graph.bind("xsd", XSD)
    
    # Serialize to Turtle
    graph.serialize(destination=str(OUTPUT_PATH), format="turtle")
    print(f"Graph serialized successfully: {len(graph)} total triples")


def upload_to_fuseki(graph: Graph) -> bool:
    """
    Upload the graph to a Fuseki SPARQL endpoint.
    
    Args:
        graph: RDFLib Graph object to upload
        
    Returns:
        True if upload successful, False otherwise
    """
    try:
        from SPARQLWrapper import SPARQLWrapper, POST
        
        print(f"\nAttempting upload to Fuseki: {FUSEKI_ENDPOINT}")
        
        # Serialize graph to turtle string
        turtle_data = graph.serialize(format="turtle")
        
        # Create SPARQL endpoint
        sparql = SPARQLWrapper(FUSEKI_ENDPOINT)
        sparql.setMethod(POST)
        sparql.setRequestMethod("postdirectly")
        sparql.setQuery(turtle_data)
        sparql.addCustomHttpHeader("Content-Type", "text/turtle")
        
        sparql.query()
        print("Upload to Fuseki successful!")
        return True
        
    except Exception as e:
        print(f"Fuseki upload failed (server may not be running): {e}")
        print("Graph is still available locally in data/etourism_kg.ttl")
        return False


def run_pipeline(upload: bool = False) -> Graph:
    """
    Execute the complete KG pipeline.
    
    Args:
        upload: If True, attempt to upload to Fuseki endpoint
        
    Returns:
        The complete RDF graph
    """
    print("=" * 60)
    print("E-TOURISM KNOWLEDGE GRAPH PIPELINE")
    print("=" * 60)
    
    # Initialize graph
    graph = Graph()
    
    # Step 1: Load ontology
    load_ontology(graph)
    
    # Step 2-5: Create instances (A-Box)
    cities = create_cities(graph)
    create_hotels(graph, cities)
    create_attractions(graph, cities)
    create_restaurants(graph, cities)
    add_proximity_relations(graph)
    
    # Serialize to file
    serialize_graph(graph)
    
    # Optional: Upload to Fuseki
    if upload:
        upload_to_fuseki(graph)
    
    print("\n" + "=" * 60)
    print("PIPELINE COMPLETED SUCCESSFULLY")
    print("=" * 60)
    
    return graph


# =============================================================================
# MAIN EXECUTION
# =============================================================================

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="E-Tourism KG Pipeline")
    parser.add_argument("--upload", action="store_true", 
                        help="Upload graph to Fuseki endpoint")
    args = parser.parse_args()
    
    graph = run_pipeline(upload=args.upload)
    
    # Print summary statistics
    print(f"\nGraph Statistics:")
    print(f"  - Total triples: {len(graph)}")
    print(f"  - Cities: {len(list(graph.subjects(RDF.type, ETOURISM.City)))}")
    print(f"  - Hotels: {len(list(graph.subjects(RDF.type, ETOURISM.Hotel)))}")
    print(f"  - Attractions: {len(list(graph.subjects(RDF.type, ETOURISM.TouristAttraction)))}")
    print(f"  - Restaurants: {len(list(graph.subjects(RDF.type, ETOURISM.Restaurant)))}")
