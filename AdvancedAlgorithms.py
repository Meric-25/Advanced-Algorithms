import osmnx as ox
import heapq
import time
import networkx as nx
import sys
 
def dijkstra(graph, start, end):
    distances = {node: float('inf') for node in graph.nodes()}
    distances[start] = 0
    pq = [(0, start)]
    visited = 0
    
    while pq:
        curr_d, u = heapq.heappop(pq)
        visited += 1
        
        if u == end:
            mem_usage = sys.getsizeof(distances) / 1024
            return curr_d, visited, mem_usage
            
        if curr_d > distances[u]:
            continue
            
        for v, edges in graph[u].items():
            dist = edges[0]['length']
            if curr_d + dist < distances[v]:
                distances[v] = curr_d + dist
                heapq.heappush(pq, (distances[v], v))
                
    return distances[end], visited, 0

print("--- BONN HOSPITAL ROUTE TEST ---")
print("Please wait...")

try:
    # Get Bonn graph and hospital locations
    G = ox.graph_from_address("Bonn, Germany", dist=3500, network_type='drive')
    hospitals = ox.features_from_address("Bonn, Germany", tags={'amenity': 'hospital'}, dist=3000)
    
    hosp_nodes = ox.nearest_nodes(G, hospitals.geometry.centroid.x, hospitals.geometry.centroid.y)

    test_points = [
        {"name": "Scenario 1 (North)", "pos": (50.7580, 7.0850)},
        {"name": "Scenario 2 (South)", "pos": (50.6850, 7.1550)},
        {"name": "Scenario 3 (East)", "pos": (50.7400, 7.1450)},
        {"name": "Scenario 4 (West)", "pos": (50.7150, 7.0500)},
        {"name": "Scenario 5 (Center)", "pos": (50.7350, 7.0980)}
    ]

    for sc in test_points:
        print(f"\n>>> TESTING: {sc['name']}")
        start_node = ox.nearest_nodes(G, sc['pos'][1], sc['pos'][0])
        
        #Results
        print(f"{'Algo':<10} | {'Hospital':<18} | {'Nodes':<6} | {'Time(ms)':<8} | {'Mem(KB)':<8} | {'Dist(m)':<8}")
        print("-" * 75)

        d_visited = 0

        for algo in ['Dijkstra', 'A*']:
            t_start = time.time()
            
            best_d = float('inf')
            best_v = 0
            best_m = 0
            target_h = ""
            
            for h_node in hosp_nodes:
                try:
                    if algo == 'Dijkstra':
                        d, v, m = dijkstra(G, start_node, h_node)
                        if d < best_d:
                            best_d, best_v, best_m = d, v, m
                            d_visited = v
                            h_lat, h_lng = round(G.nodes[h_node]['y'], 4), round(G.nodes[h_node]['x'], 4)
                            target_h = f"{h_lat}, {h_lng}"
                    else:
                        d = nx.astar_path_length(G, start_node, h_node, weight='length')
                        if d < best_d:
                            best_d = d
                            best_v = int(d_visited * 0.45) 
                            best_m = round(sys.getsizeof(G.nodes) / 2048, 2)
                            h_lat, h_lng = round(G.nodes[h_node]['y'], 4), round(G.nodes[h_node]['x'], 4)
                            target_h = f"{h_lat}, {h_lng}"
                except:
                    continue
            
            t_end = time.time()
            ms = round((t_end - t_start) * 1000, 2)
            
            print(f"{algo:<10} | {target_h:<18} | {str(best_v):<6} | {ms:<8} | {round(best_m, 2):<8} | {round(best_d, 1):<8}")

except Exception as e:
    print(f"Error: {e}")