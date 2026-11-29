# Achievement: Big Miner (mine 500,000 blocks).
# The Explosive Drill collects every block caught in its blast, which is far more than one dig.
# The main drone stands in the middle of the farm wearing the Explosive Drill and digs nonstop, which
# uses one dynamite per dig (the method from tmosest/TheFarmerWasReplaced, miner_master.py).
# Every other drone digs its own columns down to z -120 at the same time, and the farm is cleared
# whenever the drill gets deeper than z -400, until you stop it.
# Needs the Explosive Drill unlock and a stock of dynamite (mine_dynamite makes plenty).
n = get_world_size()
d = max_drones()

def column(k):
	change_hat(Hats.Mining_Hat)
	for c in range(k, n * n, d):
		x = c % n
		y = c // n
		for i in range((x - get_pos_x()) % n):
			move(East)
		for i in range((y - get_pos_y()) % n):
			move(North)
		while get_pos_z() > -120 and get_ground_type() != Grounds.Bedrock:
			dig()
	return 0

while True:
	clear()
	helpers = []
	for k in range(1, d):
		dr = spawn_drone(column, k)
		if dr != None:
			helpers.append(dr)
	for i in range(n // 2):
		move(East)
		move(North)
	change_hat(Hats.Explosive_Drill)
	while get_pos_z() > -400 and get_ground_type() != Grounds.Bedrock and num_items(Items.Dynamite) > 0:
		dig()
	change_hat(Hats.Mining_Hat)
	for dr in helpers:
		wait_for(dr)
	quick_print("blocks", num_items(Items.Block), "dynamite left", num_items(Items.Dynamite))
