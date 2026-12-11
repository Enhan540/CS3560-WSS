extends Node2D

var width: int = 10
var height: int = 10
var clear: Array[Vector2i]
@onready var resources: TileMapLayer = $TileMapLayer

func _ready() -> void:
	resources.clear()
	width = GameManager.map_width
	height = GameManager.map_height

func generate_resources() -> void:
	resources.clear()
	print(GameManager.foodLocations)
	print(GameManager.waterLocations)
	print(GameManager.goldLocations)
	for y in range(height):
		for x in range(width):
			#food
			if GameManager.foodLocations.any(func(n): return n == Vector2i(x,y)):
				resources.set_cell(Vector2i(x,y), 0, Vector2i(0,0))
			#water
			elif GameManager.waterLocations.any(func(n): return n == Vector2i(x,y)):
				resources.set_cell(Vector2i(x,y), 0, Vector2i(1,0))
			#gold
			elif GameManager.goldLocations.any(func(n): return n == Vector2i(x,y)):
				resources.set_cell(Vector2i(x,y), 0, Vector2i(2,0))
