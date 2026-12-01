import heapq
import math
from Dstar import*
from Dstar import calculate_key
from GeneticDeap import calculate_turns


INF=math.inf

def BD(Grid,start,N,nodes):

    BDGrid=Grid
    current=start
    total_turns=0
    overlapcounter=0
    Movementlist=[[0 for x in range (N)]for y in range (N)]
    overlaplist=[[0 for x in range (N)]for y in range (N)]

    Paths=[]
    action=1
    VA=False


    while VA==False:

        current,Movementlist,turns= Boustrophedon(current,N,Movementlist,action)
        total_turns+=turns
        #print(Movementlist)

        backtrackingpoint = findBP(BDGrid, current, N)
        # check if backtrackingpoint is None

        if not backtrackingpoint:
            print("No valid Backtrackingpoint was found. Exiting...")
            for row in Paths:
                for column in row:
                    for node in column:
                        x=node.posx
                        y=node.posy
                        overlaplist[x][y] = 1
            print(f"Movementlist:")
            for row in Movementlist:
                print(row)
            print(f"Overlaplist:")
            for row in overlaplist:
                print(row)
            print(f"Total turns done are: {total_turns}")
            print(f"Overlapcounter: {overlapcounter}")
            return

        # Initialize the stateful D* Lite planner
        planner = DstarLitePlanner(BDGrid)
        planner.intialize(start=current, goal=backtrackingpoint)
        planner.computeShortestPath()

        # Extract the path using the class method
        path = planner.extractPath()
        overlapcounter+=len(path)
        total_turns += calculate_turns(path)

        if not path:
            print("No valid path found to the backtracking point. Exiting...")
            return

        # Update current to 1st unvisited node in the extracted path (the backtracking point or another node if the distance has been underestimated.)
        for node in reversed(path):
            if node.status==0:
                current=node

        if action > len(Paths):
            Paths.append([])
        Paths[action-1].append(path)
        VA=checkAllVis(BDGrid)
        action+=1


def Boustrophedon(current,N,Movementlist,action):
    critpoint=0
    total_turns=0
    dest=" "
    while(critpoint!=1):
        nextnode, critpoint, dest, turn = checkNeighbours(current, dest)
        total_turns += turn
        if(critpoint==1):
            current.StatusVisitednode()
            break
        current,Movementlist= moveBD(Movementlist,current,nextnode,action)
    Movementlist[current.posx][current.posy] = action
    return current,Movementlist,total_turns



def checkNeighbours(current,d):
    turns=0
    dest=d
    if (current.getup() and current.getup().status not in [1, 2]):
        nextnode = current.getup()
        if dest!="u" and dest!=" ":
            turns=1
        dest = "u"
        return nextnode, 0, dest, turns

    if (current.getdown() and current.getdown().status not in [1, 2]):
        nextnode = current.getdown()
        if dest!="d" and dest!=" ":
            turns=1
        dest = "d"
        return nextnode, 0, dest, turns

    if (current.getright() and current.getright().status not in [1, 2]):
        nextnode = current.getright()
        if dest!="r" and dest!=" ":
            turns=1
        dest = "r"
        return nextnode, 0,dest, turns

    if (current.getleft() and current.getleft().status not in [1, 2]):
        nextnode = current.getleft()
        if dest!="l" and dest!=" ":
            turns=1
        dest = "l"
        return nextnode, 0,dest, turns

    return current, 1,dest,turns

def moveBD(Movementlist,current,nextnode,action):
    current.StatusVisitednode()
    Movementlist[current.posx][current.posy]=action
    current=nextnode
    return current,Movementlist

def addopen(openlist,node):
    openlist.append(node)

def findBP(BDGrid,current,N):
    #2d array that stores the node and the manhattan value of the node
    potentialBP=[]
    i=0
    tempv = 2 * N
    tempnode = 0
    #the for loop checks all the nodes in the Grid that have an unvisited status and at least one neighbour
    #with visited status and adds them to the array and its manhattan value
    for x in range (N):
        for y in range (N):

            if (BDGrid[x][y].status == 0 and BDGrid[x][y].hasVneighbour()==True):
                potentialBP.append([None, None])
                potentialBP[i][0] = BDGrid[x][y]
                potentialBP[i][1] = calculateManhattanDistance(BDGrid[x][y], current)
                i += 1
    #print(f"tempnode: {tempnode}, len(potentialBP): {len(potentialBP)}")  # Debug print statement here

    if len(potentialBP) > 0:  # Check if potentialBP list is not empty

        #we check all the values of the nodes and the one with the smallest one gets selected as a bakctracking point
        for x in range (i):
            if(potentialBP[x][1]<tempv):
                tempv=potentialBP[x][1]
                tempnode=x

        bpoint=potentialBP[tempnode][0]
    else:
        bpoint = None
    return bpoint

def calculateManhattanDistance(node1,node2):
    if node1 is None or node2 is None:
        return float("inf")  # Return infinity if either node is None
    return (abs(node1.posx-node2.posx) + abs(node1.posy-node2.posy))




#it checks if all the nodes in the board have a visited status. If there are any non-visited it checks if they have any visited neighbours
#if they do it means the algorithm can continue the coverage
def checkAllVis(BDGrid):
    for row in BDGrid:
        for node in row:
            if (node.status==0):
                    if(node.hasVneighbour()):
                        return False

    return True


def reconstructpath(parentlist,goal,start):
    path=[]
    node=goal
    while(node!=start):
        if(node in parentlist):
            path.append(parentlist[node])
            node=parentlist[node]
    return path


def create_status_grid(BDGrid):
    status_grid = [[0 for x in range(len(BDGrid[0]))] for y in range(len(BDGrid))]

    for i in range(len(BDGrid)):
        for j in range(len(BDGrid[0])):
            status_grid[i][j] = BDGrid[i][j].status

    return status_grid


def print_status_grid(status_grid):
    for row in status_grid:
        for status in row:
            print(status, end=' ')
        print()

