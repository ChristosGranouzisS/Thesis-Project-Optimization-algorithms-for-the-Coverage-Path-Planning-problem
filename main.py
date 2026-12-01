import random
import time
from copy import deepcopy
import sys
from Node import Node
import copy
from random import randint
from BA import *
from BDlite import *
from STC import *
from GA import *

N=60


#initialise the Grid full of Nodes
Grid=[[Node(x,y) for y in range (N)]for x in range (N)]

#Give to each node the postion of its neighbours
for x in range(N):
    for y in range(N):
        if y>0:
            Grid[x][y].left= Grid[x][y-1]
        if x>0:
            Grid[x][y].up= Grid[x-1][y]
        if y<N-1:
            Grid[x][y].right = Grid[x][y+1]
        if x<N-1:
            Grid[x][y].down = Grid[x+1][y]




#Starting position of the robot
current=Grid[59][0]


for j in {0, 1}:
    for i in {0, 1}:
        # --- TOP CLUSTERS ---
        # Top-Left Pair (y=6)
        Grid[6 + j][i + 6].StatusObstacle()
        Grid[8 + j][i + 6].StatusObstacle()
        Grid[6 + j][i + 8].StatusObstacle()
        Grid[8 + j][i + 8].StatusObstacle()

        Grid[6 + j][i + 12].StatusObstacle()
        Grid[8 + j][i + 12].StatusObstacle()
        Grid[6 + j][i + 14].StatusObstacle()
        Grid[8 + j][i + 14].StatusObstacle()

        # Top-Right Pair (y=6)
        Grid[6 + j][i + 44].StatusObstacle()
        Grid[8 + j][i + 44].StatusObstacle()
        Grid[6 + j][i + 46].StatusObstacle()
        Grid[8 + j][i + 46].StatusObstacle()

        Grid[6 + j][i + 50].StatusObstacle()
        Grid[8 + j][i + 50].StatusObstacle()
        Grid[6 + j][i + 52].StatusObstacle()
        Grid[8 + j][i + 52].StatusObstacle()

        # --- LEFT & RIGHT OUTER FLANKS ---
        # Left Outer Pair (y=22 & y=34)
        Grid[22 + j][i + 2].StatusObstacle()
        Grid[24 + j][i + 2].StatusObstacle()
        Grid[22 + j][i + 4].StatusObstacle()
        Grid[24 + j][i + 4].StatusObstacle()

        Grid[34 + j][i + 2].StatusObstacle()
        Grid[36 + j][i + 2].StatusObstacle()
        Grid[34 + j][i + 4].StatusObstacle()
        Grid[36 + j][i + 4].StatusObstacle()

        # Right Outer Pair (y=22 & y=34)
        Grid[22 + j][i + 54].StatusObstacle()
        Grid[24 + j][i + 54].StatusObstacle()
        Grid[22 + j][i + 56].StatusObstacle()
        Grid[24 + j][i + 56].StatusObstacle()

        Grid[34 + j][i + 54].StatusObstacle()
        Grid[36 + j][i + 54].StatusObstacle()
        Grid[34 + j][i + 56].StatusObstacle()
        Grid[36 + j][i + 56].StatusObstacle()

        # --- BOTTOM CLUSTERS ---
        # Bottom-Left Pair (y=50)
        Grid[50 + j][i + 6].StatusObstacle()
        Grid[52 + j][i + 6].StatusObstacle()
        Grid[50 + j][i + 8].StatusObstacle()
        Grid[52 + j][i + 8].StatusObstacle()

        Grid[50 + j][i + 12].StatusObstacle()
        Grid[52 + j][i + 12].StatusObstacle()
        Grid[50 + j][i + 14].StatusObstacle()
        Grid[52 + j][i + 14].StatusObstacle()

        # Bottom-Right Pair (y=50)
        Grid[50 + j][i + 44].StatusObstacle()
        Grid[52 + j][i + 44].StatusObstacle()
        Grid[50 + j][i + 46].StatusObstacle()
        Grid[52 + j][i + 46].StatusObstacle()

        Grid[50 + j][i + 50].StatusObstacle()
        Grid[52 + j][i + 50].StatusObstacle()
        Grid[50 + j][i + 52].StatusObstacle()
        Grid[52 + j][i + 52].StatusObstacle()

# ==========================================
# 2. INVALID INNER 1x1 NODES (Breaks STC-DFS)
# ==========================================
# Placed individually without the 2x2 loop multipliers

# Top-Left Invalid Cluster
Grid[14][18].StatusObstacle()
Grid[15][20].StatusObstacle()
Grid[16][18].StatusObstacle()

# Top-Right Invalid Cluster
Grid[14][38].StatusObstacle()
Grid[15][40].StatusObstacle()
Grid[16][39].StatusObstacle()

# Bottom-Left Invalid Diagonal
Grid[42][18].StatusObstacle()
Grid[43][19].StatusObstacle()
Grid[44][20].StatusObstacle()

# Bottom-Right Invalid Diagonal
Grid[42][38].StatusObstacle()
Grid[43][39].StatusObstacle()
Grid[44][40].StatusObstacle()


start_time = time.perf_counter()

#BA(Grid,current,N,Totalnodes)
#BD(Grid,current,N,Totalnodes)
#STC(Grid,current)
find_optimal_coverage_path(Grid, current)

end_time = time.perf_counter()


# totaltime+=end_time-start_time

print(f"Execution time:" , end_time-start_time)