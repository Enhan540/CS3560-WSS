class_name Brain
extends RefCounted

const OFFSETS := {
	"East": Vector2i(1, 0),
	"North": Vector2i(0, -1),
	"South": Vector2i(0, 1),
	"NorthEast": Vector2i(1, -1),
	"SouthEast": Vector2i(1, 1),
}

var vision: Vision
var player: Player
var world_map: Map
var last_action: String = ""
var previous_position: Vector2i = Vector2i(-1, -1)

func _init(p_vision: Vision = null, p_player: Player = null, p_map: Map = null) -> void:
	vision = p_vision
	player = p_player
	world_map = p_map

func move_check(move: String) -> bool:
	if player == null or world_map == null or not OFFSETS.has(move):
		return false

	var target: Vector2i = player.current_position + OFFSETS[move]
	if not world_map.is_in_bounds(target):
		return false

	var tile_data: TileData = world_map.get_cell_data(target)
	if tile_data == null:
		return false

	return (
		player.current_strength >= int(tile_data.get_custom_data("movement_cost"))
		and player.current_food >= int(tile_data.get_custom_data("food_cost"))
		and player.current_water >= int(tile_data.get_custom_data("water_cost"))
	)

func move_player(move: String) -> void:
	if not move_check(move):
		return

	previous_position = player.current_position
	last_action = "moved [color=yellow]" + move.to_upper() + "[/color]"

	var target: Vector2i = player.current_position + OFFSETS[move]
	player.set_grid_position(target)
	player.deduct_cost(world_map.get_cell_data(target))
	player.apply_tile_bonuses(world_map.get_tile_state(target), world_map.difficulty)

func _rest_costs() -> Vector2i:
	if world_map == null or player == null:
		return Vector2i.ZERO
	var terrain: TileData = world_map.get_cell_data(player.current_position)
	if terrain == null:
		return Vector2i.ZERO
	@warning_ignore("integer_division")
	var f_cost: int = (int(terrain.get_custom_data("food_cost")) + 1) / 2
	@warning_ignore("integer_division")
	var w_cost: int = (int(terrain.get_custom_data("water_cost")) + 1) / 2
	return Vector2i(f_cost, w_cost)

func can_afford_rest() -> bool:
	if player == null:
		return false
	if player.current_strength >= player.max_strength:
		return false
	var costs: Vector2i = _rest_costs()
	return player.current_food >= costs.x and player.current_water >= costs.y

func rest() -> void:
	if player == null:
		return

	last_action = "decided to [color=yellow]REST[/color]"

	var costs: Vector2i = _rest_costs()
	player.current_food = max(0, player.current_food - costs.x)
	player.current_water = max(0, player.current_water - costs.y)
	player.current_strength = min(player.max_strength, player.current_strength + 6)
	player._sync_and_notify()

func _is_backtrack(move: String) -> bool:
	if player == null or not OFFSETS.has(move):
		return false
	return (player.current_position + OFFSETS[move]) == previous_position

func normal_move() -> String:
	if vision != null:
		var path_move: String = vision.easiest_path()
		if path_move == "Rest":
			return "Rest"
		if move_check(path_move) and not _is_backtrack(path_move):
			return path_move

		# Prefer non-backtracking moves first
		for entry in vision.field_vision:
			var candidate: String = str(entry.get("move", ""))
			if move_check(candidate) and not _is_backtrack(candidate):
				return candidate

	if move_check("East"):
		return "East"

	# Allow backtracking only if there is no other valid move
	if vision != null:
		for entry in vision.field_vision:
			var candidate: String = str(entry.get("move", ""))
			if move_check(candidate):
				return candidate

	return ""

func _pick_from_pair(primary: String, secondary: String) -> String:
	for candidate in [primary, secondary]:
		if candidate == "Rest":
			return "Rest"
		if move_check(candidate):
			return candidate
	return ""


class Survival extends Brain:
	func _init(p_vision: Vision = null, p_player: Player = null, p_map: Map = null) -> void:
		super(p_vision, p_player, p_map)

	func make_move() -> void:
		if player == null or vision == null or world_map == null:
			return

		var low_stat: int = 25
		if player.current_strength < low_stat and can_afford_rest():
			rest()
			return

		var move: String = ""
		if player.current_water < low_stat and player.current_water <= player.current_food:
			move = _pick_from_pair(vision.closest_water(), vision.second_closest_water())
		elif player.current_food < low_stat:
			move = _pick_from_pair(vision.closest_food(), vision.second_closest_food())

		if move == "Rest" and can_afford_rest():
			rest()
			return

		if not move_check(move):
			move = normal_move()

		if move == "Rest" and can_afford_rest():
			rest()
		elif move_check(move):
			move_player(move)
		elif can_afford_rest():
			rest()


class Greedy extends Brain:
	func _init(p_vision: Vision = null, p_player: Player = null, p_map: Map = null) -> void:
		super(p_vision, p_player, p_map)

	func make_move() -> void:
		if player == null or vision == null:
			return

		var move: String = _pick_from_pair(vision.closest_gold(), vision.second_closest_gold())
		if move == "Rest" and can_afford_rest():
			rest()
			return

		if not move_check(move):
			move = normal_move()

		if move == "Rest" and can_afford_rest():
			rest()
		elif move_check(move):
			move_player(move)
		elif can_afford_rest():
			rest()


class RandomBrain extends Brain:
	func _init(p_vision: Vision = null, p_player: Player = null, p_map: Map = null) -> void:
		super(p_vision, p_player, p_map)

	func make_move() -> void:
		if player == null or vision == null:
			return

		# Rest if strength is critically low so RandomBrain can recover to keep exploring
		if player.current_strength < 10 and can_afford_rest():
			rest()
			return

		var moves: Array[String] = []
		for entry in vision.field_vision:
			var candidate: String = str(entry.get("move", ""))
			if move_check(candidate) and not moves.has(candidate):
				moves.append(candidate)

		if move_check("East") and not moves.has("East"):
			moves.append("East")

		if not moves.is_empty():
			move_player(moves.pick_random())
		elif can_afford_rest():
			rest()
