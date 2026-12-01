import math


class Node:
    import math
    INF = math.inf

    def __init__(self,x=None,y=None):
        self.up=None
        self.right = None
        self.down = None
        self.left = None
        self.posx = x
        self.posy = y
        #Status 0 means it is unvisited, 1 it has been visited and 2 is Obstacle
        self.status = 0
        self.parent=None
        self.gscore= math.inf
        self.fscore= math.inf
        #d* values
        self.rhsscore= math.inf
        self.k1=0
        self.k2=0
        #stc
        self.child=None
        #GA Decomposition
        self.region_id = None


    def status(self):
        return self.status
    def StatusVisitednode(self):
        self.status=1
    def StatusObstacle(self):
        self.status=2
        self.gscore=1000
    def hasneighbour(self):
        if self.up.status != 2 or self.down.status != 2 or self.left.status != 2 or self.right.status != 2:
            return True
        else:
            return False

    def hasVneighbour(self):
        if(self.up!=None):
            if(self.up.status == 1 ):
                return True
        if(self.down!=None):
            if(self.down.status == 1 ):
                return True
        if(self.left!=None):
            if(self.left.status == 1 ):
                return True
        if(self.right!=None):
            if(self.right.status == 1 ):
                return True
        return False




    def pos(self):
        return self.posx,self.posy

    def getup (self):
        if self.up!=None:
            return self.up
    def getright (self):
        if self.right!=None:
            return self.right
    def getdown (self):
        if self.down!=None:
            return self.down
    def getleft (self):
        if self.left!=None:
            return self.left
    #A*
    def setgscore(self,gscore):
        self.gscore=gscore

    def setfscore(self,fscore):
        self.fscore=fscore

    def getgscore(self):
        return self.gscore
    def getfscore(self):
        return self.fscore
    def __lt__(self, other):
        "comparison operator for heapq"
        return self.fscore < other.fscore

    #D*
    def getrhsScore(self):
        return self.rhsscore
    def setrhsScore(self,rhsscore):
        self.rhsscore=rhsscore

#resets the gscore and fscore 
    def reset_scores(self):
        self.gscore = math.inf
        self.fscore = math.inf
        self.rhscore = math.inf
    #Prims
    def ischild(self,node):
        self.child=node
