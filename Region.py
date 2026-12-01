from enum import Enum
import copy
import random

class Region:
    def __init__(self,regiod_id,subgird):
        self.id=regiod_id
        self.subgrid=subgird
        self.minx=0
        self.miny=0
        self.maxx=0
        self.maxy=0
        self.boundary_nodes=[]
        self.size=sum(len(row) for row in self.subgrid)
        self.strategy=None
        self.calculate_bounding_box()

    def __deepcopy__(self, memo):

        # Create a new instance without triggering the deepcopy recursion
        new_region = self.__class__.__new__(self.__class__)
        memo[id(self)] = new_region
        # Shallow copy all attributes
        for k, v in self.__dict__.items():
            setattr(new_region, k, v)
        return new_region

    def calculate_bounding_box(self):

        if not self.subgrid or not self.subgrid[0]:
            return

        top_left_node = self.subgrid[0][0]
        bottom_right_node = self.subgrid[-1][-1]

        self.minx = min(top_left_node.posx, bottom_right_node.posx)
        self.maxx = max(top_left_node.posx, bottom_right_node.posx)
        self.miny = min(top_left_node.posy, bottom_right_node.posy)
        self.maxy = max(top_left_node.posy, bottom_right_node.posy)


class RegionTraversal:


    def __init__(self, region, path, entry_node, exit_node):
        self.region = region
        self.path = path
        self.entry_node = entry_node
        self.exit_node = exit_node

    def get_cost(self):
        return len(self.path)


class coverage_strategy(Enum):
    spiral=0
    Boustrophedon = 1
    WallFollower=2

def calculate_spiral_path(region: 'Region', entry_node):
    path = []
    top, bottom, left, right = region.minx, region.maxx, region.miny, region.maxy
    is_top = entry_node.posx <= (top + bottom) / 2
    is_left = entry_node.posy <= (left + right) / 2
    if is_top and is_left: phase = 0
    elif is_top and not is_left: phase = 1
    elif not is_top and not is_left: phase = 2
    else: phase = 3
    while top <= bottom and left <= right:
        if phase % 4 == 0:
            for y in range(left, right + 1): path.append((top, y))
            top += 1
        elif phase % 4 == 1:
            for x in range(top, bottom + 1): path.append((x, right))
            right -= 1
        elif phase % 4 == 2:
            for y in range(right, left - 1, -1): path.append((bottom, y))
            bottom -= 1
        elif phase % 4 == 3:
            for x in range(bottom, top - 1, -1): path.append((x, left))
            left += 1
        phase += 1
    return path

def generate_boustrophdeon(region: 'Region',startnode):
    path = []
    top, bottom, left, right = region.minx, region.maxx, region.miny, region.maxy
    if startnode.posy <= (left + right) / 2: y_start, y_end, step_y = left, right + 1, 1
    else: y_start, y_end, step_y = right, left - 1, -1
    if startnode.posx <= (top + bottom) / 2: x_start, x_end, step_x = top, bottom + 1, 1
    else: x_start, x_end, step_x = bottom, top - 1, -1
    for i, y in enumerate(range(y_start, y_end, step_y)):
        if i % 2 == 0:
            for x in range(x_start, x_end, step_x): path.append((x,y))
        else:
            for x in range(x_end - step_x, x_start - step_x, -step_x): path.append((x,y))
    return path


def generate_wall_follower(region: 'Region', entry_node, next_region: 'Region' = None):
    path = []
    top, bottom, left, right = region.minx, region.maxx, region.miny, region.maxy
    center_x, center_y = (top + bottom) / 2, (left + right) / 2
    if next_region:
        next_center_x, next_center_y = (next_region.minx + next_region.maxx) / 2, (next_region.miny + next_region.maxy) / 2
    else:
        next_center_x, next_center_y = center_x, right + 10
    dist_x, dist_y = abs(next_center_x - center_x), abs(next_center_y - center_y)
    if dist_y >= dist_x:
        target_is_right = next_center_y > center_y
        sweep_start_y, sweep_end_y, step_y = (left, right + 1, 1) if target_is_right else (right, left - 1, -1)
        x_start, x_end, step_x = top, bottom + 1, 1
        for i, y in enumerate(range(sweep_start_y, sweep_end_y, step_y)):
            if i % 2 == 0:
                for x in range(x_start, x_end, step_x): path.append((x, y))
            else:
                for x in range(x_end - step_x, x_start - step_x, -step_x): path.append((x, y))
    else:
        target_is_bottom = next_center_x > center_x
        sweep_start_x, sweep_end_x, step_x = (top, bottom + 1, 1) if target_is_bottom else (bottom, top - 1, -1)
        y_start, y_end, step_y = left, right + 1, 1
        for i, x in enumerate(range(sweep_start_x, sweep_end_x, step_x)):
            if i % 2 == 0:
                for y in range(y_start, y_end, step_y): path.append((x, y))
            else:
                for y in range(y_end - step_y, y_start - step_y, -step_y): path.append((x, y))
    return path


def generate_region_path(region: 'Region', entry_node, strategy: coverage_strategy,next_region: 'Region' = None):

    valid_coords = set()
    for row in region.subgrid:
        for node in row:
            valid_coords.add((node.posx, node.posy))

    # 1. Generate the raw, potentially unsafe path from the chosen strategy
    raw_path = []
    if strategy == coverage_strategy.Boustrophedon:
        raw_path = generate_boustrophdeon(region, entry_node)
    elif strategy == coverage_strategy.spiral:
        raw_path = calculate_spiral_path(region, entry_node)
    elif strategy == coverage_strategy.WallFollower:
        raw_path = generate_wall_follower(region,entry_node,next_region)
    else:
        raise ValueError(f"Unknown strategy: {strategy}")

    # 2. Filter the raw path, keeping only coordinates that are in our valid set
    sanitized_path = [coord for coord in raw_path if coord in valid_coords]

    return sanitized_path


def find_boundary_nodes(region):
    rows = len(region.subgrid)
    if rows == 0: return
    cols = len(region.subgrid[0])
    for r in range(rows):
        for c in range(cols):
            node = region.subgrid[r][c]
            if node.status == 2: continue
            if r == 0 or r == rows - 1 or c == 0 or c == cols - 1:
                region.boundary_nodes.append(node)


def decompose_into_rectangles(main_grid):
    rows = len(main_grid)
    cols = len(main_grid[0]) if rows > 0 else 0
    assigned = [[False for _ in range(cols)] for _ in range(rows)]
    regions = []
    region_id = 1
    for r in range(rows):
        for c in range(cols):
            if main_grid[r][c].status != 2 and not assigned[r][c]:
                w = 0
                while c + w < cols and main_grid[r][c + w].status != 2 and not assigned[r][c + w]:
                    w += 1
                h = 1
                valid_row = True
                while r + h < rows and valid_row:
                    for i in range(w):
                        if main_grid[r + h][c + i].status == 2 or assigned[r + h][c + i]:
                            valid_row = False
                            break
                    if valid_row:
                        h += 1
                sub_grid = []
                for i in range(h):
                    row_nodes = []
                    for j in range(w):
                        assigned[r + i][c + j] = True
                        main_grid[r + i][c + j].region_id = region_id
                        row_nodes.append(main_grid[r + i][c + j])
                    sub_grid.append(row_nodes)
                new_region = Region(region_id, sub_grid)
                find_boundary_nodes(new_region)
                regions.append(new_region)
                region_id += 1
    return regions
