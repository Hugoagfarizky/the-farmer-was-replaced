# Achievement: Relentless Miner (reach an accumulated depth of 100,000).
# Accumulated depth adds up how far down the drones dig. Shallow blocks dig fastest, since blocks
# get harder with depth, so every drone digs many columns down to z -120 instead of one deep shaft.
# Each round every column of the farm is dug to -120, split across all drones, then the farm is
# cleared and it starts again, until you stop it.
clear()
n = get_world_size()
d = max_drones()
spots = n * n
DEPTH = -120

def column(k):
	change_hat(Hats.Mining_Hat)
	for c in range(k, spots, d):
		x = c % n
		y = c // n
		dx = (x - get_pos_x()) % n
		for i in range(dx):
			move(East)
		dy = (y - get_pos_y()) % n
		for i in range(dy):
			move(North)
		while get_pos_z() > DEPTH and get_ground_type() != Grounds.Bedrock:
			dig()
	return 0

rounds = 0
while True:
	helpers = []
	for k in range(1, d):
		dr = spawn_drone(column, k)
		if dr != None:
			helpers.append(dr)
	column(0)
	for dr in helpers:
		wait_for(dr)
	rounds += 1
	quick_print("round", rounds, "done")
	clear()
