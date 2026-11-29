# Achievement: Sprengmeister (use the Explosive Drill).
# Needs the Explosive Drill unlock, which costs mushrooms (mining/best/mine_mushroom.py farms them),
# and some dynamite (mining/best/mine_dynamite.py). Wearing it with change_hat(Hats.Explosive_Drill)
# makes every dig() use one dynamite and set off an explosion, and every block caught in the blast is
# collected as if it was mined. Only one drone can wear it at a time.
# One drone puts it on and keeps digging down until you stop it. Without the unlock it only prints
# a reminder, instead of stopping on an error.
clear()
if num_unlocked(Unlocks.Explosive_Drill) == 0:
	print("Explosive Drill is not unlocked yet")
else:
	change_hat(Hats.Explosive_Drill)
	while True:
		dig()
