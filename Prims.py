def Prims(Grid,start):
    s_Quadnode=start
    #openlist shows which of the Quadnodes are the available nodes to be added to the MST
    openlist=[]
    #closedlist shows which of the Quadnodes are already in the MST, and we prevent them from getting in the openlist
    closedlist=[]
    closedlist.append(s_Quadnode)
    LastQuadNode=s_Quadnode
    for neighbor in [s_Quadnode.leftquadnode,s_Quadnode.downquadnode,s_Quadnode.rightquadnode,s_Quadnode.upquadnode]:
        if neighbor is not None:
            openlist.append(neighbor)



    while openlist:
        NewQuadNode = openlist.pop(0) # Changed from pop() to pop(0) to act like a queue, or you can use a real priority queue if needed
        
        if NewQuadNode is None:
            continue
            
        if NewQuadNode in closedlist: # Prevent processing already added nodes
            continue

        #we select the last QuadNode that got added to the closed list and is a neighbor of the new QuadNode that is being popped so that we connect them
        for QuadNode in reversed(closedlist):
            if QuadNode in [NewQuadNode.leftquadnode, NewQuadNode.downquadnode, NewQuadNode.rightquadnode, NewQuadNode.upquadnode]:
                LastQuadNode=QuadNode
                break

        if LastQuadNode is not None:
            closedlist.append(NewQuadNode)
            NewQuadNode.makeconnection(LastQuadNode)
            LastQuadNode.makeconnection(NewQuadNode)

        for neighbor in [NewQuadNode.leftquadnode,NewQuadNode.downquadnode,NewQuadNode.rightquadnode,NewQuadNode.upquadnode]:
            if neighbor is not None and neighbor not in closedlist and neighbor not in openlist:
                openlist.append(neighbor)

    return closedlist
