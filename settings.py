import pygame as pg #Importing pygame as "pg"
from random import randint #To use RNG mechanic for blade cooldown
#Constants used throughout all the other files to make the game
WIDTH=1024
HEIGHT=768
TITLE="Cat Blade"
TILESIZE=32
FPS=30
COLLISION_DMG=10
CAT_SCALE=3


#Colors
BGCOLOR=(25,28,40)
WHITE=(255,255,255)
BLUE=(0,255,0)
RED=(255,0,0)
ASH_RED=(120,30,30)
ASH_GRAY=(80,80,80)
BLACK=(0,0,0)
YELLOW=(255,255,0)
GREEN=((0,255,0))
ARENA_LINE=(55,65,90)
ARENA_RING=(80,120,200)
WALL_COLOR=(70,80,105)
WALL_BORDOR=(130,150,190)



#Player settings
PLAYER_SPEED=5
PLAYER_HIT_RECT=pg.Rect(0,0,TILESIZE*CAT_SCALE-5,TILESIZE*CAT_SCALE-5)#so hit box is on par with scale
PLAYER_GRAV=4
PLAYER_FRIC=-0.1
PLAYER_JUMP=50
PLAYER_LAUNCH_SPEED=14
PLAYER_HP=100


#Mob Settings
MOB_HIT_RECT = pg.Rect(0,0, TILESIZE*CAT_SCALE-5, TILESIZE*CAT_SCALE-5)#so hit box is on par with scale
MOB_HP=100
MOB_LAUNCH_SPEED=14

#Blade settings
BLADE_SPEED=25
BLADE_DMG=5
BLADE_COOLDOWN=randint(500,1500)#so it's also rng like mob for cooldown

#Results settings
WIN_BG=[(100,30,120), (30,120,200), (140, 40, 200), (30, 170, 140), (200, 140, 20)] #disco colors
LOSE_BG=(55,15,20)
RESULTS_SCALE=5 #To size cat that wins animation