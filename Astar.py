import heapq
import collections

def calculateManhattanDistance(node1, node2):
    if node1 is None or node2 is None:
        return float("inf")
    return abs(node1.posx - node2.posx) + abs(node1.posy - node2.posy)

def reconstruct_path(parents, current):
    path = []
    while current in parents:
        path.append(current)
        current = parents[current]
    path.append(current)
    path.reverse()
    return path


def Astar(grid, start_node, goal_node, covered_nodes=None):

    if covered_nodes is None:
        covered_nodes = set()

    open_set = []
    heapq.heappush(open_set, (0, start_node)) # (f_score, node)

    came_from = {}


    g_score = collections.defaultdict(lambda: float('inf'))
    g_score[start_node] = 0

    # f_score is g_score + heuristic
    f_score = collections.defaultdict(lambda: float('inf'))
    f_score[start_node] = calculateManhattanDistance(start_node, goal_node)

    open_set_hash = {start_node}

    while open_set:
        current = heapq.heappop(open_set)[1]
        
        if current not in open_set_hash:
            continue
        open_set_hash.remove(current)

        if current == goal_node:
            return reconstruct_path(came_from, current)

        # Use a helper to get neighbors safely, even for MockNodes
        neighbors = []
        if hasattr(current, 'getup'):
            for direction in ['up', 'down', 'left', 'right']:
                neighbor = getattr(current, f'get{direction}')()
                if neighbor:
                    neighbors.append(neighbor)
        
        for neighbor in neighbors:
            if neighbor.status == 2:
                continue

            # Cost is higher if the neighbor node has already been covered
            cost = 5 if neighbor in covered_nodes else 1
            
            tentative_g_score = g_score[current] + cost

            if tentative_g_score < g_score[neighbor]:
                # This path to neighbor is better than any previous one. Record it!
                came_from[neighbor] = current
                g_score[neighbor] = tentative_g_score
                f_score[neighbor] = tentative_g_score + calculateManhattanDistance(neighbor, goal_node)

                if neighbor not in open_set_hash:
                    heapq.heappush(open_set, (f_score[neighbor], neighbor))
                    open_set_hash.add(neighbor)

    return [] # Return empty path if goal is not reachable
