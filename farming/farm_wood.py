# Wood: trees on a checkerboard with bushes between them, plus polyculture companions.
# A tree's growing time doubles for each tree right next to it, so the trees never touch along an edge,
# and the tiles between them grow bushes, which also give wood. Companions asked for by
# get_companion() are planted where they are wanted, even a tree between trees: the polyculture
# multiplier is at least 5x, while each neighboring tree only doubles a tree's growing time.
# Stops at the leaderboard goal: 10 billion with drones, 500 million with a single drone.
clear()
n = get_world_size()
goal = 500000000
if max_drones() > 1:
	goal = 10000000000

def crop_at(x, y):
	if (x + y) % 2 == 0:
		return Entities.Tree
	return Entities.Bush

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

# Carrots need soil, and grass only grows on grassland. till() switches between the two.
def set_ground(crop):
	soil = get_ground_type() == Grounds.Soil
	if (crop == Entities.Carrot and not soil) or (crop == Entities.Grass and soil):
		till()

def make_route(x0, x1, y0, y1):
	route = []
	up = True
	for x in range(x0, x1):
		if up:
			for y in range(y0, y1):
				route.append((x, y))
		else:
			for k in range(y1 - y0):
				route.append((x, y1 - 1 - k))
		up = not up
	return route

# Each drone walks its block in a snake, over and over. Two dicts track the companions:
#   wanted[tile]  = the plant some neighbor wants on that tile,
#   partner[tile] = the tile whose companion this tile's plant is waiting for.
# On every tile:
#   - a wanted tile gets the wanted plant (once the old one is grown or gone) and is left alone
#     until the plant that asked for it is harvested.
#   - any other tile gets its own crop, and is harvested once it is grown. Harvesting frees the
#     companion it had, and the new plant asks for a companion of its own. Only companions inside
#     the drone's own block are taken, so two drones never plant over each other.
def worker(x0, x1, y0, y1):
	wanted = {}
	partner = {}
	route = make_route(x0, x1, y0, y1)
	while num_items(Items.Wood) < goal:
		for pos in route:
			goto(pos[0], pos[1])
			crop = crop_at(pos[0], pos[1])
			e = get_entity_type()
			if pos in wanted:
				t = wanted[pos]
				if e != t and (e == None or e == Entities.Grass or can_harvest()):
					if pos in partner:
						wanted.pop(partner[pos])
						partner.pop(pos)
					harvest()
					set_ground(t)
					plant(t)
				continue
			if e != crop:
				if e == None or can_harvest():
					harvest()
					set_ground(crop)
					plant(crop)
				else:
					continue
			elif can_harvest():
				harvest()
				if pos in partner:
					wanted.pop(partner[pos])
					partner.pop(pos)
				# Grass grows back on its own.
				if crop != Entities.Grass:
					plant(crop)
			if pos not in partner:
				c = get_companion()
				if c != None:
					t, target = c
					tx, ty = target
					if tx >= x0 and tx < x1 and ty >= y0 and ty < y1 and target not in wanted:
						wanted[target] = t
						partner[pos] = target
	return True

# Split the farm into a grid of blocks, as close to square as the drone count allows.
d = max_drones()
rows = 1
while (rows + 1) * (rows + 1) <= d:
	rows += 1
while d % rows != 0:
	rows -= 1
cols = d // rows

drones = []
for i in range(cols):
	for j in range(rows):
		if i > 0 or j > 0:
			h = spawn_drone(worker, i * n // cols, (i + 1) * n // cols, j * n // rows, (j + 1) * n // rows)
			if h != None:
				drones.append(h)
worker(0, n // cols, 0, n // rows)
for h in drones:
	wait_for(h)
