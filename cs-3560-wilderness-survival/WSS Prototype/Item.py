import math
import random

class Item():

    def __init__(self, difficulty, repeating):

        self.repeating = repeating
        self.difficulty = difficulty

        # This is to run the bonus one time
        # when repeating is false
        self.one_time = True

# Create value list for items so trader can make decisions; different traders have
# different margins...may adjust for difficulty to?
RESOURCE_WORTH = {"gold": 1.0, "food": 1.5, "water": 2.0}

# An offer is what the player gives and what the player gets,
# for example give={"gold": 3}, get={"water": 1}
class Offer:

    def __init__(self, give, get):

        # Makes dictionaries with each resource; fills in corresponding resources
        # with inputted dictionary resources, else fill value with 0

        # .get(key/value to get from input, default value if resource not listed in input)
        self.give = {r: give.get(r, 0) for r in RESOURCE_WORTH}
        self.get = {r: get.get(r, 0) for r in RESOURCE_WORTH}

    # Total worth of everything the player hands over
    def give_value(self):

        # multiplies number of resources by resource value; sums to get value of what
        # player is giving
        return sum(RESOURCE_WORTH[r] * self.give[r] for r in RESOURCE_WORTH)

    # Total worth of everything the player receives
    def get_value(self):

        # multiplies number of resources by resource value; sums to get value of what
        # player is getting
        return sum(RESOURCE_WORTH[r] * self.get[r] for r in RESOURCE_WORTH)

    # Make the trade happen: update the player's stats
    def apply(self, player):

        # Gold: receive minus pay
        player.current_gold += self.get["gold"] - self.give["gold"]

        # Water and food: same math, but capped at the player's max
        player.current_water = min(player.max_water,
            player.current_water + self.get["water"] - self.give["water"])
        player.current_food = min(player.max_food,
            player.current_food + self.get["food"] - self.give["food"])

class Trader(Item):

    # basic stats of a trader
    margin = 1.2    # essentially the ratio of value (in favor of) the trader would accept
    patience = 4

    def __init__(self, difficulty):

        # item always repeating
        super().__init__(difficulty, True)
        self.current_round = 0

    # used mainly for other functions
    def current_margin(self):
        return self.margin

    def start_trade(self):
        self.current_round = 0

    def respond(self, offer):
        #increment round count
        self.current_round += 1

        # minimum value of resources trader will accept
        wanted = offer.get_value() * self.current_margin() 

        # Player gave enough: accept
        if(offer.give_value() >= wanted):
            return ("accept", None)

        # Quit if the haggling went on too long, or nothing was offered
        if(self.current_round > self.patience or offer.give_value() == 0):
            return ("reject", None)

        # Counter by asking for more. The asking price starts 30% above
        # the minimum and falls to the minimum as rounds reach patience,
        # so a counter is never a loss for the trader
        asking = wanted * (1 + 0.3 * (self.patience - self.current_round) / self.patience)

        # How much to scale up the player's offer to reach that price
        factor = asking / offer.give_value()

        # Scale every resource the player gives, rounding up to whole units
        give = {r: math.ceil(amount * factor) for r, amount in offer.give.items()}

        # Same goods for the player, higher price
        return ("counter", Offer(give, offer.get))

# Reasonable margin and plenty of patience
class FairTrader(Trader):

    margin = 1.1
    patience = 5


# Wants a lot and gets mad quickly
class GreedyTrader(Trader):

    margin = 1.5
    patience = 2


# Changes its mind about the margin every round
class MoodyTrader(Trader):

    patience = 4

    # Overrides the base method: a fresh random margin each time asked
    def current_margin(self):

        return random.uniform(1.0, 1.6)

class Water(Item):

    def __init__(self, difficulty, water_bonus, repeating):
        
        super().__init__(difficulty, repeating)

        # Check if the decimal value of the bonus is
        # greater than 0.5. If so, then use ceil.
        # Otherwise, use floor
        water_bonus = water_bonus / difficulty.multiplier
        
        # % cuts the left integers. // cuts
        # the right integers based on the tenths
        # position
        if(water_bonus % 1 >= 0.5):
            self.water_bonus = math.ceil(water_bonus)
        else:
            self.water_bonus = math.floor(water_bonus)
        
        if(self.water_bonus == 0):
            self.repeating = False
            self.one_time = False


    def add_water_bonus(self, player):

        # If repeating is true, then continue
        if(self.repeating):
            pass

        # else if it is not repeating, but not yet
        # one time, then continue one time
        elif(self.one_time):
            self.one_time = False
        
        # else if it is not repeating and already
        # spent the one time, then return
        else:
            return

        # Assure that it can't get over its 
        # max stat
        if(player.current_water + self.water_bonus > player.max_water):
            player.current_water = player.max_water
            return

        # Otherwise, add the value as per usual
        player.current_water += self.water_bonus


class Food(Item):

    def __init__(self, difficulty, food_bonus, repeating):
        
        super().__init__(difficulty, repeating)

        food_bonus = food_bonus / difficulty.multiplier

        if(food_bonus % 1 >= 0.5):
            self.food_bonus = math.ceil(food_bonus)
        else:
            self.food_bonus = math.floor(food_bonus)

        if(self.food_bonus == 0):
            self.repeating = False
            self.one_time = False

    def add_food_bonus(self, player):

        # If repeating is true, then continue
        if(self.repeating):
            pass

        # else if it is not repeating, but not yet
        # one time, then continue one time
        elif(self.one_time):
            self.one_time = False
        
        # else if it is not repeating and already
        # spent the one time, then return
        else:
            return
        
        # Assure that it can't get over its 
        # max stat
        if(player.current_food + self.food_bonus > player.max_food):
            player.current_food = player.max_food
            return
        
        # Otherwise, add the value as per usual
        player.current_food += self.food_bonus

class Gold(Item):

    def __init__(self, difficulty, gold_bonus, repeating=False):
        
        super().__init__(difficulty, repeating)

        gold_bonus = gold_bonus / difficulty.multiplier

        if(gold_bonus % 1 >= 0.5):
            self.gold_bonus = math.ceil(gold_bonus)
        else:
            self.gold_bonus = math.floor(gold_bonus)

    def add_gold_bonus(self, player):

        # If repeating is true, then continue
        if(self.repeating):
            pass

        # else if it is not repeating, but not yet
        # one time, then continue one time
        elif(self.one_time):
            self.one_time = False
        
        # else if it is not repeating and already
        # spent the one time, then return
        else:
            return
        
        # Gold does not have a limit
        player.current_gold += self.gold_bonus