class_name Player
extends Node2D

# MAX VARIABLES
var max_strength: int
var max_food: int
var max_water: int

# CURRENT VARIABLES
var current_strength: int
var current_food: int
var current_water: int
var current_gold: int
var current_position: Vector2i

# WORLD VARIABLES
var brain: Brain
var vision: Vision
var world_map: Map
var difficulty: Difficulty

signal stats_changed()

# INIT STATS
#	sets initial stats and places player on starting tile
func init_stats(diff: Difficulty, map: Map) -> void:
	difficulty = diff
	world_map = map
	
	max_strength = diff.max_strength
	max_water = diff.max_water
	max_food = diff.max_food

	current_strength = max_strength
	current_water = max_water
	current_food = max_food
	current_gold = 0
	
	var middle = floor(GameManager.map_height/2)
	set_grid_position(Vector2i(0, middle))
	
	_sync_and_notify()

# SET GRID POSITION
#	update position
func set_grid_position(new_tile: Vector2i) -> void:
	current_position = new_tile
	if world_map != null:
		global_position = world_map.map_to_local(current_position)
	GameManager.current_position = current_position

# DEDUCT COST
# Deducts movement, water, and food costs for the given tile data
func deduct_cost(tile_data: TileData) -> void:
	if tile_data == null:
		return

	current_strength = max(0, current_strength - int(tile_data.get_custom_data("movement_cost")))
	current_water = max(0, current_water - int(tile_data.get_custom_data("water_cost")))
	current_food = max(0, current_food - int(tile_data.get_custom_data("food_cost")))

	_sync_and_notify()

# APPLY TILE BONUSES
#	add water, food, or gold costs for the given tile data
func apply_tile_bonuses(tile_state: Dictionary, diff: Difficulty) -> void:
	print("apply_tile_bonuses pos:", current_position, " | state:", tile_state, " | diff:", diff)
	if tile_state.is_empty() or diff == null:
		return

	current_food = _apply_capped_bonus(current_food, max_food, tile_state, "food_bonus", diff)
	current_water = _apply_capped_bonus(current_water, max_water, tile_state, "water_bonus", diff)

	if _can_claim_bonus(tile_state, "gold"):
		var gold_amount := _scaled_bonus(float(tile_state.get("gold_bonus", 0)), diff.multiplier)
		current_gold += gold_amount

	_sync_and_notify()

# IS DEAD
#	checks if player is dead
func is_dead() -> bool:
	return current_water <= 0 or current_food <= 0

func death() -> void:
	$AnimatedSprite2D.play("death")

# CAN CLAIM BONUS
func _can_claim_bonus(tile_state: Dictionary, prefix: String) -> bool:
	var is_repeating: bool = bool(tile_state.get(prefix + "_repeating", false))
	var available: bool = bool(tile_state.get(prefix + "_available", true))

	if is_repeating:
		return true
	if available:
		tile_state[prefix + "_available"] = false
		return true
	return false

# APPLY CAPPED BONUS
func _apply_capped_bonus(
	current_val: int,
	max_val: int,
	tile_state: Dictionary,
	prefix: String,
	diff: Difficulty
) -> int:
	if not _can_claim_bonus(tile_state, prefix):
		return current_val
	var bonus := _scaled_bonus(float(tile_state.get(prefix + "_bonus", 0)), diff.multiplier)
	return min(max_val, current_val + bonus)

# SCALED BONUS
func _scaled_bonus(base_value: float, multiplier: float) -> int:
	if base_value <= 0.0:
		return 0
	var adjusted := base_value / multiplier
	var frac := fmod(adjusted, 1.0)
	return int(ceil(adjusted)) if frac >= 0.5 else int(floor(adjusted))

# SYNC AND NOTIFY
func _sync_and_notify() -> void:
	GameManager.current_strength = current_strength
	GameManager.current_water = current_water
	GameManager.current_food = current_food
	GameManager.current_gold = current_gold
	GameManager.current_position = current_position
	stats_changed.emit()
