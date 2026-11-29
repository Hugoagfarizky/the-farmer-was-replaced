# Achievement: Sprengmeister (use the Explosive Drill).
# Needs the Explosive Drill unlock. Wearing it with change_hat(Hats.Explosive_Drill) makes every
# dig() use one dynamite and set off an explosion, and every block caught in the blast is collected
# as if it was mined. Only one drone can wear it at a time.
# One drone puts it on and keeps digging down until you stop it.
clear()
change_hat(Hats.Explosive_Drill)
while True:
	dig()
