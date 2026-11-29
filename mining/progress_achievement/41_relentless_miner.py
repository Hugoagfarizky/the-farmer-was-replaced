# Achievement: Relentless Miner (reach an accumulated depth of 100,000).
# Accumulated depth adds up how far down the drones dig. The game doesn't say exactly how it counts,
# so this does what pays off either way: every drone digs the same column in the middle of the farm,
# like 39_deep_mining, so the column drops as fast as all of them together can dig. At z DEPTH the
# farm is cleared and a fresh column starts at the surface, because shallow blocks are the softest and
# dig the fastest. A round per DEPTH levels, until you stop it. Every round goes to output.txt.
clear()
n = get_world_size()
DEPTH = -120

def to_middle():
	for i in range(n // 2):
		move(East)
		move(North)

def drill():
	change_hat(Hats.Mining_Hat)
	to_middle()
	while get_pos_z() > DEPTH and get_ground_type() != Grounds.Bedrock:
		dig()
	return 0

rounds = 0
while True:
	helpers = []
	for k in range(1, max_drones()):
		dr = spawn_drone(drill)
		if dr != None:
			helpers.append(dr)
	drill()
	for dr in helpers:
		wait_for(dr)
	rounds += 1
	quick_print("round", rounds, "reached z", get_pos_z(), "depth so far", rounds * -DEPTH)
	clear()
