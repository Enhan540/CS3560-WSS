extends Node

@onready var click_player: AudioStreamPlayer = AudioStreamPlayer.new()

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	add_child(click_player)
	click_player.stream = preload("res://Sounds/ui_stuff.mp3")

func play_click() -> void:
	click_player.play()
