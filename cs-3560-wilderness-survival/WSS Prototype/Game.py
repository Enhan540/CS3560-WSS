from Map import Map
import Terrain
from Difficulty import Difficulty
import random
import Vision
import Brain
import Item

# Continuously, ask the user for the difficulty
while(True):

    # Ask the user for the difficulty
    difficulty = input("What is the preferred difficulty?\n" \
    "(easy/normal/medium/hard): ").lower()

    # Check if easy, normal, medium, or hard
    if(difficulty == "easy"):
        difficulty = Difficulty(1)
        break
    elif(difficulty == "normal"):
        difficulty = Difficulty(2)
        break
    elif(difficulty == "medium"):
        difficulty = Difficulty(3)
        break
    elif(difficulty == "hard"):
        difficulty = Difficulty(4)
        break

# Ask the user for the width and height of the map
width = int(input("What should the width of the map be?: "))
height = int(input("What should the height of the map be?: "))

# Width tells how many columns and heights tells how
# many rows
ter_list = [[None] * width for _ in range(height)]

# Initiate a random probability of the map. For 
# example, easy should mostly be plains or hard
# should mostly be swamp or desert
for i in range(height):

    for j in range(width):

        # The easier the difficulty, the higher the chance
        # to initiate the topmost terrain
        if(random.random() > 0.55 * difficulty.multiplier):
            ter_list[i][j] = (Terrain.Plains(difficulty))
        elif(random.random() > 0.50 * difficulty.multiplier):
            ter_list[i][j] = (Terrain.Forest(difficulty))
        elif(random.random() > 0.45 * difficulty.multiplier):
            ter_list[i][j] = (Terrain.Desert(difficulty))
        elif(random.random() > 0.40 * difficulty.multiplier):
            ter_list[i][j] = (Terrain.Swamp(difficulty))
        else:
            ter_list[i][j] = (Terrain.Mountain(difficulty))

# Place a few traders. The harder the difficulty, the fewer there are
trader_types = [Item.FairTrader, Item.GreedyTrader, Item.MoodyTrader]

# Visit every tile
for i in range(height):

    for j in range(width):

        # Each tile has a chance of getting a trader. Dividing by the
        # difficulty multiplier makes hard maps have fewer of them
        if(random.random() < 0.06 / difficulty.multiplier):

            # Pick one of the three trader kinds at random and create it
            ter_list[i][j].trader = random.choice(trader_types)(difficulty)

# Ask the user for the vision
# vision = input("What kind of vision should the player have? "
#                 "(Cautious): ")

# Ask the user for the brain
# brain = input("What kind of brain should the player have? "
#                 "(Survival): ")

# Create the vision sample
vision = Vision.Cautious(ter_list)

# Create brain sample
brain = Brain.Survival(vision)

# Assign the map
wss_map = Map(width, height, difficulty, brain=brain, vision=vision, ter_list=ter_list)

# Continously go through the loop
while(True):

    # Generate the map
    wss_map.generate_map()

    # Create the player's field vision
    wss_map.player.vision.create_field_vision()

    # Print out the player's status
    wss_map.player.status()

    # Ask the user first if they want to continue
    user_input = str(input("Continue? (y/n): "))

    if(user_input == "n"):
        wss_map.player.vision.reset_field_vision()
        break
    elif(user_input == "y"):
        pass
    else:
        continue

    # Let the player move
    wss_map.player.brain.make_move()

    # Reset the field vision
    wss_map.player.vision.reset_field_vision()

    # Check if the player made it to
    # the other side
    if(wss_map.check_win_condition()):

        wss_map.generate_map()
        print("Player made it to the East!")
        break

    # checks if player should be dead
    if(wss_map.player.is_dead()):
        
        # ends game
        wss_map.generate_map()
        print("Player ran out of water or food")
        break


# Game ends
print("Game ends!")
