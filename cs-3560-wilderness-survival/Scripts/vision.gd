class_name Vision
extends RefCounted

const MAX_COST := 999999999

var world_map: Map
var player: Player

func _init(p_map: Map = null, p_player: Player = null) -> void:
	world_map = p_map
	player = p_player

func create_field_vision() -> void:
	pass

func reset_field_vision() -> void:
	pass

func closest_food() -> String:
	return "None"

func closest_water() -> String:
	return "None"

func closest_gold() -> String:
	return "None"

func closest_trader() -> String:
	return "None"

func easiest_path() -> String:
	return "None"

func second_closest_food() -> String:
	return "East"

func second_closest_water() -> String:
	return "East"

func second_closest_gold() -> String:
	return "East"

func second_closest_trader() -> String:
	return "East"


class Cautious extends Vision:
	var field_vision: Array[Dictionary] = []

	func _init(p_map: Map = null, p_player: Player = null) -> void:
		super(p_map, p_player)

	func create_field_vision() -> void:
		reset_field_vision()
		_add_offsets([
			{ "dx": 0, "dy": -1, "move": "North" },
			{ "dx": 1, "dy": 0,  "move": "East" },
			{ "dx": 0, "dy": 1,  "move": "South" },
		])

	func reset_field_vision() -> void:
		field_vision.clear()

	func _add_offsets(offsets: Array[Dictionary]) -> void:
		if world_map == null or player == null:
			return
		for sq in offsets:
			var target: Vector2i = player.current_position + Vector2i(int(sq["dx"]), int(sq["dy"]))
			if not world_map.is_in_bounds(target):
				continue
			var tile_data: TileData = world_map.get_cell_data(target)
			if tile_data == null:
				continue
			var tile_state: Dictionary = world_map.get_tile_state(target)
			if tile_state.is_empty():
				tile_state = {
					"terrain": str(tile_data.get_custom_data("terrain")),
					"food_bonus": int(tile_data.get_custom_data("food_bonus")),
					"water_bonus": int(tile_data.get_custom_data("water_bonus")),
					"gold_bonus": int(tile_data.get_custom_data("gold_bonus")),
					"food_repeating": false,
					"water_repeating": false,
					"gold_repeating": false,
					"food_available": true,
					"water_available": true,
					"gold_available": true,
				}
			field_vision.append({
				"coords": target,
				"move": str(sq["move"]),
				"data": tile_data,
				"state": tile_state,
			})

	func _has_resource(state: Dictionary, prefix: String) -> bool:
		var amount: int = int(state.get(prefix + "_bonus", 0))
		if amount <= 0:
			return false
		var is_repeating: bool = bool(state.get(prefix + "_repeating", false))
		var is_available: bool = bool(state.get(prefix + "_available", true))
		return is_repeating or is_available

	func _cost(entry: Dictionary) -> int:
		var data: TileData = entry["data"]
		return int(data.get_custom_data("movement_cost"))

	func _apply_strength_check(move: String) -> String:
		if move == "None" or player == null:
			return move
		for entry in field_vision:
			if str(entry.get("move", "")) == move:
				var cost: int = _cost(entry)
				if cost > player.current_strength or player.current_strength <= 10:
					return "Rest"
		return move

	func _find_resource_move(prefix: String, prefer_east: bool = false) -> String:
		var best_cost: int = MAX_COST
		var best_move: String = "None"
		var east_move: String = "None"

		for entry in field_vision:
			var state: Dictionary = entry.get("state", {})
			if not _has_resource(state, prefix):
				continue
			var move: String = str(entry.get("move", ""))
			var cost: int = _cost(entry)
			if move == "East" and east_move == "None":
				east_move = move
			if cost < best_cost or (cost == best_cost and move == "East"):
				best_cost = cost
				best_move = move

		if prefer_east and best_move == "None" and east_move != "None":
			best_move = east_move

		return _apply_strength_check(best_move)

	func closest_food() -> String:
		return _find_resource_move("food", false)

	func closest_water() -> String:
		return _find_resource_move("water", false)

	func closest_gold() -> String:
		return _find_resource_move("gold", false)

	func second_closest_food() -> String:
		return _find_resource_move("food", true)

	func second_closest_water() -> String:
		return _find_resource_move("water", true)

	func second_closest_gold() -> String:
		return _find_resource_move("gold", true)

	func easiest_path() -> String:
		var best_cost: int = MAX_COST
		var best_move: String = "None"
		for entry in field_vision:
			var move: String = str(entry.get("move", ""))
			var cost: int = _cost(entry)
			if cost < best_cost or (cost == best_cost and move == "East"):
				best_cost = cost
				best_move = move
		return _apply_strength_check(best_move)


class Focused extends Cautious:
	func _init(p_map: Map = null, p_player: Player = null) -> void:
		super(p_map, p_player)

	func create_field_vision() -> void:
		super.create_field_vision()
		var filtered: Array[Dictionary] = []
		for entry in field_vision:
			if str(entry.get("move", "")) != "East":
				filtered.append(entry)
		field_vision = filtered


class KeenEyed extends Cautious:
	func _init(p_map: Map = null, p_player: Player = null) -> void:
		super(p_map, p_player)

	func create_field_vision() -> void:
		super.create_field_vision()
		_add_offsets([
			{ "dx": 1, "dy": -1, "move": "NorthEast" },
			{ "dx": 1, "dy": 1,  "move": "SouthEast" },
			{ "dx": 2, "dy": 0,  "move": "East" },
		])


class FarSight extends KeenEyed:
	func _init(p_map: Map = null, p_player: Player = null) -> void:
		super(p_map, p_player)

	func create_field_vision() -> void:
		super.create_field_vision()
		_add_offsets([
			{ "dx": 0, "dy": -2, "move": "North" },
			{ "dx": 0, "dy": 2,  "move": "South" },
			{ "dx": 1, "dy": -2, "move": "NorthEast" },
			{ "dx": 1, "dy": 2,  "move": "SouthEast" },
			{ "dx": 2, "dy": -1, "move": "NorthEast" },
			{ "dx": 2, "dy": 1,  "move": "SouthEast" },
		])
