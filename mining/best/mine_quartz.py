# Fast quartz farm. Same code as progress_achievement/46_big_quartz_miner, plus the leaderboard goal.
# jump(Unlocks.Quartz) lands within 3 blocks of the quartz (it works once per run). Prospecting uses
# iron, so keep an iron stock from mine_iron.
#
# Same search as 14_quartz, run by every drone from its own spot spread across the farm, until the goal.
# Quartz grows in vertical needles in the lower part of Grounds.Rock and the hard dirt below it.
# prospect_quartz() costs 1 iron and returns the straight-line 3D distance to the closest quartz block.
# It returns None when no quartz is near, or when there is no iron to pay for it.
# Each drone digs down to the rock (here the jump already did that), then:
#   - standing on quartz or iron: dig it. The iron refills the stock that prospecting uses up.
#   - quartz in a neighboring tile: step onto it.
#   - otherwise: step one tile in the current heading and prospect again. If the distance went down,
#     stay there, otherwise step back and turn. Then dig one block.
# Digging removes the four neighboring blocks, so the tiles right next to the drone are always as deep
# as it is, and one step sideways never lands on a tall column. Tiles farther out cave in only once
# they stand more than their stability above the hole, so the drone keeps its steps to its neighbors.
# Without iron the drones can only dig straight down until they reach some, so run 10_iron_miner first
# for a stock of iron. The Ores leaderboard starts without iron, but its layers come as coal, then iron,
# then quartz, so digging down collects the iron on the way.
# Stops after mining 20,000 more quartz, the goal of the Ores leaderboard,
# which starts with none (4,000 on Ores_Single, which has a single drone).
goal = num_items(Items.Quartz) + 4000
if max_drones() > 1:
	goal = num_items(Items.Quartz) + 20000
clear()
jump(Unlocks.Quartz)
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

def quartz_next_to():
	for dr in dirs:
		if get_ground_type(dr) == Grounds.Quartz:
			return dr
	return None

def worker(x, y):
	change_hat(Hats.Mining_Hat)
	goto(x, y)
	# No digging down to the rock first: after the jump the drones already sit by the quartz,
	# which can be in the hard dirt below the rock.
	heading = 0
	while num_items(Items.Quartz) < goal:
		g = get_ground_type()
		if g == Grounds.Quartz or g == Grounds.Iron:
			dig()
			continue
		q = quartz_next_to()
		if q != None:
			move(q)
			continue
		dist = prospect_quartz()
		if dist == None:
			for i in range(5):
				dig()
			continue
		for t in range(4):
			move(dirs[heading])
			d2 = prospect_quartz()
			if d2 != None and d2 < dist:
				break
			move(dirs[(heading + 2) % 4])
			heading = (heading + 1) % 4
		dig()
	return True

# Drone k takes grid cell k. The main drone keeps cell 0 for itself, then waits for the others.
helpers = []
for k in range(1, d):
	dr = spawn_drone(worker, (k // grid) * space + space // 2, (k % grid) * space + space // 2)
	if dr != None:
		helpers.append(dr)
worker(space // 2, space // 2)
for dr in helpers:
	wait_for(dr)
