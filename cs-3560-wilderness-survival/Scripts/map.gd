class_name Map
extends Node2D

@onready var map: TileMapLayer = $TileMapLayer

# Dimensions
var width: int = 10
var height: int = 10

# Difficulty
var level := GameManager.difficulty
var difficulty := Difficulty.new(level)

var tile_states: Dictionary = {}

# READY
# sets width and height of the map, then generates tiles and states
func _ready() -> void:
	width = GameManager.map_width
	height = GameManager.map_height
	generate_map()

# GENERATE MAP
# generates a randomized map (width x height) and populates tile_states
func generate_map() -> void:
	tile_states.clear()
	var source_id: int = 0

	for y in range(height):
		for x in range(width):
			var coords := Vector2i(x, y)
			var atlas_x: int = choose_terrain(difficulty.multiplier)
			var atlas_coords := Vector2i(atlas_x, 0)
			map.set_cell(coords, source_id, atlas_coords)

			var tile_data: TileData = get_cell_data(coords)
			tile_states[coords] = _create_tile_state(tile_data, difficulty)
			print(tile_states[coords])
			var tempGold = tile_states[coords].get("gold_bonus",0)
			var tempWater = tile_states[coords].get("water_bonus",0)
			var tempFood = tile_states[coords].get("food_bonus",0)
			if tempFood == max(tempGold, max(tempWater, tempFood)):
				GameManager.foodLocations.append(coords)
			elif tempWater == max(tempGold, max(tempWater, tempFood)):
				GameManager.waterLocations.append(coords)
			elif tempGold == max(tempGold, max(tempWater, tempFood)):
				GameManager.goldLocations.append(coords)

# CHOOSE TERRAIN
# Random probability for the map
func choose_terrain(multiplier: float) -> int:
	var r := randf()
	if r > 0.55 * multiplier:
		return 1
	elif r > 0.50 * multiplier:
		return 2
	elif r > 0.45 * multiplier:
		return 5
	elif r > 0.40 * multiplier:
		return 4
	else:
		return 3

# IS IN BOUNDS
# Checks if coordinates are within bounds
func is_in_bounds(coords: Vector2i) -> bool:
	return coords.x >= 0 and coords.x < width and coords.y >= 0 and coords.y < height

# GET CELL DATA
# Reads TileData if in bounds
func get_cell_data(coords: Vector2i) -> TileData:
	if not is_in_bounds(coords):
		return null
	return map.get_cell_tile_data(coords)

# GET TILE STATE
# Reads the per-tile state dictionary (repeating rolls & one-time availability)
func get_tile_state(coords: Vector2i) -> Dictionary:
	if not is_in_bounds(coords):
		return {}

	if tile_states.has(coords) and not tile_states[coords].is_empty():
		return tile_states[coords]

	var tile_data: TileData = get_cell_data(coords)
	if tile_data == null:
		return {}

	var built_state: Dictionary = _create_tile_state(tile_data, difficulty)
	tile_states[coords] = built_state
	return built_state

# MAP TO LOCAL
# Exposes TileMapLayer local position conversion for world entities like Player
func map_to_local(coords: Vector2i) -> Vector2:
	return map.map_to_local(coords)

# CREATE TILE STATE
func _create_tile_state(tile_data: TileData, diff: Difficulty) -> Dictionary:
	if tile_data == null or diff == null:
		return {}

	var food_chance := float(tile_data.get_custom_data("food_repeat")) / diff.multiplier
	var water_chance := float(tile_data.get_custom_data("water_repeat")) / diff.multiplier

	return {
		"terrain": str(tile_data.get_custom_data("terrain")),
		"food_bonus": int(tile_data.get_custom_data("food_bonus")),
		"water_bonus": int(tile_data.get_custom_data("water_bonus")),
		"gold_bonus": int(tile_data.get_custom_data("gold_bonus")),
		"food_repeat": randf() < food_chance,
		"water_repeat": randf() < water_chance,
		"gold_repeat": false,
		"food_available": true,
		"water_available": true,
		"gold_available": true,
	}
