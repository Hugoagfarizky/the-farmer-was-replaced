# Fastest Reset: starts from a single farm plot with nothing unlocked and nothing in stock, and buys
# its way up to Unlocks.Leaderboard, which costs 2,000,000 bones and 1,000,000 gold.
# Run it with farm_leaderboard (BOARD = "Fastest_Reset"). On a normal save it does nothing, because
# everything in PLAN is already unlocked there.
#
# How it works:
#   - PLAN lists the unlocks to buy in order, each with the level to reach. buy() reads the price
#     with get_cost() and farms whatever is missing, so the plan never hard-codes a price.
#   - collect(item, amount) farms one item until there is enough of it. Making an item can use up
#     others (carrots are planted with hay and wood, pumpkins with carrots, cactus with pumpkins,
#     dinosaur apples with cactus, mazes with weird substance), so prices are paid in RANK order:
#     the item that uses up others is collected first.
#   - Hay, wood and carrots: every drone walks its own columns, harvesting what's grown and planting
#     the crop again. Wood is trees on a checkerboard (a tree next to a tree grows slower) with
#     bushes between them.
#   - Pumpkins: one giant pumpkin over the whole farm. Cactus: plant the farm, sort rows and then
#     columns, and one harvest takes every cactus.
#   - Weird substance: a cactus round with infected cactus, since an infected plant turns half its
#     harvest into weird substance. Weird substance on a plant toggles the infection of the plant and
#     the plants next to it, so one dose on every tile where (x + 2y) % 5 == 0 infects the whole farm.
#     Before there is any weird substance, fertilizer infects a single plant instead. If infected
#     cactus turns out to give no weird substance, it switches to fertilized trees.
#   - Gold: one maze per drone, each reused up to 300 times. Bones: one dinosaur that fills the farm
#     along a loop through every tile (the same way as farm_dino).
#   - Power: once sunflowers are unlocked, a sunflower round tops up the power whenever it runs low,
#     because power makes the drones twice as fast.
#
# Before the farm is a square (Expand 2), only the commands every program has are used: harvest,
# plant and move. get_pos_x(), get_entity_type() and the like come with Senses, which the plan
# buys before Expand 2. In a simulation it is usually already unlocked, and then buy() skips it.

PLAN = [
	[Unlocks.Expand, 1], [Unlocks.Plant, 1], [Unlocks.Speed, 1], [Unlocks.Speed, 2],
	[Unlocks.Senses, 1], [Unlocks.Expand, 2], [Unlocks.Carrots, 1], [Unlocks.Trees, 1],
	[Unlocks.Watering, 1], [Unlocks.Speed, 3], [Unlocks.Grass, 2], [Unlocks.Trees, 2],
	[Unlocks.Grass, 3], [Unlocks.Trees, 3], [Unlocks.Expand, 3], [Unlocks.Carrots, 2],
	[Unlocks.Carrots, 3], [Unlocks.Watering, 2], [Unlocks.Speed, 4], [Unlocks.Watering, 3],
	[Unlocks.Fertilizer, 1], [Unlocks.Expand, 4], [Unlocks.Sunflowers, 1], [Unlocks.Watering, 4],
	[Unlocks.Grass, 4], [Unlocks.Speed, 5], [Unlocks.Pumpkins, 1], [Unlocks.Expand, 5],
	[Unlocks.Carrots, 4], [Unlocks.Pumpkins, 2], [Unlocks.Cactus, 1], [Unlocks.Mazes, 1],
	[Unlocks.Megafarm, 1], [Unlocks.Megafarm, 2], [Unlocks.Pumpkins, 3], [Unlocks.Fertilizer, 2],
	[Unlocks.Trees, 4], [Unlocks.Watering, 5], [Unlocks.Expand, 6], [Unlocks.Megafarm, 3],
	[Unlocks.Carrots, 5], [Unlocks.Watering, 6], [Unlocks.Pumpkins, 4], [Unlocks.Pumpkins, 5],
	[Unlocks.Expand, 7], [Unlocks.Cactus, 2], [Unlocks.Mazes, 2], [Unlocks.Mazes, 3],
	[Unlocks.Megafarm, 4], [Unlocks.Cactus, 3], [Unlocks.Mazes, 4], [Unlocks.Hats, 1],
	[Unlocks.Dinosaurs, 1], [Unlocks.Dinosaurs, 2], [Unlocks.Dinosaurs, 3], [Unlocks.Dinosaurs, 4],
	[Unlocks.Dinosaurs, 5], [Unlocks.Leaderboard, 1],
]

RANK = [Items.Bone, Items.Gold, Items.Weird_Substance, Items.Cactus, Items.Pumpkin, Items.Carrot,
	Items.Wood, Items.Hay]
SOIL_CROPS = [Entities.Carrot, Entities.Pumpkin, Entities.Cactus, Entities.Sunflower]
MOVES = [(North, 0, 1, South), (East, 1, 0, West), (South, 0, -1, North), (West, -1, 0, East)]
# A maze is at least this wide, so a dose of weird substance pays enough gold.
MIN_MAZE = 5
# cactus_weird: tries left before infected cactus counts as not working.
# powering: True while a sunflower round runs, so it doesn't start another one for its own carrots.
STATE = {"cactus_weird": 2, "powering": False}

# ---------- Basics ----------

def drones():
	if num_unlocked(Unlocks.Megafarm) == 0:
		return 1
	return max_drones()

# The farm is 1x1 at first and a 1x3 column after Expand 1. From Expand 2 on it is a square.
def full_mode():
	return num_unlocked(Unlocks.Expand) >= 2

def tiles():
	e = num_unlocked(Unlocks.Expand)
	if e == 0:
		return 1
	if e == 1:
		return 3
	n = get_world_size()
	return n * n

def dist(a, b):
	if a > b:
		return a - b
	return b - a

def goto(x, y):
	n = get_world_size()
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

# Every tile of columns x0..x1-1, up one column and down the next.
def snake(x0, x1, n):
	route = []
	up = True
	for x in range(x0, x1):
		for k in range(n):
			if up:
				route.append((x, k))
			else:
				route.append((x, n - 1 - k))
		up = not up
	return route

# Runs job(a, b, x0, x1) on every drone, each with its own share of the columns, and returns the
# list of what each one returned.
def split(job, a, b):
	n = get_world_size()
	d = drones()
	if d > n:
		d = n
	handles = []
	extra = []
	for i in range(1, d):
		h = spawn_drone(job, a, b, i * n // d, (i + 1) * n // d)
		if h == None:
			extra.append(i)
		else:
			handles.append(h)
	results = [job(a, b, 0, n // d)]
	for i in extra:
		results.append(job(a, b, i * n // d, (i + 1) * n // d))
	for h in handles:
		results.append(wait_for(h))
	return results

# Runs job(a, b) with a = alist[i] and b = blist[i] on drone i.
def run_all(job, alist, blist):
	handles = []
	extra = []
	for i in range(1, len(alist)):
		h = spawn_drone(job, alist[i], blist[i])
		if h == None:
			extra.append(i)
		else:
			handles.append(h)
	results = [job(alist[0], blist[0])]
	for i in extra:
		results.append(job(alist[i], blist[i]))
	for h in handles:
		results.append(wait_for(h))
	return results

def afford(entity):
	c = get_cost(entity)
	for it in c:
		if num_items(it) < c[it]:
			return False
	return True

# Waits on the tile until its plant is grown. Gives up on an empty tile, which never grows.
def wait_grown():
	spins = 0
	while not can_harvest():
		if get_entity_type() == None:
			return False
		spins += 1
	return True

def water():
	if num_unlocked(Unlocks.Watering) > 0 and num_items(Items.Water) >= 1 and get_water() < 0.5:
		use_item(Items.Water)

# ---------- Buying ----------

def buy(u, lvl):
	while num_unlocked(u) < lvl:
		cost = get_cost(u)
		if cost == None or len(cost) == 0:
			return False
		for it in RANK:
			if it in cost:
				collect(it, cost[it])
		unlock(u)
	return True

# Collects enough of what it costs to plant count of entity.
def seed(entity, count):
	c = get_cost(entity)
	for it in RANK:
		if it in c:
			collect(it, c[it] * count)

def collect(item, amount):
	while num_items(item) < amount:
		keep_power()
		if item == Items.Hay or item == Items.Wood:
			if item == Items.Wood:
				buy(Unlocks.Plant, 1)
			farm(item, amount)
		elif item == Items.Carrot:
			buy(Unlocks.Carrots, 1)
			seed(Entities.Carrot, tiles() * 2)
			farm(item, amount)
		elif item == Items.Pumpkin:
			buy(Unlocks.Pumpkins, 1)
			farm_pumpkin()
		elif item == Items.Cactus:
			buy(Unlocks.Cactus, 1)
			cactus_round(False)
		elif item == Items.Weird_Substance:
			buy(Unlocks.Fertilizer, 1)
			farm_weird(amount)
		elif item == Items.Gold:
			buy(Unlocks.Mazes, 1)
			farm_gold(amount)
		elif item == Items.Bone:
			buy(Unlocks.Hats, 1)
			buy(Unlocks.Dinosaurs, 1)
			farm_bone(amount)
		else:
			return False
	return True

# ---------- Hay, wood, carrots ----------

def crop_for(item, x, y):
	if item == Items.Hay:
		return Entities.Grass
	if item == Items.Carrot:
		return Entities.Carrot
	# Wood, and weird substance from fertilized trees.
	if num_unlocked(Unlocks.Trees) > 0 and (x + y) % 2 == 0:
		return Entities.Tree
	return Entities.Bush

# Makes the tile under the drone grow want: harvests it when it's grown, clears anything else, and
# plants again. Grass grows back by itself on grassland.
def tend(want):
	e = get_entity_type()
	if e == want:
		if not can_harvest():
			return
		harvest()
	elif e != None:
		harvest()
	soil = get_ground_type() == Grounds.Soil
	if want in SOIL_CROPS:
		if not soil:
			till()
	elif want == Entities.Grass:
		if soil:
			till()
		if get_entity_type() != None:
			return
	plant(want)
	if want != Entities.Grass and want != Entities.Cactus:
		water()

# One drone's columns, over and over, until there is enough of item or the seeds run out.
def lane(item, goal, x0, x1):
	route = snake(x0, x1, get_world_size())
	while num_items(item) < goal:
		for p in route:
			goto(p[0], p[1])
			want = crop_for(item, p[0], p[1])
			if not afford(want):
				return False
			tend(want)
			if item == Items.Weird_Substance and num_items(Items.Fertilizer) >= 1:
				if get_entity_type() != None and not can_harvest():
					use_item(Items.Fertilizer)
	return True

# Before Expand 2 there is no get_entity_type(), so this only harvests what's grown and plants
# again. On the 1x1 plot there is no move() yet, and before Speed 1 no can_harvest().
def early(item, goal):
	h = 1
	if num_unlocked(Unlocks.Expand) == 1:
		h = 3
	want = crop_for(item, 0, 0)
	while num_items(item) < goal:
		for i in range(h):
			if num_unlocked(Unlocks.Speed) == 0:
				harvest()
			elif can_harvest():
				harvest()
				if want != Entities.Grass:
					plant(want)
			elif want != Entities.Grass:
				plant(want)
			if h > 1:
				move(North)

def farm(item, goal):
	if full_mode():
		split(lane, item, goal)
	else:
		early(item, goal)

# ---------- Pumpkins ----------

# Plants this drone's columns and keeps replanting dead pumpkins until every one is grown.
def pumpkin_lane(a, b, x0, x1):
	pending = snake(x0, x1, get_world_size())
	while len(pending) > 0:
		still = []
		for p in pending:
			goto(p[0], p[1])
			e = get_entity_type()
			if e == Entities.Pumpkin:
				if not can_harvest():
					still.append(p)
			else:
				if not afford(Entities.Pumpkin):
					return False
				if e != None and e != Entities.Dead_Pumpkin:
					harvest()
				if get_ground_type() != Grounds.Soil:
					till()
				plant(Entities.Pumpkin)
				water()
				still.append(p)
		pending = still
	return True

# The grown pumpkins merge into one giant, and harvesting any part of it takes all of it.
def farm_pumpkin():
	seed(Entities.Pumpkin, tiles() * 3 // 2)
	split(pumpkin_lane, None, None)
	harvest()

# ---------- Cactus ----------

# Runs job(a, b) on every drone, each with its own band of rows (or columns).
def bands(job):
	n = get_world_size()
	d = drones()
	if d > n:
		d = n
	alist = []
	blist = []
	for i in range(d):
		alist.append(i * n // d)
		blist.append((i + 1) * n // d)
	return run_all(job, alist, blist)

def cactus_plant(a, b):
	n = get_world_size()
	for y in range(a, b):
		goto(0, y)
		for x in range(n):
			if get_entity_type() != None:
				harvest()
			if get_ground_type() != Grounds.Soil:
				till()
			plant(Entities.Cactus)
			move(East)
	return True

# A cocktail shaker sort along one line: a pass forward and a pass back, swapping neighbors that
# are out of order. Everything past the last swap is already in place, so each pass stops there.
def sort_line(fwd, back):
	n = get_world_size()
	lo = 0
	hi = n - 1
	pos = 0
	while lo < hi:
		last = lo
		while pos < hi:
			if measure(fwd) < measure():
				swap(fwd)
				last = pos
			move(fwd)
			pos += 1
		hi = last
		last = hi
		while pos > lo:
			if measure(back) > measure():
				swap(back)
				last = pos
			move(back)
			pos -= 1
		lo = last
	while pos > 0:
		move(back)
		pos -= 1

def sort_rows(a, b):
	for y in range(a, b):
		goto(0, y)
		sort_line(East, West)
	return True

def sort_columns(a, b):
	for x in range(a, b):
		goto(x, 0)
		sort_line(North, South)
	return True

# One dose on every tile where (x + 2y) % 5 == 0 toggles each tile at most once. Without weird
# substance, fertilizer infects just the one plant.
def infect(a, b):
	n = get_world_size()
	for y in range(a, b):
		for x in range(n):
			if (x + 2 * y) % 5 == 0:
				goto(x, y)
				if num_items(Items.Weird_Substance) >= 1:
					use_item(Items.Weird_Substance)
				elif num_items(Items.Fertilizer) >= 1:
					use_item(Items.Fertilizer)
	return True

# A farm sorted by rows and then by columns stays sorted both ways, so one harvest in the corner
# takes every cactus and pays their number squared.
def cactus_round(infected):
	n = get_world_size()
	seed(Entities.Cactus, n * n + n)
	bands(cactus_plant)
	bands(sort_rows)
	bands(sort_columns)
	if infected:
		bands(infect)
	goto(0, 0)
	wait_grown()
	harvest()

# ---------- Weird substance ----------

def farm_weird(goal):
	have = num_items(Items.Weird_Substance)
	if have < 1 and num_items(Items.Fertilizer) < 1:
		# Nothing to infect with yet: fertilized trees until the first weird substance.
		farm(Items.Weird_Substance, have + 1)
	elif num_unlocked(Unlocks.Cactus) > 0 and get_world_size() >= 6 and STATE["cactus_weird"] > 0:
		cactus_round(True)
		if num_items(Items.Weird_Substance) <= have:
			STATE["cactus_weird"] -= 1
	else:
		farm(Items.Weird_Substance, goal)

# ---------- Gold ----------

def open_moves(known, x, y):
	if (x, y) not in known:
		found = []
		for m in MOVES:
			if can_move(m[0]):
				found.append(m)
		known[(x, y)] = found
	return known[(x, y)]

# Walls only disappear when the treasure moves, so a route through tiles walked before stays open.
def walk_known(known, tx, ty):
	start = (get_pos_x(), get_pos_y())
	came = {start: None}
	queue = [start]
	i = 0
	while i < len(queue) and (tx, ty) not in came:
		p = queue[i]
		i += 1
		if p in known:
			for m in known[p]:
				q = (p[0] + m[1], p[1] + m[2])
				if q not in came:
					came[q] = (p, m[0])
					queue.append(q)
	if (tx, ty) not in came:
		return False
	path = []
	p = (tx, ty)
	while came[p] != None:
		path.append(came[p][1])
		p = came[p][0]
	for k in range(len(path)):
		move(path[len(path) - 1 - k])
	return True

# Depth-first search that tries the open side closest to the treasure first, and backs up along its
# own trail at dead ends.
def search(known, tx, ty):
	seen = {(get_pos_x(), get_pos_y()): True}
	back = []
	while get_pos_x() != tx or get_pos_y() != ty:
		x = get_pos_x()
		y = get_pos_y()
		best = None
		best_dist = 9999
		for m in open_moves(known, x, y):
			nx = x + m[1]
			ny = y + m[2]
			if (nx, ny) not in seen:
				dd = dist(tx, nx) + dist(ty, ny)
				if dd < best_dist:
					best = m
					best_dist = dd
		if best != None:
			move(best[0])
			seen[(x + best[1], y + best[2])] = True
			back.append(best[3])
		elif len(back) > 0:
			move(back.pop())
		else:
			return False
	return True

# One maze around (cx, cy), reused until the treasure has moved 300 times, the gold goal is met,
# or the weird substance runs out.
def run_maze(center, info):
	sub = info[0]
	goal = info[1]
	goto(center[0], center[1])
	harvest()
	plant(Entities.Bush)
	if not use_item(Items.Weird_Substance, sub):
		harvest()
		return False
	known = {}
	moved = 0
	while True:
		target = measure()
		if target == None:
			harvest()
			return False
		tx, ty = target
		if not walk_known(known, tx, ty) and not search(known, tx, ty):
			harvest()
			return False
		if moved >= 300 or num_items(Items.Gold) >= goal or num_items(Items.Weird_Substance) < sub:
			harvest()
			return True
		use_item(Items.Weird_Substance, sub)
		moved += 1

def maze_worker(center, info):
	while num_items(Items.Gold) < info[1] and num_items(Items.Weird_Substance) >= info[0]:
		if not run_maze(center, info):
			return False
	return True

# Splits the farm into g x g mazes, one per drone. A treasure pays the maze's area and a dose costs
# its side, so bigger mazes pay more gold per weird substance, but more mazes run at once.
def farm_gold(goal):
	n = get_world_size()
	d = drones()
	g = 1
	while (g + 1) * (g + 1) <= d and n // (g + 1) >= MIN_MAZE:
		g += 1
	side = n // g
	lv = 2 ** (num_unlocked(Unlocks.Mazes) - 1)
	sub = side * lv
	value = side * side * lv
	left = goal - num_items(Items.Gold)
	collect(Items.Weird_Substance, sub * (left // value + 2 * g * g))
	clear()
	centers = []
	infos = []
	for i in range(g):
		for j in range(g):
			centers.append((i * side + side // 2, j * side + side // 2))
			infos.append([sub, goal])
	run_all(maze_worker, centers, infos)

# ---------- Bones ----------

# order[(x, y)] is the tile's place on a loop through every tile: up column 0, a snake through the
# other columns, and back along row 0. It needs an even farm side.
def make_order(k):
	total = k * k
	result = {}
	for x in range(k):
		for y in range(k):
			if x == 0:
				result[(x, y)] = y
			elif y == 0:
				result[(x, y)] = total - x
			elif x % 2 == 1:
				result[(x, y)] = k + (x - 1) * (k - 1) + (k - 1 - y)
			else:
				result[(x, y)] = k + (x - 1) * (k - 1) + (y - 1)
	return result

# One move along the loop toward the apple at loop place a. body holds the loop places under the
# tail, oldest first. A shortcut is taken only if it doesn't pass the apple and keeps clear of the tail.
def dino_step(a, body, grew, order, k):
	total = k * k
	x = get_pos_x()
	y = get_pos_y()
	h = order[(x, y)]
	reach = (a - h) % total
	room = total
	if len(body) > 0:
		room = (body[0] - h) % total
	best = None
	best_d = 0
	for m in MOVES:
		nx = x + m[1]
		ny = y + m[2]
		if nx >= 0 and nx < k and ny >= 0 and ny < k:
			dd = (order[(nx, ny)] - h) % total
			if dd > best_d and dd <= reach and (dd == 1 or dd < room - 30):
				best = m[0]
				best_d = dd
	if best == None or not move(best):
		return False
	body.append(h)
	if not grew:
		body.pop(0)
	return True

# Eats apples until the tail is length long, then takes the hat off to harvest the tail.
def grow(length, order, k):
	eaten = 0
	body = []
	grew = False
	change_hat(Hats.Dinosaur_Hat)
	target = measure()
	while eaten < length and target != None:
		a = order[target]
		while get_pos_x() != target[0] or get_pos_y() != target[1]:
			if not dino_step(a, body, grew, order, k):
				change_hat(Hats.Straw_Hat)
				return eaten
			grew = False
		eaten += 1
		grew = True
		target = measure()
	dino_step((order[(get_pos_x(), get_pos_y())] + 1) % (k * k), body, grew, order, k)
	change_hat(Hats.Straw_Hat)
	return eaten

# A tail of length L pays L * L bones, doubled for each Dinosaurs upgrade, so this grows only as
# long a tail as the goal still needs.
def farm_bone(goal):
	k = get_world_size()
	mult = 2 ** (num_unlocked(Unlocks.Dinosaurs) - 1)
	need = goal - num_items(Items.Bone)
	length = 1
	while length < k * k - 2 and length * length * mult < need:
		length += 1
	apple = get_cost(Entities.Apple)
	for it in RANK:
		if it in apple:
			collect(it, apple[it] * (length + 10))
	clear()
	grow(length, make_order(k), k)

# ---------- Power ----------

def sun_plant(a, b, x0, x1):
	found = []
	for p in snake(x0, x1, get_world_size()):
		goto(p[0], p[1])
		if get_entity_type() != Entities.Sunflower:
			if get_entity_type() != None:
				harvest()
			if get_ground_type() != Grounds.Soil:
				till()
			plant(Entities.Sunflower)
		found.append((p[0], p[1], measure()))
	return found

def sun_cut(spots, petals):
	for s in spots:
		if s[2] == petals:
			goto(s[0], s[1])
			wait_grown()
			harvest()
	return True

# Plants sunflowers everywhere, then harvests them from the most petals down, all drones together.
# Each one harvested while it has the most petals pays 8x, as long as 10 sunflowers are left.
def power_round():
	STATE["powering"] = True
	seed(Entities.Sunflower, tiles())
	found = split(sun_plant, None, None)
	left = 0
	count = {}
	for spots in found:
		for s in spots:
			if s[2] != None:
				left += 1
				if s[2] in count:
					count[s[2]] += 1
				else:
					count[s[2]] = 1
	p = 15
	while p >= 7:
		if p in count:
			if left - count[p] < 9:
				break
			levels = []
			for spots in found:
				levels.append(p)
			run_all(sun_cut, found, levels)
			left -= count[p]
		p -= 1
	STATE["powering"] = False

def keep_power():
	if STATE["powering"] or num_unlocked(Unlocks.Sunflowers) == 0 or num_unlocked(Unlocks.Expand) < 3:
		return
	if num_items(Items.Power) < 40 * drones() + 40:
		power_round()

# ---------- Run ----------

for step in PLAN:
	buy(step[0], step[1])
