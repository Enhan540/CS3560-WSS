import math
import random
from Item import Offer, RESOURCE_WORTH

class Brain():

    def __init__(self, vision, player=None):

        self.vision = vision
        self.player = player
    
    # Check if selected move is valid based on stats
    def move_check(self, move):
        
        x = self.player.position.x
        y = self.player.position.y      # gets current tile location

        # adjusts location based on move
        if move == "East":
            x += 1
        elif move == "North":
            y -= 1
        elif move == "South":
            y += 1
        elif move == "NorthEast":        # adding for the visionclasses
            x += 1
            y -= 1
        elif move == "SouthEast":        # adding for the visionclasses
            x += 1
            y += 1
        else:
            return False

        # check first if next position is inside the map
        if not (0 <= y < len(self.vision.ter_list) and 0 <= x < len(self.vision.ter_list[y])):
            return False
        # terrain = self.vision.ter_list[x][y] # get terrain of next square
        # terrian stored as [r][col] so I think its actually [y][x] instead of [x][y]
        terrain = self.vision.ter_list[y][x]


        # checks stats with movement costs
        return (self.player.current_strength >= terrain.movement_cost
                and self.player.current_food >= terrain.food_cost
                and self.player.current_water >= terrain.water_cost)

    # The Brain will change the current
    # position of the player
    def move_player(self, move):
        if not self.move_check(move):
            return

        # The move is east, then
        # move east
        if(move == "East"):

           self.player.position.x += 1
        
        # If move is north, then 
        # move north
        elif(move == "North"):

            self.player.position.y -= 1

        # If move is south, then
        # move south
        elif(move == "South"):

            self.player.position.y += 1

        elif move == "NorthEast":
            self.player.position.x += 1
            self.player.position.y -= 1

        elif move == "SouthEast":
            self.player.position.x += 1
            self.player.position.y += 1

        # As it enters the square
        # reduce the cost
        new_terrain = self.vision.ter_list[self.player.position.y][self.player.position.x]

        self.player.deduct_cost(new_terrain)

        # Also, as player enters, add the
        # bonuses of the terrain to
        # the player

        # Add food bonus
        new_terrain.item_bonus[0].add_food_bonus(self.player)

        # Add water bonus
        new_terrain.item_bonus[1].add_water_bonus(self.player)

        # Add gold bonus
        new_terrain.item_bonus[2].add_gold_bonus(self.player)



    # rest/recover strength
    def rest(self):
        x = self.player.position.x
        y = self.player.position.y
        terrain = self.vision.ter_list[y][x]

        self.player.current_strength = min(
            self.player.max_strength,
            self.player.current_strength + 2
        )

        self.player.current_food = max(
            0, self.player.current_food - (terrain.food_cost + 1) // 2
        )
        self.player.current_water = max(
            0, self.player.current_water - (terrain.water_cost + 1) // 2
        )

        print("Player rested!")
    
    # The scarcer of water and food (as a share of its max), or
    # None if both are at least half full
    def scarcest_need(self):

        water = self.player.current_water / self.player.max_water
        food = self.player.current_food / self.player.max_food

        if(min(water, food) >= 0.5):
            return None

        if(water <= food):
            return "water"

        return "food"

    # Trade gold for water or food with a trader on the current square
    def try_trade(self):

        x = self.player.position.x
        y = self.player.position.y
        trader = self.vision.ter_list[y][x].trader

        need = self.scarcest_need()

        if(trader is None or need is None or self.player.current_gold < 1):
            return False

        # Ask for a few units. Open with a low offer of gold and never
        # pay more than 1.6 times what the units are worth
        amount = max(1, min(5, getattr(self.player, "max_" + need)
                               - getattr(self.player, "current_" + need)))
        worth = amount * RESOURCE_WORTH[need]
        most_to_pay = worth * 1.6
        gold_offer = max(1, math.ceil(worth * 0.7))

        # Start a new negotiation
        trader.start_trade()

        for turn in range(5):

            # does not offer more than player's own price limit or more than it has
            gold_offer = min(gold_offer, self.player.current_gold, math.floor(most_to_pay))
            offer = Offer({"gold": gold_offer}, {need: amount})
            answer, counter = trader.respond(offer)

            if(answer == "accept"):
                offer.apply(self.player)
                print(f"Player traded {gold_offer} gold for {amount} {need}!")
                return True

            if(answer == "reject"):
                print("Trader walked away!")
                return False

            # The trader countered by asking for more gold
            asked = counter.give["gold"]

            if(asked > self.player.current_gold):
                return False

            if(asked <= most_to_pay):
                counter.apply(self.player)
                print(f"Player traded {asked} gold for {amount} {need}!")
                return True

            # Too expensive, so meet the trader halfway
            gold_offer = (gold_offer + asked + 1) // 2

        return False

    # Try east first, then other available moves
    def normal_move(self):
        if self.move_check("East"):
            return "East"

        move = self.vision.easiest_path()
        if self.move_check(move):
            return move

        for terrain, move in self.vision.field_vision:
            if self.move_check(move):
                return move

        return None

class Survival(Brain):

    def __init__(self, vision):

        super().__init__(vision)

    def make_move(self):
        low_stat = 15
        best_move = None

        # Trade first if standing on a trader and in need
        self.try_trade()

        # Look for water if water is running low
        if (self.player.current_water < low_stat and
                self.player.current_water <= self.player.current_food):

            best_move = self.vision.closest_water()

            if not self.move_check(best_move):
                best_move = self.vision.second_closest_water()

        # Look for food if food is running low
        elif self.player.current_food < low_stat:
            best_move = self.vision.closest_food()

            if not self.move_check(best_move):
                best_move = self.vision.second_closest_food()

        # Otherwise, try moving east or another square
        if not self.move_check(best_move):
            best_move = self.normal_move()

        # Rest if strength is low and food/water are available
        x = self.player.position.x
        y = self.player.position.y
        terrain = self.vision.ter_list[y][x]

        food_cost = (terrain.food_cost + 1) // 2
        water_cost = (terrain.water_cost + 1) // 2

        if (self.player.current_strength < 5 and
                self.player.current_food > food_cost and
                self.player.current_water > water_cost):
            self.rest()

        elif self.move_check(best_move):
            self.move_player(best_move)

        else:
            self.rest()


# greedy brain (looks for gold)
class Greedy(Brain):
    def make_move(self):
        
        move = self.vision.closest_gold()

        if not self.move_check(move):
            move = self.normal_move()

        if self.move_check(move):
            self.move_player(move)
        else:
            self.rest()

# random brain (picks any random valid move)
class Random(Brain):
    def make_move(self):
        moves = []

        # Find all affordable visible moves
        for terrain, move in self.vision.field_vision:
            if move not in moves and self.move_check(move):
                moves.append(move)

        # Allow eastward movement
        if self.move_check("East") and "East" not in moves:
            moves.append("East")

        if moves:
            self.move_player(random.choice(moves))
        else:
            self.rest()


