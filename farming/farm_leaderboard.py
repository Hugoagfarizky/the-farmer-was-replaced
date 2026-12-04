# Starts a leaderboard run for one of the farming scripts in this folder.
# Set BOARD to one of the names in BOARDS below and run this file. leaderboard_run() starts a timed
# simulation with the board's fixed starting conditions: everything unlocked, the items the plant
# needs, and lots of power. The "_Single" boards give one drone on an 8x8 farm, and every script
# picks its goal from max_drones(), so the same file works for both. "Fastest_Reset" is the
# exception: it starts with nothing at all, and farm_reset buys its way back to the leaderboard.
# A run only counts when the script stops by itself after reaching the goal, and the game repeats
# short runs until they cover 2 hours of simulated time, then uploads the average time.
# SPEEDUP is how fast the simulation starts. Runs with many drones may not reach it.
BOARD = "Hay"
SPEEDUP = 256

BOARDS = {
	"Hay": [Leaderboards.Hay, "farm_hay"],
	"Hay_Single": [Leaderboards.Hay_Single, "farm_hay"],
	"Wood": [Leaderboards.Wood, "farm_wood"],
	"Wood_Single": [Leaderboards.Wood_Single, "farm_wood"],
	"Carrots": [Leaderboards.Carrots, "farm_carrot"],
	"Carrots_Single": [Leaderboards.Carrots_Single, "farm_carrot"],
	"Pumpkins": [Leaderboards.Pumpkins, "farm_pumpkin"],
	"Pumpkins_Single": [Leaderboards.Pumpkins_Single, "farm_pumpkin"],
	"Cactus": [Leaderboards.Cactus, "farm_cactus"],
	"Cactus_Single": [Leaderboards.Cactus_Single, "farm_cactus"],
	"Sunflowers": [Leaderboards.Sunflowers, "farm_sunflower"],
	"Sunflowers_Single": [Leaderboards.Sunflowers_Single, "farm_sunflower"],
	"Maze": [Leaderboards.Maze, "farm_maze"],
	"Maze_Single": [Leaderboards.Maze_Single, "farm_maze"],
	"Dinosaur": [Leaderboards.Dinosaur, "farm_dino"],
	"Fastest_Reset": [Leaderboards.Fastest_Reset, "farm_reset"],
}

if BOARD in BOARDS:
	pick = BOARDS[BOARD]
	print("Leaderboard run:", BOARD, "with", pick[1])
	leaderboard_run(pick[0], pick[1], SPEEDUP)
else:
	print("Unknown BOARD", BOARD, "- pick one of the names in BOARDS")
