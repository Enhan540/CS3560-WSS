extends Node

# SETTINGS
var map_size: Vector2i = Vector2i(10, 10)
var map_width: int = 10
var map_height: int = 10
var difficulty: int = 1
var vision: int = 0
var brain: int = 0

# PLAYER STATS
var current_strength: int
var current_food: int
var current_water: int
var current_gold: int
var current_position: Vector2i
var path: Array[Vector2i]
var goldLocations: Array[Vector2i]
var waterLocations: Array[Vector2i]
var foodLocations: Array[Vector2i]
