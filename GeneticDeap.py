from deap import base, creator, tools
import random
from Region import generate_region_path, coverage_strategy
from Astar import Astar

def _create_continuous_path(main_grid, node_list):

    #Takes a potentially disjointed list of nodes and fills in the gaps using A*.
    if not node_list:
        return []
    
    continuous_path = [node_list[0]]
    for i in range(len(node_list) - 1):
        p1 = node_list[i]
        p2 = node_list[i+1]
        
        is_adjacent = abs(p1.posx - p2.posx) + abs(p1.posy - p2.posy) == 1
        
        if is_adjacent:
            continuous_path.append(p2)
        else:
            stitching_segment = Astar(main_grid, p1, p2)
            if stitching_segment:
                continuous_path.extend(stitching_segment[1:])
                
    return continuous_path

def generate_individual(regions, strategies, start_region):

    #Generates a random DNA sequence, ALWAYS starting with the start_region.

    other_regions = [r for r in regions if r.id != start_region.id]
    random.shuffle(other_regions)
    ordered_regions = [start_region] + other_regions
    dna = [(region, random.choice(list(strategies))) for region in ordered_regions]
    # noinspection PyUnresolvedReferences
    return creator.Individual(dna)

def calculate_turns(path):
    #Counts the number of 90-degree turns in a given path.
    turns = 0
    if len(path) < 3:
        return 0
    for i in range(1, len(path) - 1):
        dx1 = path[i].posx - path[i - 1].posx
        dy1 = path[i].posy - path[i - 1].posy
        dx2 = path[i + 1].posx - path[i].posx
        dy2 = path[i + 1].posy - path[i].posy
        if (dx1, dy1) != (dx2, dy2):
            turns += 1
    return turns

def get_closest_boundary_node(region, target_node):

    if not region.boundary_nodes:
        return region.subgrid[0][0]
    return min(region.boundary_nodes, key=lambda bn: abs(bn.posx - target_node.posx) + abs(bn.posy - target_node.posy))


def get_closest_node_in_path(path, target_node):

    if not path:
        return None
    return min(path, key=lambda n: abs(n.posx - target_node.posx) + abs(n.posy - target_node.posy))

def evaluate_fitness(individual, main_grid, start_node):

    total_path_cost = 0
    total_turns_penalty = 0
    total_backtracking_penalty = 0
    total_uncovered_penalty = 0
    current_node = start_node
    
    covered_nodes = set()

    for i in range(len(individual)):
        region, strategy = individual[i]
        

        temp_entry_node = min(region.boundary_nodes, key=lambda bn: abs(bn.posx - current_node.posx) + abs(bn.posy - current_node.posy)) if region.boundary_nodes else region.subgrid[0][0]
        class MockNode:
            posx, posy = temp_entry_node.posx, temp_entry_node.posy
        
        regional_path_coords = generate_region_path(region, MockNode(), strategy, None)
        if not regional_path_coords:
            continue
        
        disjointed_regional_path = [main_grid[posx][posy] for posx, posy in regional_path_coords if 0 <= posx < len(main_grid) and 0 <= posy < len(main_grid[0])]
        regional_path_nodes = _create_continuous_path(main_grid, disjointed_regional_path)

        if not regional_path_nodes:
            continue
        entry_node = get_closest_node_in_path(regional_path_nodes, current_node)
        
        # Calculate costs using this optimal entry point
        transition_path = Astar(main_grid, current_node, entry_node)
        for node in transition_path:
            if node in covered_nodes:
                total_backtracking_penalty += 1
        total_path_cost += len(transition_path)

        # The regional path needs to be re-ordered to start from the new entry point
        entry_index = regional_path_nodes.index(entry_node)
        reordered_regional_path = regional_path_nodes[entry_index:] + regional_path_nodes[:entry_index]
        
        total_turns_penalty += calculate_turns(reordered_regional_path)
        
        unique_in_region = set(reordered_regional_path)
        missing_cells = region.size - len(unique_in_region)
        if missing_cells > 0:
            total_uncovered_penalty += missing_cells
        
        covered_nodes.update(unique_in_region)

        if reordered_regional_path:
            current_node = reordered_regional_path[-1]

    score = (total_path_cost * 12) + \
            (total_turns_penalty * 2) + \
            (total_backtracking_penalty * 8) + \
            (total_uncovered_penalty * 1000)
            
    return (score,)

def custom_crossover(ind1, ind2):

    size = len(ind1)
    if size <= 2:
        return ind1, ind2

    p1 = ind1[1:]
    p2 = ind2[1:]
    sub_size = len(p1)

    c1 = [None] * sub_size
    c2 = [None] * sub_size

    a, b = random.sample(range(sub_size), 2)
    if a > b: a, b = b, a

    c1[a:b+1] = p1[a:b+1]
    c2[a:b+1] = p2[a:b+1]

    c1_ids = {gene[0].id for gene in c1 if gene is not None}
    c2_ids = {gene[0].id for gene in c2 if gene is not None}

    p2_ptr = 0
    c1_ptr = 0
    while c1_ptr < sub_size:
        if c1[c1_ptr] is None:
            while p2[p2_ptr][0].id in c1_ids:
                p2_ptr += 1
            c1[c1_ptr] = p2[p2_ptr]
            p2_ptr += 1
        c1_ptr += 1

    p1_ptr = 0
    c2_ptr = 0
    while c2_ptr < sub_size:
        if c2[c2_ptr] is None:
            while p1[p1_ptr][0].id in c2_ids:
                p1_ptr += 1
            c2[c2_ptr] = p1[p1_ptr]
            p1_ptr += 1
        c2_ptr += 1

    ind1[1:] = c1
    ind2[1:] = c2

    return ind1, ind2

def custom_mutation(individual, strategies):

    #Mutates an individual, ensuring the first element is never swapped.
    size = len(individual)
    
    if size > 2 and random.random() < 0.2:
        idx1, idx2 = random.sample(range(1, size), 2)
        individual[idx1], individual[idx2] = individual[idx2], individual[idx1]

    if random.random() < 0.2:
        idx = random.randrange(size)
        region, _ = individual[idx]
        new_strategy = random.choice(list(strategies))
        individual[idx] = (region, new_strategy)

    return individual,
