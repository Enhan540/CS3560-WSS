class Difficulty():

    def __init__(self, level):

        # significantly lowered starting stats to make game actually hard
        if(level == 1):
            self.multiplier = 0.6
            self.max_strength, self.max_water, self.max_food = 40, 28, 26
        elif(level == 2):
            self.multiplier = 1.0
            self.max_strength, self.max_water, self.max_food = 38, 26, 24
        elif(level == 3):
            self.multiplier = 1.3
            self.max_strength, self.max_water, self.max_food = 36, 24, 22
        else:
            self.multiplier = 1.7
            self.max_strength, self.max_water, self.max_food = 34, 22, 20

        