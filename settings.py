import pygame as pg #Importing pygame as "pg"
#Constants used throughout all the other files to make the game
WIDTH=1024
HEIGHT=768
TITLE="Best game ever!!!"
TILESIZE=32
FPS=30
COLLISION_DMG=25


#Colors
BGCOLOR=("blue")
WHITE=(255,255,255)
BLUE=(0,255,0)
RED=(255,0,0)
BLACK=(0,0,0)
YELLOW=(255,255,0)

#Player settings
PLAYER_SPEED=5
PLAYER_HIT_RECT=pg.Rect(0,0,TILESIZE-5,TILESIZE-5)
PLAYER_GRAV=4
PLAYER_FRIC=-0.1
PLAYER_JUMP=50
PLAYER_LAUNCH_SPEED=10
PLAYER_HP=100

#Mob Settings
MOB_HIT_RECT = pg.Rect(0,0, TILESIZE-5, TILESIZE-5)
MOB_HP=100
MOB_LAUNCH_SPEED=10

#Projectile settings
BLADE_SPEED=20
BLADE_DMG=20
BLADE_COOLDOWN=2000 #2 second cooldown should be sufficient in between shots
