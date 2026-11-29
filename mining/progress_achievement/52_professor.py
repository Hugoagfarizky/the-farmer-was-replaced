# Achievement: Professor Pumpkin Paleontologist (mine 500,000 petrified pumpkins).
# Same code as 16_paleontologist, but it starts with jump(Unlocks.Petrified_Pumpkins), which lands within
# 3 blocks of the resource instead of digging down from the surface.
# Leave it running until the total is reached.
# The original description of 16_paleontologist follows.
#
# Petrified pumpkins sit in 3x3x3 or 5x5x5 cubes in the hard dirt under the rock layer,
# at about the same depth as quartz. There is no way to sense them from afar, so the drones dig until
# they hit one.
# Every drone digs its own column, spread across the farm, until you stop it:
#   - standing on a petrified pumpkin, iron, or quartz: dig it.
#   - petrified pumpkin in a neighboring tile: step onto it. Digging doesn't destroy the cube's blocks
#     next to the drone, so it can walk across each layer of the cube and mine all of it.
#   - otherwise: dig down.
clear()
jump(Unlocks.Petrified_Pumpkins)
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

def pumpkin_next_to():
	for dr in dirs:
		if get_ground_type(dr) == Grounds.Petrified_Pumpkin:
			return dr
	return None

def worker(x, y):
	change_hat(Hats.Mining_Hat)
	goto(x, y)
	while True:
		g = get_ground_type()
		if g == Grounds.Petrified_Pumpkin or g == Grounds.Iron or g == Grounds.Quartz:
			dig()
		else:
			dr = pumpkin_next_to()
			if dr != None:
				move(dr)
			else:
				dig()

# Drone k takes grid cell k. The main drone keeps cell 0 for itself.
for k in range(1, d):
	spawn_drone(worker, (k // grid) * space + space // 2, (k % grid) * space + space // 2)
worker(space // 2, space // 2)
