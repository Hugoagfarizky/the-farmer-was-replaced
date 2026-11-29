# Achievement: Miner (mine 1,000 blocks).
# Every drone wears the mining helmet and digs its own column, spread evenly across the farm,
# until you stop it. Digging destroys the four neighboring blocks without giving anything for them,
# so the columns are kept apart and no drone digs into a hole another drone made.
clear()
n = get_world_size()
d = max_drones()
grid = 1
while grid * grid < d:
	grid += 1
space = n // grid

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

def worker(x, y):
	change_hat(Hats.Mining_Hat)
	goto(x, y)
	while True:
		dig()

# Drone k takes grid cell k. The main drone keeps cell 0 for itself.
for k in range(1, d):
	spawn_drone(worker, (k // grid) * space + space // 2, (k % grid) * space + space // 2)
worker(space // 2, space // 2)
