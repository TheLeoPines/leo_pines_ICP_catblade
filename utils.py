import pygame as pg #Importing pygame as pg
from settings import *#Importing setttings.py
from math import floor #Importing math

#Making a map class to make the map when called in main.py
class Map:
    #Reads the level1.txt file and calculates map dimensions in pixels...pretty cool, treating it as a list.
    def __init__(self,filename):
        self.data=[]
        with open(filename, 'rt') as f:
            for line in f:
                self.data.append(line.strip())
        self.tilewidth=len(self.data[0])
        self.tileheight=len(self.data)
        self.width=self.tilewidth * TILESIZE
        self.height=self.tileheight*TILESIZE
        print('map instantiated')
#Making a Spritesheet class in main.py for specific sprite frames and so I don't have 20 different files in one folder but rather all in one FILE.
#Pretty convenient:)
class Spritesheet:
    #Loads a spritesheet image and crops (or scale in this case) individual frames.
    def __init__(self,filename):
        self.spritesheet=pg.image.load(filename).convert()
    #Crops sprite sheet and returns a single frame to slice it in sprite.py
    def get_image(self,x,y,width,height,scale):#Crops a frame at (x, y) and scales it by scale.
        image=pg.Surface((width,height))
        image.blit(self.spritesheet,(0,0),(x,y,width,height))
        new_image=pg.transform.scale(image, (width*scale,height*scale)) #To actual make the sprite bigger by scaling it
        image=new_image
        image.set_colorkey(BLACK) # I asked Gemini how to make the sprites image transparent in pygame and this is what it mainly reccomened me to use
        return image
    
# Making a Timer class for time and cooldown for the object.
class Timer:
    def __init__(self):
        #Creating the starting times
        self.event_time=floor((pg.time.get_ticks())/1000) #Creating the cooldown as ticks
    def get_delta(self):
        #returns diference in time in seconds from time of generatin of particles
        return floor((pg.time.get_ticks())/1000)-self.event_time
    