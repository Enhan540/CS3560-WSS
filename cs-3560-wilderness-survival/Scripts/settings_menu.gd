extends Control

@onready var map_width_box: SpinBox = $VBoxContainer/MapSize/HBoxContainer/Width
@onready var map_height_box: SpinBox = $VBoxContainer/MapSize/HBoxContainer/Height
@onready var difficulty_option: OptionButton = $VBoxContainer/Difficulty
@onready var vision_option: OptionButton = $VBoxContainer/Vision
@onready var brain_option: OptionButton = $VBoxContainer/Brain

# READY
#	set selected options
func _ready() -> void:
	map_width_box.value = GameManager.map_width
	map_height_box.value = GameManager.map_height
	GameManager.map_size = Vector2i(GameManager.map_width, GameManager.map_height)
	difficulty_option.select(GameManager.difficulty)
	vision_option.select(GameManager.vision)
	brain_option.select(GameManager.brain)

# ON WIDTH VALUE CHANGED
#	sets width of map
func _on_width_value_changed(value: float) -> void:
	$Click.play()
	GameManager.map_width = value

# ON HEIGHT VALUE CHANGED
#	sets height of map
func _on_height_value_changed(value: float) -> void:
	$Click.play()
	GameManager.map_height = value

# ON DIFFICULTY ITEM SELECTED
#	sets difficulty
func _on_difficulty_item_selected(index: int) -> void:
	$Click.play()
	GameManager.difficulty = difficulty_option.get_item_index(index)

# ON VISION ITEM SELECTED
#	sets vision type
func _on_vision_item_selected(index: int) -> void:
	UiPress.play_click()
	GameManager.vision = vision_option.get_item_index(index)

# ON BRAIN ITEM SELECTED
#	sets brain type
func _on_brain_item_selected(index: int) -> void:
	UiPress.play_click()
	GameManager.brain = brain_option.get_item_index(index)

# ON EXIT PRESSED
#	returns to main menu
func _on_exit_pressed() -> void:
	UiPress.play_click()
	get_tree().change_scene_to_file("res://Scenes/Menus/mainMenu.tscn")
