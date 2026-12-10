extends Control

# PLAY PRESSED
#	play the game (depends on settings)
func _on_play_pressed() -> void:
	UiPress.play_click()
	get_tree().change_scene_to_file("res://Scenes/main_game.tscn")

# SETTINGS PRESSED
#	go to settings menu
#	set map size, difficulty, vision, and brain
func _on_settings_pressed() -> void:
	UiPress.play_click()
	get_tree().change_scene_to_file("res://Scenes/Menus/settings.tscn")

# QUIT PRESSED
#	quit game
func _on_quit_pressed() -> void:
	UiPress.play_click()
	get_tree().quit()
