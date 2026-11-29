# Fast block farm. Every dig pays one block, and blocks get harder the deeper they are, so the
# drones only dig shallow columns and the farm is cleared to start again at the surface.
# Each round, until you stop it:
#   - with the Explosive Drill unlocked and dynamite in stock, the main drone wears it in the middle
#     of the farm. Every drill dig uses one dynamite and collects every block caught in the blast,
#     which is far more than one dig (the method from tmosest/TheFarmerWasReplaced, miner_master.py).
#     It digs down to z -400, or until the dynamite runs out.
#   - every other drone, and the main drone too when there is no drill, digs its own spread of
#     columns down to z DEPTH. A dig also destroys the four neighbors without paying for them, so
#     columns next to a dug one are already low, and the drones skip over them quickly.
# Every round's block count goes to output.txt.
n = get_world_size()
d = max_drones()
DEPTH = -40

def column(k, step):
	change_hat(Hats.Mining_Hat)
	for c in range(k, n * n, step):
		x = c % n
		y = c // n
		for i in range((x - get_pos_x()) % n):
			move(East)
		for i in range((y - get_pos_y()) % n):
			move(North)
		while get_pos_z() > DEPTH and get_ground_type() != Grounds.Bedrock:
			dig()
	return 0

rounds = 0
while True:
	clear()
	rounds += 1
	start = num_items(Items.Block)
	drill = num_unlocked(Unlocks.Explosive_Drill) > 0 and num_items(Items.Dynamite) > 0
	# With the drill, the main drone drills and the helpers share all the columns.
	# Without it, the main drone takes a share of the columns too.
	workers = d - 1
	if not drill:
		workers = d
	helpers = []
	for k in range(1, d):
		dr = spawn_drone(column, k - 1, workers)
		if dr != None:
			helpers.append(dr)
	if drill:
		for i in range(n // 2):
			move(East)
			move(North)
		change_hat(Hats.Explosive_Drill)
		while get_pos_z() > -400 and get_ground_type() != Grounds.Bedrock and num_items(Items.Dynamite) > 0:
			dig()
		change_hat(Hats.Mining_Hat)
	else:
		column(d - 1, workers)
	for dr in helpers:
		wait_for(dr)
	quick_print("round", rounds, "blocks gained", num_items(Items.Block) - start, "dynamite left", num_items(Items.Dynamite))
