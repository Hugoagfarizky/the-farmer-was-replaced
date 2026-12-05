# Starts an underground leaderboard run for one of the mining scripts in this folder.
# Set BOARD to one of the names in BOARDS below and run this file. leaderboard_run() starts a timed
# simulation with the board's fixed starting conditions: everything unlocked, lots of power (except
# Pyramids, where the power has to come from the pyramids), and ground that keeps giving the board's
# resource, for example only clay layers on Rice. The "_Single" boards give one drone on an 8x8 farm,
# and every script picks its goal from max_drones(), so the same file works for both. Treasure_Map
# is always 8x8 with a single drone.
# A run only counts when the script stops by itself after reaching the goal, and the game repeats
# short runs until they cover 2 hours of simulated time, then uploads the average time.
# SPEEDUP is how fast the simulation starts. Runs with many drones may not reach it.
BOARD = "Rice"
SPEEDUP = 256

BOARDS = {
	"Ores": [Leaderboards.Ores, "mine_quartz"],
	"Ores_Single": [Leaderboards.Ores_Single, "mine_quartz"],
	"Treasure_Map": [Leaderboards.Treasure_Map, "mine_gold"],
	"Rice": [Leaderboards.Rice, "mine_rice"],
	"Rice_Single": [Leaderboards.Rice_Single, "mine_rice"],
	"Bamboo": [Leaderboards.Bamboo, "mine_bamboo"],
	"Bamboo_Single": [Leaderboards.Bamboo_Single, "mine_bamboo"],
	"Dynamite": [Leaderboards.Dynamite, "mine_dynamite"],
	"Dynamite_Single": [Leaderboards.Dynamite_Single, "mine_dynamite"],
	"Mushrooms": [Leaderboards.Mushrooms, "mine_mushroom"],
	"Mushrooms_Single": [Leaderboards.Mushrooms_Single, "mine_mushroom"],
	"Pyramids": [Leaderboards.Pyramids, "mine_power"],
	"Pyramids_Single": [Leaderboards.Pyramids_Single, "mine_power"],
}

if BOARD in BOARDS:
	pick = BOARDS[BOARD]
	print("Leaderboard run:", BOARD, "with", pick[1])
	leaderboard_run(pick[0], pick[1], SPEEDUP)
else:
	print("Unknown BOARD", BOARD, "- pick one of the names in BOARDS")
