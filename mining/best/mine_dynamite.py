# Fast dynamite farm. The Minesweeper solver from 30_disposal_spec, started with a jump.
# A dynamite stratum is Minesweeper: digging a dud shows the soot under it, and measure() on the soot
# counts the live dynamite among its 8 neighbors. Every dud pays some dynamite, and a solved stratum
# also pays the number of fully uncovered live blocks, squared. Runs until the goal:
#   1. jump(Unlocks.Dynamite) lands right above a dynamite stratum (it works once per run).
#   2. All drones dig shafts and level the farm down to the dynamite, never into it.
#   3. One drone works out which tiles are safe from the soot numbers, and every drone digs the safe
#      tiles at once. When stuck it lists every placement that fits, and guesses the least risky tile
#      only when nothing is certain.
#   4. Solved or blown up, the drones carry on down to the next stratum.
# Every round's result goes to output.txt.
# Stops after making 10,000,000 more dynamite, the goal of the Dynamite leaderboard,
# which starts with none (100,000 on Dynamite_Single, which has a single drone).
goal = num_items(Items.Dynamite) + 100000
if max_drones() > 1:
	goal = num_items(Items.Dynamite) + 10000000
n = get_world_size()
N = n * n
d = max_drones()
if d > n:
	d = n
h = n // d

def band_rows(k):
	if d == 1:
		return n
	if k == d - 1:
		return n - h * (d - 1)
	return h

# Phase 1: lower the farm to the next dynamite stratum.
# Every stratum counts, at any depth.
limit = 0

def star(x, y):
	return (x % n + 2 * (y % n)) % 5 == 0

# A tile digs if it is a plus center, or if no center covers it because the pattern doesn't
# wrap cleanly around the edge of the farm.
def is_center(x, y):
	if star(x, y):
		return True
	if star(x + 1, y) or star(x - 1, y) or star(x, y + 1) or star(x, y - 1):
		return False
	return True

# Returns 1 when the drone dug, 0 when it left the tile alone.
def lower_tile():
	g = get_ground_type()
	if g == Grounds.Dynamite:
		if get_pos_z() > limit:
			dig()
			return 1
		return 0
	if g == Grounds.Soot or is_center(get_pos_x(), get_pos_y()):
		dig()
		return 1
	return 0

def lower_band(y0, rows):
	change_hat(Hats.Mining_Hat)
	for i in range(y0):
		move(North)
	dug = 1
	passes = 0
	while dug > 0:
		dug = 0
		for r in range(rows):
			for i in range(n):
				dug += lower_tile()
				move(East)
			move(North)
		for r in range(rows):
			move(South)
		passes += 1
		if y0 == 0 and passes % 25 == 0:
			quick_print("  lowering, pass", passes, "z", get_pos_z())
	for r in range(y0):
		move(South)
	return True

# Shafts first: digging straight down needs no walking, and the land between shafts caves in
# on its own, which removes blocks for free. A shaft stops on dynamite at -600 or lower.
def shaft_goto(x, y):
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

def dig_shafts(k):
	change_hat(Hats.Mining_Hat)
	spot = 0
	for y in range(0, n, 4):
		for x in range(0, n, 4):
			if spot % d == k:
				shaft_goto(x, y)
				while (get_ground_type() != Grounds.Dynamite or get_pos_z() > limit) and get_ground_type() != Grounds.Bedrock:
					dig()
				if k == 0:
					quick_print("  shaft", x, y, "reached z", get_pos_z())
			spot += 1
	shaft_goto(0, 0)
	return True

def lower_farm():
	drones = []
	for k in range(1, d):
		dr = spawn_drone(dig_shafts, k)
		if dr != None:
			drones.append(dr)
	dig_shafts(0)
	for dr in drones:
		wait_for(dr)
	quick_print("  shafts done, leveling the rest")
	drones = []
	for k in range(1, d):
		dr = spawn_drone(lower_band, k * h, band_rows(k))
		if dr != None:
			drones.append(dr)
	lower_band(0, band_rows(0))
	for dr in drones:
		wait_for(dr)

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

# Phase 2: Minesweeper on the dynamite layer.
# state: 0 unknown, 1 dug (its soot number is known), 2 live, 3 known safe but not dug yet.
# The soot counts are assumed not to wrap around the farm edge. If an edge tile ever counts more
# live neighbors than it has inside the farm, the counts do wrap, and the neighbor lists switch over.
wrap = [False]

def neighbors(i):
	x = i % n
	y = i // n
	out = []
	for dy in [-1, 0, 1]:
		for dx in [-1, 0, 1]:
			if dx != 0 or dy != 0:
				nx = x + dx
				ny = y + dy
				if wrap[0]:
					out.append((ny % n) * n + nx % n)
				elif nx >= 0 and nx < n and ny >= 0 and ny < n:
					out.append(ny * n + nx)
	return out

def build_nb():
	nb = []
	for i in range(N):
		nb.append(neighbors(i))
	return nb

def unknowns(i, nb, state):
	u = []
	f = 0
	for j in nb[i]:
		if state[j] == 0:
			u.append(j)
		elif state[j] == 2:
			f += 1
	return [u, f]

# Simple rules: a number already met by known live tiles makes the rest safe,
# and a number that needs every unknown neighbor makes them all live.
def simple(nb, state, num):
	changed = False
	for i in range(N):
		if state[i] == 1:
			uf = unknowns(i, nb, state)
			u = uf[0]
			if len(u) > 0:
				r = num[i] - uf[1]
				if r == 0:
					for j in u:
						state[j] = 3
					changed = True
				elif r == len(u):
					for j in u:
						state[j] = 2
					changed = True
	return changed

# Subset rule: if A's unknown neighbors are all also B's, the extra ones in B hold
# exactly B's remaining count minus A's.
def subset(nb, state, num):
	for a in range(N):
		if state[a] == 1:
			ufa = unknowns(a, nb, state)
			ua = ufa[0]
			if len(ua) > 0:
				ra = num[a] - ufa[1]
				seen = set()
				for j in ua:
					for b in nb[j]:
						if b != a and state[b] == 1 and not (b in seen):
							seen.add(b)
							ufb = unknowns(b, nb, state)
							ub = ufb[0]
							inside = True
							for x in ua:
								if not (x in ub):
									inside = False
							if inside and len(ub) > len(ua):
								rest = []
								for x in ub:
									if not (x in ua):
										rest.append(x)
								rr = num[b] - ufb[1] - ra
								if rr == 0:
									for x in rest:
										state[x] = 3
									return True
								if rr == len(rest):
									for x in rest:
										state[x] = 2
									return True
	return False

# When nothing is certain, dig the unknown tile with the lowest chance of being live.
def guess(nb, state, num):
	best = None
	bp = 2.0
	for j in range(N):
		if state[j] == 0:
			p = 0.15
			for i in nb[j]:
				if state[i] == 1:
					uf = unknowns(i, nb, state)
					q = (num[i] - uf[1]) / len(uf[0])
					if q > p or p == 0.15:
						p = q
			if p < bp:
				bp = p
				best = j
	quick_print("  guess", best % n, best // n, "risk", bp)
	return best

def nearest(state):
	best = None
	bd = N * 2
	x0 = get_pos_x()
	y0 = get_pos_y()
	for j in range(N):
		if state[j] == 3:
			dx = (j % n - x0) % n
			if dx > n - dx:
				dx = n - dx
			dy = (j // n - y0) % n
			if dy > n - dy:
				dy = n - dy
			if dx + dy < bd:
				bd = dx + dy
				best = j
	return best

# Digs the tiles in `tiles` one by one and returns what it saw, as a flat list of
# [tile, reading] pairs. A reading of -1 means live dynamite went off there, and -2 means the
# stratum is solved (measure() returned None). A tile still covered by rock is dug down to the
# dynamite first, so leftover rock is never mistaken for an explosion.
def dig_tiles(tiles):
	change_hat(Hats.Mining_Hat)
	out = []
	for j in tiles:
		goto(j % n, j // n)
		g = get_ground_type()
		while g != Grounds.Dynamite and g != Grounds.Soot and g != Grounds.Bedrock:
			dig()
			g = get_ground_type()
		if g == Grounds.Dynamite:
			dig()
		if get_ground_type() != Grounds.Soot:
			out.append(j)
			out.append(-1)
			return out
		v = measure()
		if v == None:
			out.append(j)
			out.append(-2)
			return out
		out.append(j)
		out.append(v)
	return out

# Splits the tiles into one chunk per drone, digs them all at once, and gathers the readings.
def dig_batch(tiles):
	# The tiles come in index order, so each chunk is a few neighboring rows.
	chunk = (len(tiles) + d - 1) // d
	drones = []
	mine = []
	k = 0
	while k < len(tiles):
		part = []
		stop = k + chunk
		if stop > len(tiles):
			stop = len(tiles)
		for t in range(k, stop):
			part.append(tiles[t])
		if k == 0:
			mine = part
		else:
			dr = spawn_drone(dig_tiles, part)
			if dr == None:
				for t in part:
					mine.append(t)
			else:
				drones.append(dr)
		k += chunk
	out = dig_tiles(mine)
	for dr in drones:
		res = wait_for(dr)
		for t in res:
			out.append(t)
	return out

# Endgame: list every placement of live dynamite on the frontier (unknown tiles next to a number)
# that fits all the numbers, and count how often each tile is live. Returns [frontier, counts, total],
# or None when the frontier is too big to list. The listing stops after CAP placements. Then the counts
# are only a sample: they still rank the risk, but a count of 0 no longer proves a tile safe.
def frontier(nb, state, num):
	cells = []
	seen = set()
	cons = []
	for i in range(N):
		if state[i] == 1:
			uf = unknowns(i, nb, state)
			if len(uf[0]) > 0:
				cons.append([uf[0], num[i] - uf[1]])
				for j in uf[0]:
					if not (j in seen):
						seen.add(j)
						cells.append(j)
	return [cells, cons]

CAP = 20000

def place_rec(k, cells, cell_cons, cons, alive, free, val, cnt, total):
	if total[0] >= CAP:
		return
	if k == len(cells):
		total[0] += 1
		for t in range(len(cells)):
			if val[t] == 1:
				cnt[t] += 1
		return
	for v in [0, 1]:
		ok = True
		for c in cell_cons[k]:
			a = alive[c] + v
			if a > cons[c][1] or a + free[c] - 1 < cons[c][1]:
				ok = False
		if ok:
			val[k] = v
			for c in cell_cons[k]:
				alive[c] += v
				free[c] -= 1
			place_rec(k + 1, cells, cell_cons, cons, alive, free, val, cnt, total)
			for c in cell_cons[k]:
				alive[c] -= v
				free[c] += 1
			val[k] = 0

def enumerate_frontier(nb, state, num):
	fc = frontier(nb, state, num)
	cells = fc[0]
	cons = fc[1]
	if len(cells) == 0 or len(cells) > 40:
		return None
	pos = {}
	for k in range(len(cells)):
		pos[cells[k]] = k
	cell_cons = []
	val = []
	cnt = []
	for k in range(len(cells)):
		cell_cons.append([])
		val.append(0)
		cnt.append(0)
	alive = []
	free = []
	for c in range(len(cons)):
		alive.append(0)
		free.append(len(cons[c][0]))
		for j in cons[c][0]:
			cell_cons[pos[j]].append(c)
	total = [0]
	place_rec(0, cells, cell_cons, cons, alive, free, val, cnt, total)
	return [cells, cnt, total[0]]

# True when some number can't be met under the current wrap setting.
def inconsistent(nb, state, num):
	for i in range(N):
		if state[i] == 1:
			uf = unknowns(i, nb, state)
			r = num[i] - uf[1]
			if r < 0 or r > len(uf[0]):
				return True
	return False

# Returns True when the puzzle is solved, False when live dynamite went off or the goal is reached.
def solve():
	nb = build_nb()
	state = []
	num = []
	for i in range(N):
		state.append(0)
		num.append(0)
	batch = [(n // 2) * n + n // 2]
	while num_items(Items.Dynamite) < goal:
		res = dig_batch(batch)
		k = 0
		while k < len(res):
			j = res[k]
			v = res[k + 1]
			if v == -1:
				quick_print("  exploded at", j % n, j // n)
				return False
			if v == -2:
				return True
			state[j] = 1
			num[j] = v
			if not wrap[0] and v > len(nb[j]):
				wrap[0] = True
				nb = build_nb()
				quick_print("  counts wrap around the edge")
			k += 2
		if not wrap[0] and inconsistent(nb, state, num):
			wrap[0] = True
			nb = build_nb()
			for i in range(N):
				if state[i] == 2 or state[i] == 3:
					state[i] = 0
			quick_print("  numbers don't fit without wrapping, counts wrap around the edge")
		batch = []
		while len(batch) == 0:
			if not simple(nb, state, num):
				if not subset(nb, state, num):
					ef = enumerate_frontier(nb, state, num)
					if ef != None and ef[2] > 0:
						cells = ef[0]
						cnt = ef[1]
						tot = ef[2]
						# Only a complete listing proves anything. A cut-off one is just used to rank the guess.
						full = tot < CAP
						best = None
						bp = 2.0
						sure = False
						for t in range(len(cells)):
							if full and cnt[t] == 0:
								state[cells[t]] = 3
								sure = True
							elif full and cnt[t] == tot:
								state[cells[t]] = 2
							elif cnt[t] / tot < bp:
								bp = cnt[t] / tot
								best = cells[t]
						if not sure:
							# A tile away from every number is a guess of about 15%, which beats a risky frontier tile.
							g = guess(nb, state, num)
							inside = set(cells)
							if g != None and not (g in inside) and (best == None or bp > 0.25):
								best = g
								bp = 0.15
							if best == None:
								quick_print("  no tile left to try but not solved")
								return False
							quick_print("  enumerated", tot, "placements, guess", best % n, best // n, "risk", bp)
							batch.append(best)
					else:
						g = guess(nb, state, num)
						if g == None:
							quick_print("  no unknown tiles left but not solved")
							return False
						batch.append(g)
			if len(batch) == 0:
				for i in range(N):
					if state[i] == 3:
						batch.append(i)
		dug = 0
		for i in range(N):
			if state[i] == 1:
				dug += 1
		quick_print("  dug", dug, "next batch", len(batch))
	# The goal was reached partway through the stratum.
	return False

rounds = 0
clear()
jump(Unlocks.Dynamite)
while num_items(Items.Dynamite) < goal:
	lower_farm()
	rounds += 1
	quick_print("round", rounds, "dynamite layer at z", get_pos_z())
	quick_print("round", rounds, "solved", solve(), "dynamite", num_items(Items.Dynamite))
	goto(0, 0)
