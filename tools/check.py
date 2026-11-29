"""Checks the game code in this repo without running the game.

The game's language is close enough to Python that Python's own parser can read it, so this catches
mistakes that would otherwise only show up in the game:
  - syntax errors, such as a missing bracket or bad indentation,
  - names that are never defined anywhere, like a typo or a leftover variable,
  - names used at the top of a file before the line that defines them,
  - Python built-ins the game doesn't have, such as sorted() or enumerate(),
  - file names longer than the game's 20-character limit.

Usage: python tools/check.py [file or folder ...]
With no arguments it checks farming/ and mining/. It exits with code 1 when it finds a problem.
"""
import ast
import os
import sys

# Everything the game provides without an import, taken from the game's __builtins__.py.
GAME_NAMES = {
	# Constants and enums
	"North", "East", "South", "West",
	"Entities", "Grounds", "Hats", "Items", "Leaderboards", "Unlocks",
	# Language built-ins
	"abs", "bool", "dict", "float", "int", "len", "list", "max", "min", "print", "quick_print",
	"random", "range", "set", "str", "tuple",
	# Farm and drone commands
	"can_harvest", "can_move", "can_push", "change_hat", "clear", "dig", "do_a_flip",
	"get_companion", "get_cost", "get_entity_type", "get_ground_type", "get_hardness", "get_hover",
	"get_pos_x", "get_pos_y", "get_pos_z", "get_stability", "get_tick_count", "get_time",
	"get_water", "get_world_size", "harvest", "has_finished", "hover", "jump", "leaderboard_run",
	"max_drones", "measure", "move", "num_drones", "num_items", "num_unlocked", "pet_the_piggy",
	"place", "plant", "prospect_iron", "prospect_quartz", "push", "set_execution_speed",
	"set_world_size", "simulate", "spawn_drone", "swap", "till", "unlock", "use_item", "wait_for",
}

DEFAULT_PATHS = ["farming", "mining"]
MAX_NAME = 20


def stored_names(nodes):
	"""Names a block of code assigns, without looking inside nested functions."""
	out = set()
	todo = list(nodes)
	while todo:
		node = todo.pop()
		if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
			out.add(node.name)
			continue
		if isinstance(node, ast.Name) and isinstance(node.ctx, (ast.Store, ast.Del)):
			out.add(node.id)
		elif isinstance(node, (ast.Import, ast.ImportFrom)):
			for alias in node.names:
				out.add((alias.asname or alias.name).split(".")[0])
		elif isinstance(node, ast.arg):
			out.add(node.arg)
		todo.extend(ast.iter_child_nodes(node))
	return out


def loaded_names(nodes):
	"""(name, line) for every name a block of code reads, without looking inside nested functions."""
	out = []
	todo = list(nodes)
	while todo:
		node = todo.pop()
		if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)):
			# Default values and decorators are read where the function is defined.
			if not isinstance(node, ast.Lambda):
				todo.extend(node.decorator_list)
			todo.extend(node.args.defaults)
			continue
		if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
			out.append((node.id, node.lineno))
		todo.extend(ast.iter_child_nodes(node))
	return out


def functions_in(nodes):
	"""Functions (and lambdas) defined directly in a block, not inside other functions."""
	out = []
	todo = list(nodes)
	while todo:
		node = todo.pop()
		if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
			out.append(node)
			continue
		todo.extend(ast.iter_child_nodes(node))
	return out


def function_locals(fn):
	names = set()
	for a in fn.args.posonlyargs + fn.args.args + fn.args.kwonlyargs:
		names.add(a.arg)
	if fn.args.vararg:
		names.add(fn.args.vararg.arg)
	if fn.args.kwarg:
		names.add(fn.args.kwarg.arg)
	body = fn.body if isinstance(fn.body, list) else [fn.body]
	return names | stored_names(body)


def check_function(fn, outer, module_names, problems):
	"""outer is the set of names visible from enclosing functions."""
	body = fn.body if isinstance(fn.body, list) else [fn.body]
	visible = outer | function_locals(fn)
	for name, line in loaded_names(body):
		if name not in visible and name not in module_names and name not in GAME_NAMES:
			problems.append((line, "'%s' is never defined" % name))
	for inner in functions_in(body):
		check_function(inner, visible, module_names, problems)


def check_module(tree):
	problems = []
	module_names = stored_names(tree.body)
	# Top-level code runs in order, so a name it reads has to be defined on an earlier line.
	first_store = {}
	for stmt in tree.body:
		for name in stored_names([stmt]):
			if name not in first_store:
				first_store[name] = stmt.lineno
	defined = set()
	for stmt in tree.body:
		here = defined | stored_names([stmt])
		for name, line in loaded_names([stmt]):
			if name in here or name in GAME_NAMES:
				continue
			if name in first_store:
				problems.append((line, "'%s' is used before line %d defines it" % (name, first_store[name])))
			else:
				problems.append((line, "'%s' is never defined" % name))
		defined |= stored_names([stmt])
	for fn in functions_in(tree.body):
		check_function(fn, set(), module_names, problems)
	return problems


def check_file(path):
	problems = []
	stem = os.path.splitext(os.path.basename(path))[0]
	if len(stem) > MAX_NAME:
		problems.append((0, "file name '%s' is longer than %d characters, the game cuts it" % (stem, MAX_NAME)))
	with open(path, encoding="utf-8") as f:
		source = f.read()
	try:
		tree = ast.parse(source, filename=path)
	except SyntaxError as e:
		problems.append((e.lineno or 0, "syntax error: %s" % e.msg))
		return problems
	problems.extend(check_module(tree))
	return problems


def python_files(paths):
	for p in paths:
		if os.path.isdir(p):
			for root, dirs, files in os.walk(p):
				dirs.sort()
				for name in sorted(files):
					if name.endswith(".py"):
						yield os.path.join(root, name)
		else:
			yield p


def main(argv):
	here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
	paths = argv[1:]
	if not paths:
		paths = [os.path.join(here, p) for p in DEFAULT_PATHS]
	files = 0
	bad = 0
	for path in python_files(paths):
		files += 1
		problems = check_file(path)
		if problems:
			bad += 1
			try:
				rel = os.path.relpath(path, here)
			except ValueError:
				rel = path
			for line, msg in sorted(problems):
				print("%s:%d: %s" % (rel, line, msg))
	print("checked %d files, %d with problems" % (files, bad))
	return 1 if bad else 0


if __name__ == "__main__":
	sys.exit(main(sys.argv))
