extends Node2D

# ONREADY VARIABLES
@onready var player: Node2D = $Player
@onready var map: TileMapLayer = $Map/TileMapLayer
@onready var fog: Node2D = $FogOfWar
@onready var resources: Node2D = $ResourceTiles
@onready var world_map: Map = $Map

# Difficulty
var level := GameManager.difficulty
var difficulty := Difficulty.new(level)

# Player grid position and simulation objects
var current_position: Vector2i
var vision: Vision
var brain: Brain
var is_finished: bool

# READY
func _ready() -> void:
	Dialogic.signal_event.connect(end_of_game)
	difficulty = Difficulty.new(GameManager.difficulty)

	# Initialize player stats and starting grid position
	player.init_stats(difficulty, world_map)
	current_position = player.current_position

	# Instantiate selected Vision and Brain from GameManager
	vision = _create_vision(GameManager.vision, world_map, player)
	brain = _create_brain(GameManager.brain, vision, player, world_map)

	# Connect simulation objects to player
	player.vision = vision
	player.brain = brain

	GameManager.path = [GameManager.current_position]
	fog.generate_fog()
	resources.generate_resources()
	
# UNHANDLED INPUT
func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		if event.keycode == KEY_ENTER or event.keycode == KEY_KP_ENTER:
			step_turn()
			get_viewport().set_input_as_handled()

# STEP TURN
# Executes a single simulation turn
func step_turn() -> void:
	if is_finished or player.is_dead():
		return

	vision.create_field_vision()
	brain.make_move()
	vision.reset_field_vision()

	current_position = player.current_position
	GameManager.path.append(GameManager.current_position)
	fog.generate_fog()
	resources.generate_resources()
	
	Dialogic.VAR.action_log = brain.last_action
	Dialogic.start("res://Dialogic/Timelines/turn_log.dtl")
	
	# Check win condition (reached rightmost column)
	if current_position.x >= world_map.width - 1:
		is_finished = true
		Dialogic.start("res://Dialogic/Timelines/won.dtl")
		return

	# Check loss condition
	if player.is_dead():
		is_finished = true
		player.death()
		Dialogic.start("res://Dialogic/Timelines/death.dtl")

# CREATE VISION
func _create_vision(vision_type: int, target_map: Map, target_player: Player) -> Vision:
	match vision_type:
		0:
			return Vision.Cautious.new(target_map, target_player)
		1:
			return Vision.KeenEyed.new(target_map, target_player)
		2:
			return Vision.FarSight.new(target_map, target_player)
		3:
			return Vision.Focused.new(target_map, target_player)
		_:
			return Vision.Cautious.new(target_map, target_player)

# CREATE BRAIN
#	creates brain depending on setting
func _create_brain(brain_type: int, target_vision: Vision, target_player: Player, target_map: Map) -> Brain:
	match brain_type:
		0:
			return Brain.Greedy.new(target_vision, target_player, target_map)
		1:
			return Brain.Survival.new(target_vision, target_player, target_map)
		2:
			return Brain.RandomBrain.new(target_vision, target_player, target_map)
		_:
			return Brain.Greedy.new(target_vision, target_player, target_map)

func end_of_game(game_over: String) -> void:
	get_tree().change_scene_to_file(game_over)
