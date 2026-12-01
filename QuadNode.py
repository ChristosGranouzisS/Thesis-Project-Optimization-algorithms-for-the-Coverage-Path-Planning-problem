class QuadNode:
    def __init__(self,x,y,subNodes):
        self.x=x
        self.y=y
        self.subNodes=subNodes
        self.status=0
        self.upquadnode=None
        self.rightquadnode=None
        self.downquadnode = None
        self.leftquadnode=None

        self.connectup=None
        self.connectright=None
        self.connectdown=None
        self.connectleft=None
        # Prims
        self.intree = False
        self.edges = []


    def __getitem__(self, index):
        return self.subNodes[index]

    def statusvisitedquadnode(self):
        self.status=1

    def set_neighbours(self, quad_grid):
        rows = len(quad_grid)
        cols = len(quad_grid[0]) if rows > 0 else 0

        # Up
        if self.y > 0 and quad_grid[self.y - 1][self.x].status != 2:
            self.upquadnode=quad_grid[self.y - 1][self.x]
        # Down
        if self.y < rows - 1 and quad_grid[self.y + 1][self.x].status != 2:
            self.downquadnode=quad_grid[self.y + 1][self.x]
        # Left
        if self.x > 0 and quad_grid[self.y][self.x - 1].status != 2:
            self.leftquadnode=quad_grid[self.y][self.x - 1]
        # Right
        if self.x < cols - 1 and quad_grid[self.y][self.x + 1].status != 2:
            self.rightquadnode=quad_grid[self.y][self.x + 1]


    def makeconnection(self,QuadNode):
        # Changed 'is' to '==' just to be safer, though 'is' usually works for objects here
        if self.leftquadnode == QuadNode:
            self.connectleft=QuadNode
        if self.rightquadnode == QuadNode:
            self.connectright=QuadNode
        if self.upquadnode == QuadNode:
            self.connectup=QuadNode
        if self.downquadnode == QuadNode:
            self.connectdown=QuadNode


def ConvertToQuadGrid(Grid):

    #Converts a 2D array of nodes into a 2D array of QuadNodes (2x2 grouping).
    #Used by STC (Spanning Tree Coverage) algorithm.

    QuadGrid = []
    rows = len(Grid)
    cols = len(Grid[0]) if rows > 0 else 0

    for r in range(0, rows, 2):
        quad_row = []
        for c in range(0, cols, 2):
            # Ensure we have a full 2x2 block
            if r + 1 < rows and c + 1 < cols:
                sub_nodes = [  Grid[r][c], Grid[r][c + 1],
                               Grid[r + 1][c],Grid[r + 1][c + 1] ]
                # Create QuadNode with coarse coordinates
                quad_map_node = QuadNode(c // 2, r // 2, sub_nodes)

                # Check if any subnode is an obstacle (status == 2)
                for node in sub_nodes:
                    if node.status == 2:
                        quad_map_node.status = 2
                        break

                quad_row.append(quad_map_node)
        if quad_row:
            QuadGrid.append(quad_row)

    for row in QuadGrid:
        for node in row:
            node.set_neighbours(QuadGrid)

    return QuadGrid

def findQuad(node,QuadGrid):
    for row in QuadGrid:
        for QuadNode in row:
            if node in QuadNode.subNodes:
                return QuadNode


def connectQuadGrid(QuadGrid):
    for row in QuadGrid:
        for QuadNode in row:
            QuadNodeVar(QuadNode)
            if QuadNode.connectup is not None:
                QuadNode.subNodes[0].ischild(QuadNode.connectup.subNodes[2])
            if QuadNode.connectright is not None:
                QuadNode.subNodes[1].ischild(QuadNode.connectright.subNodes[0])
            if QuadNode.connectdown is not None:
                QuadNode.subNodes[3].ischild(QuadNode.connectdown.subNodes[1])
            if QuadNode.connectleft is not None:
                QuadNode.subNodes[2].ischild(QuadNode.connectleft.subNodes[3])

def QuadNodeVar(QuadNode):
    topleft=0
    topright=1
    bottomleft=2
    bottomright=3
#Variaty of Quadnodes that have only one neighbour QuadNode
    if QuadNode.connectright is not None and QuadNode.connectleft is None and QuadNode.connectdown is None and QuadNode.connectup is None:
        QuadNode.subNodes[3].ischild(QuadNode.subNodes[2])
        QuadNode.subNodes[2].ischild(QuadNode.subNodes[0])
        QuadNode.subNodes[0].ischild(QuadNode.subNodes[1])
        return 2

    if QuadNode.connectdown is not None and QuadNode.connectleft is None and QuadNode.connectright is None and QuadNode.connectup is None:
        QuadNode.subNodes[1].ischild(QuadNode.subNodes[3])
        QuadNode.subNodes[2].ischild(QuadNode.subNodes[0])
        QuadNode.subNodes[0].ischild(QuadNode.subNodes[1])
        return 2

    if QuadNode.connectleft is not None and QuadNode.connectup is None and QuadNode.connectright is None and QuadNode.connectdown is None:
        QuadNode.subNodes[1].ischild(QuadNode.subNodes[3])
        QuadNode.subNodes[3].ischild(QuadNode.subNodes[2])
        QuadNode.subNodes[0].ischild(QuadNode.subNodes[1])
        return 2

    if QuadNode.connectup is not None and QuadNode.connectleft is None and QuadNode.connectright is None and QuadNode.connectdown is None:
        QuadNode.subNodes[1].ischild(QuadNode.subNodes[3])
        QuadNode.subNodes[3].ischild(QuadNode.subNodes[2])
        QuadNode.subNodes[2].ischild(QuadNode.subNodes[0])
        return 2

#Variaty of Quadnodes that have two neighbours QuadNode
    # Straight connections
    if QuadNode.connectup is not None and QuadNode.connectleft is None and QuadNode.connectright is None and QuadNode.connectdown is not None:
        QuadNode.subNodes[2].ischild(QuadNode.subNodes[0])
        QuadNode.subNodes[1].ischild(QuadNode.subNodes[3])
        return 0

    if QuadNode.connectup is None and QuadNode.connectleft is not None and QuadNode.connectright is not None and QuadNode.connectdown is None:
        QuadNode.subNodes[0].ischild(QuadNode.subNodes[1])
        QuadNode.subNodes[3].ischild(QuadNode.subNodes[2])
        return 0
    # Corner connections
    if QuadNode.connectup is not None and QuadNode.connectright is not None and QuadNode.connectdown is None and QuadNode.connectleft is None:
        QuadNode.subNodes[3].ischild(QuadNode.subNodes[2])
        QuadNode.subNodes[2].ischild(QuadNode.subNodes[0])
        return 2
    if QuadNode.connectright is not None and QuadNode.connectdown is not None and QuadNode.connectleft is None and QuadNode.connectup is None:
        QuadNode.subNodes[2].ischild(QuadNode.subNodes[0])
        QuadNode.subNodes[0].ischild(QuadNode.subNodes[1])
        return 2
    if QuadNode.connectdown is not None and QuadNode.connectleft is not None and QuadNode.connectup is None and QuadNode.connectright is None:
        QuadNode.subNodes[0].ischild(QuadNode.subNodes[1])
        QuadNode.subNodes[1].ischild(QuadNode.subNodes[3])
        return 2
    if QuadNode.connectleft is not None and QuadNode.connectup is not None and QuadNode.connectright is None and QuadNode.connectdown is None:
        QuadNode.subNodes[1].ischild(QuadNode.subNodes[3])
        QuadNode.subNodes[3].ischild(QuadNode.subNodes[2])
        return 2
#Variety of Quadnodes that have three neighbours QuadNode
    if QuadNode.connectup is not None and QuadNode.connectdown is not None and QuadNode.connectright is not None and QuadNode.connectleft is None:
        QuadNode.subNodes[2].ischild(QuadNode.subNodes[0])
        return 2
    if QuadNode.connectup is not None and QuadNode.connectdown is not None and QuadNode.connectright is None and QuadNode.connectleft is not None:
        QuadNode.subNodes[1].ischild(QuadNode.subNodes[3])
        return 2
    if QuadNode.connectup is not None and QuadNode.connectdown is None and QuadNode.connectright is not None and QuadNode.connectleft is not None:
        QuadNode.subNodes[3].ischild(QuadNode.subNodes[2])
        return 2
    if QuadNode.connectup is None and QuadNode.connectdown is not None and QuadNode.connectright is not None and QuadNode.connectleft is not None:
        QuadNode.subNodes[0].ischild(QuadNode.subNodes[1])
        return 2

    return 4
#if the Quadnode has 4 neighbours then the children of each node will be given by the function connectQuadGrid
