import math
from QuadNode import *
import sys
from Prims import Prims
from GeneticDeap import calculate_turns


INF=math.inf

def STC(Grid,s_node):
   #Create the Grid of Quad Nodes
   path=[]
   # Initialize movementlist with spaces for better printing
   movementlist=[[' ' for x in range (len(Grid[0]))]for y in range (len(Grid))]
   QuadGrid=ConvertToQuadGrid(Grid)
   start_node=s_node
   
   start_QuadNode = None
   # loop used to find the start node inside the QuadGrid and define which is the starting QuadNode
   for row in QuadGrid:
      for q_node in row:
         if start_node in q_node.subNodes:
            start_QuadNode = q_node
            break
      if start_QuadNode is not None:
         break
         
   if start_QuadNode is None:
       print("Error: Could not find start_node in QuadGrid")
       return False

   #use prims in the QuadGrid which returns a list of QuadNodes in order.
   listofQuadNodes=Prims(QuadGrid,start_QuadNode)
   #Make connections between the nodes inside each QuadNode depending on which one of the 11 occasion it is.
   for QuadNode in listofQuadNodes: # This sets up the internal wiring
      QuadNodeVar(QuadNode)
   connectQuadGrid(QuadGrid)

   sys.setrecursionlimit(4200)
   isfullycovered=movenodestc(start_node,start_node,path)
   
   # First pass: Mark all obstacles on the map
   for row in Grid:
       for node in row:
           if node.status == 2:
               movementlist[node.posx][node.posy] = 'X'

   # Populate the movement list based on the path
   for i in range(len(path)):
      node = path[i]
      x = node.posx
      y = node.posy
      
      if i < len(path) - 1:
          next_node = path[i+1]

          if next_node.posx < node.posx:
              movementlist[x][y] = '^'
          elif next_node.posx > node.posx:
              movementlist[x][y] = 'v'
          elif next_node.posy < node.posy:
              movementlist[x][y] = '<'
          elif next_node.posy > node.posy:
              movementlist[x][y] = '>'
      else:
          # Mark the last node (or when it returns to start)
          movementlist[x][y] = 'E'
          
   # Mark start node explicitly
   movementlist[start_node.posx][start_node.posy] = 'S'


   # Print the grid nicely
   print("\nSTC Path Grid:")
   print("-" * (len(Grid[0]) * 4 + 1))
   for row in movementlist:
       print("|", end=" ")
       for cell in row:
           print(f"{cell} |", end=" ")
       print("\n" + "-" * (len(Grid[0]) * 4 + 1))


   total_turns = calculate_turns(path)

   overlap_count = len(path) - len(set(path))
   print(f"\nTotal turns done are: {total_turns}")



   return isfullycovered



def movenodestc(current,start_node,path):
   if current is None:
      return False
   if (current==start_node and start_node.status==1):
      return True
   current.StatusVisitednode()
   path.append(current)
   return movenodestc(current.child,start_node,path)