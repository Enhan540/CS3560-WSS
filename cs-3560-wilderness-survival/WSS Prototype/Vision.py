from Path import Path

class Vision():

    def __init__(self, terrain_list=None, player=None):

        self.ter_list = terrain_list
        self.player = player

    def closestFood(): 
        pass

    def closestWater(): 
        pass

    def closestGold(): 
        pass

    def closestTrader(): 
        pass

    def easiestPath(): 
        pass

    def secondClosestFood(): 
        pass

    def secondClosestWater(): 
        pass

    def secondClosestGold(): 
        pass

    def secondClosestTrader(): 
        pass 

class Cautious(Vision):

    def __init__(self, terrain_list=None):

        super().__init__(terrain_list)

        # Set up the vision.
        self.field_vision = []

    def create_field_vision(self):
        self.field_vision = []

        # Add North
        try:
            if(self.player.position.y - 1 < 0):

                # Prevent the negative value from going around
                raise IndexError()
            
            self.field_vision.append((self.ter_list[self.player.position.y - 1][self.player.position.x], "North"))
        except:
            pass

        # Add East
        try:            
            self.field_vision.append((self.ter_list[self.player.position.y][self.player.position.x + 1], "East"))
        except:
            pass

        # Add South
        try:
            self.field_vision.append((self.ter_list[self.player.position.y + 1][self.player.position.x], "South"))
        except:
            pass

    
    # add square if its inside map
    def add_square(self, dx, dy, move):
        x = self.player.position.x + dx
        y = self.player.position.y + dy

        if 0 <= y < len(self.ter_list) and 0 <= x < len(self.ter_list[y]):
            self.field_vision.append((self.ter_list[y][x], move))
            

    def reset_field_vision(self):

        self.field_vision = []

    # This should return a move: String
    def closest_food(self): 

        # In this field vision, there
        # are multiple squares with
        # food and the same distance.
        # Therefore, take the smallest
        # movement cost. If they are
        # still equal, then pick East
        smallest_cost = float("inf")

        # Save the best move with
        # the smallest cost
        best_move = "None"

        # Check the vision's terrain's
        # food bonus
        for terrain, move in self.field_vision:  

            # Check if food is repeating
            # 0 = Food, 1 = Water, 2 =
            # Gold
            if(terrain.item_bonus[0].repeating):

                # If it is, then we can move
                # into this terrain

                # Check terrain's movement cost
                if(terrain.movement_cost < smallest_cost):

                    # If it is less than the
                    # smallest cost, then this
                    # is the best terrain in 
                    # this vision and the best
                    # move
                    smallest_cost = terrain.movement_cost
                    best_move = move

                # Check if the terrain's movement cost
                # and the smallest cost are equal and
                # it is "East", then save the best move
                elif(terrain.movement_cost == smallest_cost
                    and move == "East"):
                    best_move = move

            # Else if the bonus item is not repeating, then
            # it can only receive the item one time
            elif(terrain.item_bonus[0].one_time):

                # If this is still true, then we can move
                # into this terrain

                # Check terrain's movement cost
                if(terrain.movement_cost < smallest_cost):
                
                    # If it is less than the
                    # smallest cost, then this
                    # is the best terrain
                    smallest_cost = terrain.movement_cost
                    best_move = move

                # Check if the terrain's movement cost
                # and the smallest cost are equal and
                # it is "East", then save the best move
                elif(terrain.movement_cost == smallest_cost
                    and move == "East"):
                    best_move = move

            # If the item bonus in this terrain is not
            # repeating and has already been consumed once,
            # then it can no longer provide any food and
            # should ignore this terrain even if it has
            # the smallest movement cost
            else:
                pass

        # Check if the player has enough movement
        for terrain, move in self.field_vision:

            # Find the terrain with the best move
            # and if the movement cost of the terrain
            # is better than the player's current
            # strength, then return "Rest"
            if(move == best_move and terrain.movement_cost > self.player.current_strength):
                return "Rest"


        # Return the best move. If the best move is "None",
        # then find the other best movement
        return best_move


    def closest_water(self): 

        smallest_cost = float("inf")
        best_move = "None"

        for terrain, move in self.field_vision:  

            if(terrain.item_bonus[1].repeating):

                if(terrain.movement_cost < smallest_cost):

                    smallest_cost = terrain.movement_cost
                    best_move = move

                elif(terrain.movement_cost == smallest_cost
                    and move == "East"):
                    best_move = move

            elif(terrain.item_bonus[1].one_time):

                if(terrain.movement_cost < smallest_cost):
                
                    smallest_cost = terrain.movement_cost
                    best_move = move

                elif(terrain.movement_cost == smallest_cost
                    and move == "East"):
                    best_move = move

            else:
                pass

        for terrain, move in self.field_vision:
            if(move == best_move and terrain.movement_cost > self.player.current_strength):
                return "Rest"
            
        return best_move

    def closest_gold(self): 

        smallest_cost = float("inf")
        best_move = "None"

        for terrain, move in self.field_vision:  

            if(terrain.item_bonus[2].repeating):

                if(terrain.movement_cost < smallest_cost):

                    smallest_cost = terrain.movement_cost
                    best_move = move

                elif(terrain.movement_cost == smallest_cost
                    and move == "East"):
                    best_move = move

            elif(terrain.item_bonus[2].one_time):

                if(terrain.movement_cost < smallest_cost):
                
                    smallest_cost = terrain.movement_cost
                    best_move = move

                elif(terrain.movement_cost == smallest_cost
                    and move == "East"):
                    best_move = move

            else:
                pass

        for terrain, move in self.field_vision:
            if(move == best_move and terrain.movement_cost > self.player.current_strength):
                return "Rest"
            
        return best_move

    def closest_trader(self): 
        smallest_cost = float("inf")
        best_move = "None"      # what we return if no trader is visible

        for terrain, move in self.field_vision:

            # Skip squares without a trader
            if(terrain.trader is None):
                continue

            # Cheapest movement cost wins, and East wins a tie
            # (east is the direction the player wants to go anyway)
            if(terrain.movement_cost < smallest_cost
               or (terrain.movement_cost == smallest_cost and move == "East")):

                smallest_cost = terrain.movement_cost
                best_move = move

        return best_move

    def easiest_path(self):
        smallest_cost = float("inf")
        best_move = "None"
    
        # find square with lowest movement cost
        for terrain, move in self.field_vision:
            if terrain.movement_cost < smallest_cost:
                smallest_cost = terrain.movement_cost
                best_move = move
    
            # if costs are equal, prefer east 
            elif terrain.movement_cost == smallest_cost and move == "East":
                best_move = move
    
        # check if player has enough strength
        for terrain, move in self.field_vision:
            if move == best_move and terrain.movement_cost > self.player.current_strength:
                return "Rest"
    
        return best_move


    def second_closest_food(self): 

        # In this field vision, prioritize
        # going east
        best_move = "East"
        smallest_cost = float("inf")

        for terrain, move in self.field_vision:

            # Check if Terrain is East
            if(move == best_move):

                # Check if the terrain
                # has repeating or one time
                if(terrain.item_bonus[0].repeating):

                    # If repeating, then 
                    # move east
                    return best_move
                
                # One time is still not consumed, then
                # move east
                elif(terrain.item_bonus[0].one_time):

                    return best_move

        # If east does not have available food
        # then find the smallest movement cost
        
        # This is the same code as closest_food()
        for terrain, move in self.field_vision:  

            if(terrain.item_bonus[0].repeating):

                if(terrain.movement_cost < smallest_cost):

                    smallest_cost = terrain.movement_cost
                    best_move = move

                elif(terrain.movement_cost == smallest_cost
                    and move == "East"):
                    best_move = move

            elif(terrain.item_bonus[0].one_time):

                if(terrain.movement_cost < smallest_cost):
                
                    smallest_cost = terrain.movement_cost
                    best_move = move

                elif(terrain.movement_cost == smallest_cost
                    and move == "East"):
                    best_move = move

            else:
                pass

        # If strength is insufficient, then rest
        for terrain, move in self.field_vision:
            if(move == best_move and terrain.movement_cost > self.player.current_strength):
                return "Rest"
            
        return best_move


    def second_closest_water(self): 

        best_move = "East"
        smallest_cost = float("inf")

        for terrain, move in self.field_vision:

            # Check if Terrain is East
            if(move == best_move):

                # Check if the terrain
                # has repeating or one time
                if(terrain.item_bonus[1].repeating):

                    # If repeating, then 
                    # move east
                    return best_move
                
                # One time is still not consumed, then
                # move east
                elif(terrain.item_bonus[1].one_time):

                    return best_move

        # If east does not have available food
        # then find the smallest movement cost
        
        # This is the same code as closest_food()
        for terrain, move in self.field_vision:  

            if(terrain.item_bonus[1].repeating):

                if(terrain.movement_cost < smallest_cost):

                    smallest_cost = terrain.movement_cost
                    best_move = move

                elif(terrain.movement_cost == smallest_cost
                    and move == "East"):
                    best_move = move

            elif(terrain.item_bonus[1].one_time):

                if(terrain.movement_cost < smallest_cost):
                
                    smallest_cost = terrain.movement_cost
                    best_move = move

                elif(terrain.movement_cost == smallest_cost
                    and move == "East"):
                    best_move = move

            else:
                pass

        for terrain, move in self.field_vision:
            if(move == best_move and terrain.movement_cost > self.player.current_strength):
                return "Rest"
            
        return best_move

    def second_closest_gold(self): 

        best_move = "East"
        smallest_cost = float("inf")

        for terrain, move in self.field_vision:

            # Check if Terrain is East
            if(move == best_move):

                # Check if the terrain
                # has repeating or one time
                if(terrain.item_bonus[2].repeating):

                    # If repeating, then 
                    # move east
                    return best_move
                
                # One time is still not consumed, then
                # move east
                elif(terrain.item_bonus[2].one_time):

                    return best_move

        # If east does not have available food
        # then find the smallest movement cost
        
        # This is the same code as closest_food()
        for terrain, move in self.field_vision:  

            if(terrain.item_bonus[2].repeating):

                if(terrain.movement_cost < smallest_cost):

                    smallest_cost = terrain.movement_cost
                    best_move = move

                elif(terrain.movement_cost == smallest_cost
                    and move == "East"):
                    best_move = move

            elif(terrain.item_bonus[2].one_time):

                if(terrain.movement_cost < smallest_cost):
                
                    smallest_cost = terrain.movement_cost
                    best_move = move

                elif(terrain.movement_cost == smallest_cost
                    and move == "East"):
                    best_move = move

            else:
                pass

        for terrain, move in self.field_vision:
            if(move == best_move and terrain.movement_cost > self.player.current_strength):
                return "Rest"
            
        return best_move

    def second_closest_trader(self): 
        # Prefer going east if there is a trader there
        for terrain, move in self.field_vision:
            if(move == "East" and terrain.trader is not None):
                return "East"

        # Otherwise fall back to the closest one
        return self.closest_trader() 



# vision classes
# focused: (only sees north and south)
class Focused(Cautious):
    def create_field_vision(self):
        super().create_field_vision()

        self.field_vision = [(terrain, move) for terrain, move in self.field_vision if move != "East"]


# keen eyed (sees nearby diagonal squares and more east)
class KeenEyed(Cautious):
    def create_field_vision(self):
        super().create_field_vision()

        self.add_square(1, -1, "NorthEast")
        self.add_square(1, 1, "SouthEast")
        self.add_square(2, 0, "East")


# farsight (sees farther than keen)
class FarSight(KeenEyed):
    def create_field_vision(self):
        super().create_field_vision()

        for dx, dy, move in [
            (0, -2, "North"), (0, 2, "South"),
            (1, -2, "NorthEast"), (1, 2, "SouthEast"),
            (2, -1, "NorthEast"), (2, 1, "SouthEast")
        ]:
            self.add_square(dx, dy, move)

