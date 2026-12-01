import heapq
import math
import itertools

INF=math.inf


def calculate_key(node, start,km):
    v=min(node.getgscore(), node.getrhsScore())
    k1 = v + calculateManhattanDistance(start,node) +km
    k2 = v
    return (k1,k2)

def calculateManhattanDistance(node1,node2):
    if node1 is None or node2 is None:
        return float("inf")  # Return infinity if either node is None
    return (abs(node1.posx-node2.posx) + abs(node1.posy-node2.posy))

# def topKey(U):
#     if not U:
#         return (INF, INF)
#     return U[0][0]

def get_neighbors(u):
    neighbors = []
    if u.getup() is not None:
        neighbors.append(u.getup())
    if u.getdown() is not None:
        neighbors.append(u.getdown())
    if u.getleft() is not None:
        neighbors.append(u.getleft())
    if u.getright() is not None:
        neighbors.append(u.getright())
    return neighbors



class DstarLitePlanner:
    def __init__(self, Grid):
        BDGrid=Grid
        self.ListOfNodes=Grid
        self.U=[]
        self.entry={}
        self.REMOVED="<removed>"
        self.counter = itertools.count()
        self.km=0
        self.start=None
        self.goal=None

    def push(self,key,node):
        #we remove the existing
        if node in self.entry:
            self.remove(node)
        current=next(self.counter)
        entry=[key,current, node]
        self.entry[node]=entry
        heapq.heappush(self.U,entry)

    def remove(self,node):
        entry=self.entry.pop(node,None)
        if entry is not None:
            entry[-1]=self.REMOVED

    def pop(self):
        while self.U:
            key, current, node=heapq.heappop(self.U)
            if node is not self.REMOVED:
                self.entry.pop(node, None)
                return key, node
        return None, None

    def topKey(self):
        while self.U:
            key, current, node=self.U[0]
            if node is self.REMOVED:
                heapq.heappop(self.U)
            else:
                return key
        return (INF,INF)

    def intialize(self,start,goal):
        self.start=start
        self.goal=goal
        self.km=0
        self.U=[]
        self.entry={}
        self.counter=itertools.count()

        #we initialize all node values
        if self.ListOfNodes is not None:
            for row in self.ListOfNodes:
                for n in row:
                    n.setgscore(INF)
                    n.setrhsScore(INF)

        goal.setrhsScore(0.0)

        self.push(calculate_key(goal,self.start,self.km),goal)

    def updateVertex(self, u):
        if u != self.goal:
            minRHS=INF
            for suc in get_neighbors(u):
                if suc.status != 2:
                    minRHS=min(minRHS, suc.getgscore()+1)
            u.setrhsScore(minRHS)
        if u in self.entry:
            self.remove(u)
        if u.getgscore() != u.getrhsScore():
            self.push(calculate_key(u,self.start,self.km),u)

    def computeShortestPath(self):
        while(self.topKey()<calculate_key(self.start,self.start,self.km) or self.start.getrhsScore()!=self.start.getgscore()):
            (k_old,u)=self.pop()
            if u is None : break

            k_new=calculate_key(u,self.start,self.km)

            if k_old<k_new:
                self.push(k_new,u)
            elif u.getgscore() > u.getrhsScore():
                u.setgscore(u.getrhsScore())
                for s in get_neighbors(u):
                    self.updateVertex(s)
            else:
                u.setgscore(INF)
                self.updateVertex(u)
                for s in get_neighbors(u):
                    self.updateVertex(s)


    def extractPath(self):
        if self.start.getrhsScore()==INF:
            return None
        path=[]
        current=self.start
        visited=set()
        while current!= self.goal:
            path.append(current)
            visited.add(current)
# we want to choose the naighbor with the lowest g + rhs
            best = None
            bestValue=INF
            for node in get_neighbors(current):
                if getattr(node, 'status', 0) != 2:
                    value=node.getgscore()+1
                    if value<bestValue:
                        bestValue=value
                        best=node

            if best is None or best in visited:
                return None
            current=best
            if len(path)>1000:
                return None
        path.append(self.goal)
        return path

    def updateMapAndReplan(self,changedCells):
        self.km += calculateManhattanDistance(self.start,getattr(self, 'last',self.start))
        self.last=self.start
        changed=set()
        for(cell,newStatus) in changedCells:
            old=cell.status
            if old==newStatus:
                continue
            cell.status=newStatus
            #when we reach an obstacle we set its g to INF
            if newStatus==2:
                cell.setgscore(INF)
            changed.add(cell)
            for n in get_neighbors(cell):
                changed.add(n)
        for u in changed:
            self.updateVertex(u)
        self.computeShortestPath()
