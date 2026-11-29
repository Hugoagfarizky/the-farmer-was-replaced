# Achievement: Treasure Map (use a map to find the treasure).
# A treasure map lies right under a layer of Grounds.Basalt. measure() on basalt gives the map's
# (x, y). measure() on the map gives the path as letters: N, E, S, W to move, D to dig down.
# Digging into the map starts the hunt, and the drone has to stay on the path the whole way.
# A chest (Entities.Underground_Treasure) then appears at the end, and harvesting it gives gold.
#
# Each round, until you stop it:
#   1. The farm is shrunk to 5x5 with set_world_size(5), and every column gets its own drone.
#      All of them dig down to the basalt at once, so the map's column is already open when its
#      position is known.
#   2. The drone standing over the map digs into it and follows the path letter by letter.
#      The first steps are logged, to check what the letters mean.
#   3. It harvests the chest, the farm is cleared, and the next round starts.
# Every round is written to output.txt.
set_world_size(5)
n = get_world_size()
d = max_drones()
if d > n * n:
	d = n * n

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

def key(x, y, z):
	return ((x + 1000) * 3000 + (y + 1000)) * 3000 + (z + 2000)

# Turns the map's letters into a route without loops: if the path comes back to a block it already
# visited, everything in between is skipped, because the drone can go straight on from there.
def route_of(path):
	xs = [0]
	ys = [0]
	zs = [0]
	for c in path:
		x = xs[len(xs) - 1]
		y = ys[len(ys) - 1]
		z = zs[len(zs) - 1]
		if c == "N":
			y += 1
		elif c == "S":
			y -= 1
		elif c == "E":
			x += 1
		elif c == "W":
			x -= 1
		elif c == "D":
			z -= 1
		xs.append(x)
		ys.append(y)
		zs.append(z)
	last = {}
	for i in range(len(xs)):
		last[key(xs[i], ys[i], zs[i])] = i
	route = []
	i = 0
	while i < len(path):
		j = last[key(xs[i], ys[i], zs[i])]
		if j > i:
			i = j
		else:
			route.append(path[i])
			i += 1
	return route

def step(c):
	if c == "N":
		move(North)
	elif c == "S":
		move(South)
	elif c == "E":
		move(East)
	elif c == "W":
		move(West)
	elif c == "D":
		dig()

# Follows the map letter by letter, exactly as written. The first 30 steps and the first step that
# leaves the path go to output.txt, to show what the letters mean in practice.
def hunt():
	while get_ground_type() != Grounds.Treasure_Map and get_ground_type() != Grounds.Bedrock:
		dig()
	path = measure()
	head = ""
	for i in range(len(path)):
		if i < 80:
			head = head + path[i]
	quick_print("  map path", len(path), "letters, starts", head)
	quick_print("  at map", get_pos_x(), get_pos_y(), "z", get_pos_z())
	dig()
	quick_print("  after digging the map", get_pos_x(), get_pos_y(), "z", get_pos_z(), get_ground_type())
	off = False
	for i in range(len(path)):
		step(path[i])
		g = get_ground_type()
		if i < 30:
			quick_print("   ", i, path[i], "->", get_pos_x(), get_pos_y(), "z", get_pos_z(), g)
		if not off and g != Grounds.Treasure_Path and g != Grounds.Treasure_Goal:
			off = True
			quick_print("  left the path at step", i, path[i], "->", get_pos_x(), get_pos_y(), "z", get_pos_z(), g)
	gold = num_items(Items.Gold)
	if get_entity_type() == Entities.Underground_Treasure:
		harvest()
		quick_print("  treasure found, gold gained", num_items(Items.Gold) - gold)
		return 1
	quick_print("  no treasure at the end, ground", get_ground_type(), "entity", get_entity_type())
	return 0

# Each drone digs its own columns down to the basalt. The one over the map does the hunt.
def worker(k):
	change_hat(Hats.Mining_Hat)
	found = 0
	for c in range(k, n * n, d):
		goto(c % n, c // n)
		while get_ground_type() != Grounds.Basalt and get_ground_type() != Grounds.Bedrock:
			dig()
		if get_ground_type() == Grounds.Basalt:
			m = measure()
			if m[0] == get_pos_x() and m[1] == get_pos_y():
				found += hunt()
	return found

rounds = 0
total = 0
while True:
	clear()
	rounds += 1
	drones = []
	for k in range(1, d):
		dr = spawn_drone(worker, k)
		if dr != None:
			drones.append(dr)
	got = worker(0)
	for dr in drones:
		got += wait_for(dr)
	total += got
	quick_print("round", rounds, "treasures", got, "total", total)
