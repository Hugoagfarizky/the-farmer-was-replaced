# Achievement: Big Iron Miner (mine 500,000 iron).
# Same code as 10_iron_miner, but it starts with jump(Unlocks.Iron), which lands within 3 blocks of
# the resource instead of digging down from the surface. Leave it running until the total is reached.
# The original description of 10_iron_miner follows.
#
# Every drone starts in its own spot spread across the farm and runs the same loop as 9_prospector,
# until you stop it:
#   - iron or coal under the drone: dig it, to collect it.
#   - iron in one of the four neighboring tiles: move onto it, no prospecting needed.
#   - otherwise, with coal: prospect_iron() and take the step toward the closest iron.
#     None means the iron is straight below (or none is in range), so dig down.
#   - otherwise, without coal: just dig down, checking the neighbors on the way.
# Each prospect costs 1 coal, so a stock of coal from 7_coal_miner helps. Iron veins also extend
# downward, and all blocks of a vein touch each other directly, so the next ore is often right below
# or right beside the drone.
clear()
jump(Unlocks.Iron)
n = get_world_size()
d = max_drones()
grid = 1
while grid * grid < d:
	grid += 1
space = n // grid
dirs = [North, East, South, West]

def goto(x, y):
	dx = (x - get_pos_x()) % n
	if dx > n // 2:
		for i in range(n - dx):
			move(West)
	else:
		for i in range(dx):
			move(East)
	dy = (y - get_pos_y()) % n
	if dy > n // 2:
		for i in range(n - dy):
			move(South)
	else:
		for i in range(dy):
			move(North)

def iron_next_to():
	for dr in dirs:
		if get_ground_type(dr) == Grounds.Iron:
			return dr
	return None

def worker(x, y):
	change_hat(Hats.Mining_Hat)
	goto(x, y)
	while True:
		g = get_ground_type()
		if g == Grounds.Iron or g == Grounds.Coal:
			dig()
		else:
			dr = iron_next_to()
			if dr == None and num_items(Items.Coal) > 0:
				dr = prospect_iron()
			if dr == None:
				dig()
			else:
				move(dr)

# Drone k takes grid cell k. The main drone keeps cell 0 for itself.
for k in range(1, d):
	spawn_drone(worker, (k // grid) * space + space // 2, (k % grid) * space + space // 2)
worker(space // 2, space // 2)
