extends Node2D

var width: int = 10
var height: int = 10
var clear: Array[Vector2i]
@onready var fog: TileMapLayer = $TileMapLayer

func _ready() -> void:
	fog.clear()
	width = GameManager.map_width
	height = GameManager.map_height
	#cautious
	if GameManager.vision == 0:
		clear = [Vector2i(0,0), Vector2i(0,1), Vector2i(0,-1), Vector2i(1,0)]
	#keeneye
	elif GameManager.vision == 1:
		clear = [Vector2i(0,0), Vector2i(0,1), Vector2i(0,-1), Vector2i(1,0), Vector2i(2,0), Vector2i(1,-1), Vector2i(1,1)]
	##farsight
	elif GameManager.vision == 2:
		clear = [Vector2i(0,0), Vector2i(0,1), Vector2i(0,-1), Vector2i(1,0), Vector2i(2,0), Vector2i(1,-1), Vector2i(1,1), Vector2i(0,2), Vector2i(0,-2), Vector2i(1,2), Vector2i(1,-2), Vector2i(2,1), Vector2i(2,-1)]
	##focuesd
	elif GameManager.vision == 3:
		clear = [Vector2i(0,0), Vector2i(1,0), Vector2i(1,-1), Vector2i(1,1)]

func generate_fog() -> void:
	fog.clear()
	for y in range(height):
		for x in range(width):
			if GameManager.path.any(func(n): return n == Vector2i(x,y)):
				fog.set_cell(Vector2i(x,y), 0, Vector2i(0,0))
			elif clear.any(func(n): return (n+GameManager.current_position) == Vector2i(x,y)):
				continue
			else:
				#print("fog")
				fog.set_cell(Vector2i(x,y), 0, Vector2i(1,0))
