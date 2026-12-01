from deap import tools, algorithms, base, creator

# Import your custom modules
from Region import decompose_into_rectangles, coverage_strategy, generate_region_path
from GeneticDeap import evaluate_fitness, generate_individual, custom_crossover, custom_mutation, get_closest_node_in_path, _create_continuous_path,calculate_turns
from Astar import Astar

def find_optimal_coverage_path(main_grid, start_node):
    """
    This is the main entry point for the Genetic Algorithm.
    """
    print("--- Starting Coverage Path Planning ---")

    # 1. Decompose the main grid into obstacle-free rectangular regions
    print("\nStep 1: Decomposing grid into regions...")
    decomposed_regions = decompose_into_rectangles(main_grid)
    if not decomposed_regions:
        print("Error: Decomposition failed. No regions were found.")
        return None
    print(f"Found {len(decomposed_regions)} regions.")

    # Find the specific region that contains the start_node
    start_region = None
    for region in decomposed_regions:
        for row in region.subgrid:
            if start_node in row:
                start_region = region
                break
        if start_region:
            break
    
    if not start_region:
        print("CRITICAL ERROR: The provided start_node is not in any decomposed region.")
        return None
    
    print(f"Start node is in Region {start_region.id}")

    # 2. Set up the DEAP Genetic Algorithm Toolbox
    print("\nStep 2: Setting up Genetic Algorithm...")
    toolbox = base.Toolbox()

    # Define Fitness and Individual structure
    # noinspection PyUnresolvedReferences
    creator.create("FitnessMin", base.Fitness, weights=(-1.0,))
    # noinspection PyUnresolvedReferences
    creator.create("Individual", list, fitness=creator.FitnessMin)

    #Register GA Components (with anchored start)
    toolbox.register("individual", generate_individual, regions=decomposed_regions, strategies=coverage_strategy, start_region=start_region)
    #noinspection PyUnresolvedReferences
    toolbox.register("population", tools.initRepeat, list, toolbox.individual)
    toolbox.register("evaluate", evaluate_fitness, main_grid=main_grid, start_node=start_node)
    toolbox.register("mate", custom_crossover)
    toolbox.register("mutate", custom_mutation, strategies=coverage_strategy)
    toolbox.register("select", tools.selTournament, tournsize=3)


    print("\nStep 3: Running evolution...")
    best_individual = run_evolution(toolbox)


    if best_individual:
        print("\nStep 4: Visualizing final path...")
        visualize_ga_path(main_grid, best_individual, start_node)

    return best_individual


def run_evolution(toolbox):
    POPULATION_SIZE = 150
    GENERATIONS = 50
    CROSSOVER_PROB = 0.85
    MUTATION_PROB = 0.25

    # noinspection PyUnresolvedReferences
    population = toolbox.population(n=POPULATION_SIZE)
    hof = tools.HallOfFame(1)
    stats = tools.Statistics(lambda ind: ind.fitness.values[0])
    stats.register("avg", lambda x: sum(x) / len(x))
    stats.register("min", min)
    stats.register("max", max)

    print(f"--- Starting Evolution ({GENERATIONS} Generations) ---")
    # noinspection PyUnresolvedReferences
    algorithms.eaSimple(population, toolbox, cxpb=CROSSOVER_PROB, mutpb=MUTATION_PROB,
                        ngen=GENERATIONS, stats=stats, halloffame=hof, verbose=True)

    print("\n--- Evolution Complete! ---")
    if not hof:
        print("Error: Hall of Fame is empty. No solution found.")
        return None

    best_individual = hof[0]
    print(f"\n BEST PATH FOUND (Cost: {best_individual.fitness.values[0]}):")
    for i, gene in enumerate(best_individual):
        print(f"  Step {i + 1}: Travel to Region {gene[0].id} -> Use {gene[1].name}")
    return best_individual


def print_grid(title, grid_data, start_node, end_node):

    rows = len(grid_data)
    cols = len(grid_data[0])
    
    # Create a copy to avoid modifying the original grid data
    grid = [row[:] for row in grid_data]

    if start_node:
        grid[start_node.posx][start_node.posy] = 'S'
    if end_node:
        grid[end_node.posx][end_node.posy] = 'E'

    print(f"\n--- {title} ---")
    print("-" * (cols * 4 + 1))
    for r in range(rows):
        print("|", end=" ")
        for c in range(cols):
            print(f"{grid[r][c]} |", end=" ")
        print("\n" + "-" * (cols * 4 + 1))


def visualize_ga_path(main_grid, best_individual, start_node):

    #Reconstructs the full path using the optimized entry point logic.

    coverage_segments = []
    backtracking_segments = []
    current_node = start_node
    total_turns=0
    # Reconstruct the path
    for i in range(len(best_individual)):
        region, strategy = best_individual[i]
        

        temp_entry = min(region.boundary_nodes, key=lambda bn: abs(bn.posx - current_node.posx) + abs(bn.posy - current_node.posy)) if region.boundary_nodes else region.subgrid[0][0]
        class MockNode:
            posx, posy = temp_entry.posx, temp_entry.posy
        
        regional_path_coords = generate_region_path(region, MockNode(), strategy, None)
        if not regional_path_coords: continue
            
        disjointed_path = [main_grid[posx][posy] for posx, posy in regional_path_coords if 0 <= posx < len(main_grid) and 0 <= posy < len(main_grid[0])]
        

        regional_path = _create_continuous_path(main_grid, disjointed_path)
        total_turns+=calculate_turns(regional_path)

        if not regional_path: continue
        

        entry_node = get_closest_node_in_path(regional_path, current_node)
        transition_path = Astar(main_grid, current_node, entry_node)
        total_turns+=calculate_turns(transition_path)
        
        backtracking_segments.append(transition_path)
        
        #Reorder regional path and add to segments
        entry_index = regional_path.index(entry_node)
        reordered_regional_path = regional_path[entry_index:] + regional_path[:entry_index]
        coverage_segments.append(reordered_regional_path)
        
        current_node = reordered_regional_path[-1]

    # Calculate Overlap and Prepare Grids
    rows = len(main_grid)
    cols = len(main_grid[0])
    full_path_grid = [[' ' for _ in range(cols)] for _ in range(rows)]
    backtracking_grid = [[' ' for _ in range(cols)] for _ in range(rows)]
    
    covered_nodes = {node for segment in coverage_segments for node in segment}
    backtracking_overlap_count = sum(1 for segment in backtracking_segments for node in segment if node in covered_nodes)

    # Mark obstacles
    for r in range(rows):
        for c in range(cols):
            if main_grid[r][c].status == 2:
                full_path_grid[r][c] = 'X'
                backtracking_grid[r][c] = 'X'

    # Draw Coverage Paths
    for segment in coverage_segments:
        for i in range(len(segment) - 1):
            p1, p2 = segment[i], segment[i+1]
            r1, c1, r2, c2 = p1.posx, p1.posy, p2.posx, p2.posy
            char = '>' if c2 > c1 else '<' if c2 < c1 else 'v' if r2 > r1 else '^'
            full_path_grid[r1][c1] = char.upper()

    # Draw Backtracking Paths
    for segment in backtracking_segments:
        for i in range(len(segment) - 1):
            p1, p2 = segment[i], segment[i+1]
            r1, c1, r2, c2 = p1.posx, p1.posy, p2.posx, p2.posy
            char = '>' if c2 > c1 else '<' if c2 < c1 else 'v' if r2 > r1 else '^'
            full_path_grid[r1][c1] = char.lower()
            backtracking_grid[r1][c1] = char.lower()

    #Print Grids
    end_node = coverage_segments[-1][-1] if coverage_segments else start_node
    print_grid("Final Coverage Path", full_path_grid, start_node, end_node)
    print_grid("Backtracking Path Only", backtracking_grid, start_node, end_node)

    print(f"\nTotal Backtracking Overlap: {backtracking_overlap_count} nodes")
    print(f"Total Turns: {total_turns}")

