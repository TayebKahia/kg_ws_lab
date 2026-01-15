"""
SPARQL Query Executor
=====================
TP2 - Knowledge Graph Engineering

This module executes SPARQL queries against:
1. Local RDFLib graph (data/etourism_kg.ttl)
2. Remote Fuseki SPARQL endpoint (optional)

Features:
- Formatted table output
- Query result interpretation
- Support for both local and remote execution
"""

import argparse
from pathlib import Path
from rdflib import Graph, Namespace
from rdflib.namespace import RDF, RDFS

# =============================================================================
# CONFIGURATION
# =============================================================================

ETOURISM = Namespace("http://example.org/etourism#")
PROJECT_ROOT = Path(__file__).parent.parent
KG_PATH = PROJECT_ROOT / "data" / "etourism_kg.ttl"
DEFAULT_FUSEKI_ENDPOINT = "http://localhost:3030/etourism/query"

# =============================================================================
# SPARQL QUERIES
# =============================================================================

QUERIES = {
    "Q1": {
        "name": "FILTER - High-Rated Hotels (rating > 4.0)",
        "description": "Find hotels with rating above 4.0 for quality recommendations",
        "query": """
            PREFIX : <http://example.org/etourism#>
            PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
            PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
            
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
            ORDER BY DESC(?rating)
        """
    },
    "Q2": {
        "name": "GROUP BY + COUNT - Hotels Per City",
        "description": "Count accommodations in each city to analyze distribution",
        "query": """
            PREFIX : <http://example.org/etourism#>
            PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
            
            SELECT ?cityName (COUNT(?hotel) AS ?hotelCount)
            WHERE {
                ?hotel rdf:type :Hotel ;
                       :locatedIn ?city .
                ?city :name ?cityName .
            }
            GROUP BY ?cityName
            ORDER BY DESC(?hotelCount)
        """
    },
    "Q3": {
        "name": "AVG - Average Rating by Place Type",
        "description": "Compare quality across different place categories",
        "query": """
            PREFIX : <http://example.org/etourism#>
            PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
            
            SELECT ?placeType (AVG(?rating) AS ?avgRating) (COUNT(?place) AS ?count)
            WHERE {
                {
                    ?place rdf:type :Hotel ;
                           :rating ?rating .
                    BIND("Hotel" AS ?placeType)
                }
                UNION
                {
                    ?place rdf:type :TouristAttraction ;
                           :rating ?rating .
                    BIND("TouristAttraction" AS ?placeType)
                }
                UNION
                {
                    ?place rdf:type :Restaurant ;
                           :rating ?rating .
                    BIND("Restaurant" AS ?placeType)
                }
            }
            GROUP BY ?placeType
            ORDER BY DESC(?avgRating)
        """
    },
    "Q4": {
        "name": "ORDER BY - Attractions by Rating",
        "description": "Rank tourist attractions by visitor ratings",
        "query": """
            PREFIX : <http://example.org/etourism#>
            PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
            
            SELECT ?attractionName ?rating ?cityName
            WHERE {
                ?attraction rdf:type :TouristAttraction ;
                            :name ?attractionName ;
                            :rating ?rating ;
                            :locatedIn ?city .
                ?city :name ?cityName .
            }
            ORDER BY DESC(?rating)
        """
    },
    "Q5": {
        "name": "COMBINED - Luxury Hotels with Amenities",
        "description": "Find premium hotels with multiple amenities using FILTER, GROUP BY, HAVING",
        "query": """
            PREFIX : <http://example.org/etourism#>
            PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
            PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
            
            SELECT ?hotelName ?cityName ?rating (COUNT(?amenity) AS ?amenityCount)
            WHERE {
                ?hotel rdf:type :Hotel ;
                       :name ?hotelName ;
                       :rating ?rating ;
                       :priceRange ?price ;
                       :locatedIn ?city ;
                       :hasAmenity ?amenity .
                ?city :name ?cityName .
                FILTER (?price = "Luxury"^^xsd:string)
            }
            GROUP BY ?hotelName ?cityName ?rating
            HAVING (COUNT(?amenity) >= 3)
            ORDER BY DESC(?rating)
        """
    }
}


# =============================================================================
# EXECUTION FUNCTIONS
# =============================================================================

def load_graph() -> Graph:
    """Load the knowledge graph from file."""
    print(f"Loading graph from: {KG_PATH}")
    g = Graph()
    g.parse(str(KG_PATH), format="turtle")
    print(f"Loaded {len(g)} triples\n")
    return g


def execute_local(graph: Graph, query_id: str, query_info: dict) -> None:
    """Execute a SPARQL query locally using RDFLib."""
    print("=" * 70)
    print(f"Query {query_id}: {query_info['name']}")
    print("-" * 70)
    print(f"Purpose: {query_info['description']}")
    print("-" * 70)
    
    results = graph.query(query_info['query'])
    
    # Get variable names from results
    if results.vars:
        headers = [str(var) for var in results.vars]
        print(" | ".join(f"{h:<20}" for h in headers))
        print("-" * 70)
        
        row_count = 0
        for row in results:
            values = []
            for val in row:
                if val is not None:
                    # Clean up the value for display
                    str_val = str(val)
                    if len(str_val) > 20:
                        str_val = str_val[:17] + "..."
                    values.append(str_val)
                else:
                    values.append("N/A")
            print(" | ".join(f"{v:<20}" for v in values))
            row_count += 1
        
        print("-" * 70)
        print(f"Total results: {row_count}")
    else:
        print("No results returned")
    
    print()


def execute_remote(endpoint: str, query_id: str, query_info: dict) -> None:
    """Execute a SPARQL query via remote Fuseki endpoint."""
    from SPARQLWrapper import SPARQLWrapper, JSON
    
    print("=" * 70)
    print(f"Query {query_id}: {query_info['name']} (Remote)")
    print("-" * 70)
    print(f"Endpoint: {endpoint}")
    print(f"Purpose: {query_info['description']}")
    print("-" * 70)
    
    try:
        sparql = SPARQLWrapper(endpoint)
        sparql.setQuery(query_info['query'])
        sparql.setReturnFormat(JSON)
        
        results = sparql.query().convert()
        
        if "results" in results and "bindings" in results["results"]:
            bindings = results["results"]["bindings"]
            
            if bindings:
                # Get headers from first result
                headers = list(bindings[0].keys())
                print(" | ".join(f"{h:<20}" for h in headers))
                print("-" * 70)
                
                for binding in bindings:
                    values = []
                    for header in headers:
                        if header in binding:
                            val = binding[header]["value"]
                            if len(val) > 20:
                                val = val[:17] + "..."
                            values.append(val)
                        else:
                            values.append("N/A")
                    print(" | ".join(f"{v:<20}" for v in values))
                
                print("-" * 70)
                print(f"Total results: {len(bindings)}")
            else:
                print("No results returned")
        else:
            print("Unexpected response format")
            
    except Exception as e:
        print(f"Error executing remote query: {e}")
    
    print()


def run_all_queries(local: bool = True, endpoint: str = None) -> None:
    """Execute all defined queries."""
    print("\n" + "=" * 70)
    print("E-TOURISM SPARQL QUERY EXECUTOR")
    print("=" * 70 + "\n")
    
    if local:
        graph = load_graph()
        for query_id, query_info in QUERIES.items():
            execute_local(graph, query_id, query_info)
    else:
        endpoint = endpoint or DEFAULT_FUSEKI_ENDPOINT
        for query_id, query_info in QUERIES.items():
            execute_remote(endpoint, query_id, query_info)
    
    print("\n" + "=" * 70)
    print("QUERY RESULTS INTERPRETATION")
    print("=" * 70)
    print("""
Q1 (FILTER): Demonstrates filtering hotels by numeric rating threshold.
   Value: Enables quality-based recommendations for tourists.

Q2 (GROUP BY + COUNT): Shows distribution of hotels across cities.
   Value: Helps identify cities with more accommodation options.

Q3 (AVG): Computes average ratings per place type.
   Value: Reveals that Tourist Attractions have highest average ratings.

Q4 (ORDER BY): Ranks attractions by popularity/quality.
   Value: Supports trip planning by highlighting top attractions.

Q5 (COMBINED): Complex query with FILTER, GROUP BY, HAVING.
   Value: Finds luxury hotels with rich amenities for premium travelers.
""")


# =============================================================================
# MAIN EXECUTION
# =============================================================================

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="SPARQL Query Executor")
    parser.add_argument("--local", action="store_true", default=True,
                        help="Execute queries locally (default)")
    parser.add_argument("--endpoint", type=str, 
                        help=f"Fuseki endpoint URL (default: {DEFAULT_FUSEKI_ENDPOINT})")
    args = parser.parse_args()
    
    # If endpoint is provided, run remote queries
    if args.endpoint:
        run_all_queries(local=False, endpoint=args.endpoint)
    else:
        run_all_queries(local=True)
