import pygame as pg #Importing pygame as "pg"
from settings import * #Importing from a different made file to access on this file.
from pygame.sprite import Sprite #Importing the sprite command from pygame as "Sprite"
from utils import * #Importing from a different made file to access on this file.

from random import randint #Importing randomizer

from os import path #using windows terminal to build file paths (so I can access images and audios and such.)

vec=pg.math.Vector2 #Velocity calculations

#Collision when two objects colide
def collide_hit_rect(one,two):
     return one.hit_rect.colliderect(two.rect)

#Collision and reposition of the sprite
def collide_with_walls(sprite,group,dir):
    #Check for x collision
    if dir=='x':
        #Checking to see if we've collided with hitrects
        hits=pg.sprite.spritecollide(sprite,group,False,collide_hit_rect)
        if hits:
            #This line checks to see if we're to the left side of the wall
            if hits[0].rect.centerx>sprite.hit_rect.centerx:
                #Reposition the player(sprite) to the left side of the wall
                sprite.pos.x=hits[0].rect.left-sprite.hit_rect.width/2
            #This line checks to see if we're to the right side of the wall
            if hits[0].rect.centerx<sprite.hit_rect.centerx:
                #Reposition the player(sprite) to the right side of the wall
                sprite.pos.x=hits[0].rect.right+sprite.hit_rect.width/2
            sprite.vel.x*=-1 #To bounce the player horizontally once colliding
            sprite.hit_rect.centerx=sprite.pos.x
            sprite.game.wall_snd.play()#Music when collided with wall in x direction

    #Checking for y collision 
    if dir=='y':
        #Checking to see if we've collided with hitrects
        hits = pg.sprite.spritecollide(sprite, group, False, collide_hit_rect)
        if hits:
            #This line checks to see if we're to the above of the wall
            if hits[0].rect.centery > sprite.hit_rect.centery:
                #Reposition the player(sprite) to the top of the wall
                sprite.pos.y = hits[0].rect.top - sprite.hit_rect.height / 2
            #This line checks to see if we're to the below of the wall
            if hits[0].rect.centery < sprite.hit_rect.centery:
                #Reposition the player(sprite)to the bottom of the wall
                sprite.pos.y = hits[0].rect.bottom + sprite.hit_rect.height / 2
            sprite.vel.y*=-1 #To bounce player vertically
            sprite.hit_rect.centery = sprite.pos.y
            sprite.game.wall_snd.play()#Music when collided with wall in y direction

#The Player class to call it in main.py to produce a player sprite
class Player(Sprite):
    # Gives the player a sprite and sets the size and color of the sprites
    def __init__(self,game,x,y):
        self.groups=game.all_sprites
        Sprite.__init__(self, self.groups)#To load sprite when game starts
        self.game=game
        self.spritesheet=Spritesheet(path.join(self.game.img_dir,"catblade_spritesheet.png"))
        self.load_images() #To load images, literally
        self.image=pg.Surface((TILESIZE,TILESIZE))
        self.image=self.spritesheet.get_image(0,0,TILESIZE,TILESIZE,CAT_SCALE) #Getting the image
        self.image.set_colorkey(BLACK)
        # self.image.fill(WHITE)
        self.rect=self.image.get_rect()
        self.hit_rect=PLAYER_HIT_RECT
        self.vel=vec(0,0)
        self.acc=vec(0,0)#Acceleration, yayayaya!
        self.pos=vec(x*TILESIZE,y*TILESIZE)
         # animation stuff
        self.last_update = 0
        self.current_frame = 0
        self.dir = "none"
        self.coins = 0
        self.cofric=-0.1 #Another instance for friction for ice and etc
        self.jumping=False #So when player initialized it won't start jumping/to make the variable
        self.launched=False #So when player initialized it is not launched yet
        self.hp=PLAYER_HP #Gives player health when initialized
        self.last_hit=0 #Cooldown to prevent hit lasting forever,depleting the sprites hp.
        self.last_blade=0 #Timer for projectile so you can't spam it.
        self.shield=0 #Timer for blue jewel (shield)
        self.dmg=0 #Timer for red jewel (2x dmg boost)
        self.freeze=0 #Timer when ice blade freeze ends
        self.slow=0 #Timer when lightning blade slow ends
        self.burn=0 #Timer when fire blade burn ends
        self.burn_tick=0 #Timer when fire blade burn tick ends
        #Just so it can count how much dmg the player lost from missing and warns how you take 5 dmg if you miss...due to spamming lol
        self.miss_dmg=0
        self.spam_warning=0
        print('player instantiated')
        print(self.pos)
        # self.vx, self.vy=0,0
        # self.x=x*TILESIZE
        # self.y=y*TILESIZE
    
    #Reads keyboard input and results in movement (which my game specifically does not need...for the movement part at least)
    def get_keys(self):
        #reset v to zero
        #Listen for events specific to keys
        #change velocity based on which key is
        # self.vel=vec(0,0) 
        # self.x, self.vy=0,0
        keys=pg.key.get_pressed()
        if keys[pg.K_LEFT] or keys[pg.K_a]: #Clicking a goes left
            self.acc.x=-PLAYER_SPEED
            # self.vel.x=-PLAYER_SPEED
            # self.vx=-PLAYER_SPEED
        if keys[pg.K_RIGHT] or keys[pg.K_d]:#Clicking d goes right
            self.dir="right"
            self.acc.x=PLAYER_SPEED
            # self.vel.x=PLAYER_SPEED
            # self.vx=PLAYER_SPEED
        if keys[pg.K_UP] or keys[pg.K_w]:#Clicking w goes up/jumps
            self.jump()
            # self.acc.y=-PLAYER_SPEED
            # self.vel.y=-PLAYER_SPEED
            # self.vy=-PLAYER_SPEED
        if keys[pg.K_DOWN] or keys[pg.K_s]:#Clicking s goes down
            self.acc.y=PLAYER_SPEED
            # self.vel.y=PLAYER_SPEED
            # self.vy=PLAYER_SPEED

        if keys[pg.K_SPACE]: #Clicking space jumps
            self.jump()


        #Check to see if player is moving diagonal
        if self.vel.x!=0 and self.vel.y!=0:
            self.vel*=0.7071
        #   self.vel.normalize()
        
        # if self.vx!=0 and self.vy!=0:
        #     self.vx*=0.7071
        #     self.vy*=0.7071

    #Adding a launch function to make aim (I asked Gemini how would I add aim in pygame that would launch the player
    # and it told me to get the direction from the player's mouse, calculate a launch vector, and apply physics on the player.
    #Originally the direction and vectors was wrong so it reccomended me to use normalize so it can keep a constant (shrinked) vector 
    #of 1. Then after I just adapted it to vec and self.pos)
    def launch(self, target_pos): 
        #Calculates direction from player to mouse
        if not self.launched:
            # Converts mouse (x, y) into a vector and points from player to mouse (Target-Start).
            #Originally was reserved and only target_pos but Mr.Cozort adviced me to reverse it and Ethan Dang adviced
            #me to treat the target_pos as coordinates so when converting them to vectors you can easily calculate the vector subtraction.
            aim_dir = (vec(target_pos[0], target_pos[1]) - self.pos).normalize() 

            #Avoids dividing by zero if mouse is on the position of the player
            if aim_dir.length()>0:
                print(aim_dir)#debugged aim_dir
                self.vel=aim_dir*PLAYER_LAUNCH_SPEED 
                self.launched=True

    #Adding a shoot method to calculate when it can shoot (like launch method) but time/cooldown is a factor now
    def shoot_blade(self):
        now=pg.time.get_ticks()
        #Fires only after launching and once cooldown finishes
        if self.launched and now-self.last_blade>BLADE_COOLDOWN:
            if self.vel.length()>0:
                self.last_blade=now
                #Fires exact direction the cat is moving
                Blade(self.game, self.pos.x, self.pos.y, self.vel.normalize())
                self.game.shoot_snd.play() #When blade is shot it plays sound




    #Giving the image animation (cycling)
    def animate(self):
        # use the time element to get now
        now = pg.time.get_ticks()
        if now - self.last_update > 350:
            self.last_update = now
            self.current_frame = (self.current_frame + 1) % len(self.idle_frames) #Updating frames from previous frame
            #Keeps sprite centered after cycling animation frames.
            center = self.rect.center
            self.image = self.idle_frames[self.current_frame]
            self.rect = self.image.get_rect()
            self.rect.center=center

    #Position of spritesheet 
    def load_images(self):
        self.idle_frames = [self.spritesheet.get_image(0,0,TILESIZE, TILESIZE,CAT_SCALE), #defines spritesheet
                            self.spritesheet.get_image(TILESIZE,0,TILESIZE, TILESIZE,CAT_SCALE) #defines spritesheet
                            ]
        
    #Gives player ability to jump on certain conditions (jump not needed for my game)
    def jump(self):
        #Can only jump if on a platform
        self.rect.y += 2
        hits = pg.sprite.spritecollide(self, self.game.all_walls, False)
        self.rect.y -= 2
        if hits and not self.jumping: #Checks whether it should play sound when jumping and ready to jump.
            self.game.jump_sound.play()
            self.jumping =True
            self.vel.y =-PLAYER_JUMP


    def is_jumping(self): #Checks if it's jumping and if it collides so you don't double jump
        if self.vel.y > 0: 
            hits = pg.sprite.spritecollide(self, self.game.all_walls, False)
            if hits:
                self.jumping = False



    #Outputing the position of the player and updating the game
    def update(self):
        self.animate()
        # Ethan suggested removing this if block as he noticed it's already called somewhere else and I didn't realize that it was skipping
        # self.hit._rect updates and collisions ,fixing the aiming during class but now always the mob to collide with the player 
        # #before it launches... :)))
        # if not self.launched:
        #     self.rect.center=self.pos
        #     return

        #Did same thing for blade effecting on mob but to player now (bottom down in update for mob)
        now=pg.time.get_ticks()

        #Fire blade burn
        if now<self.burn and now-self.burn_tick>1000:
            self.burn_tick=now
            self.hp-=5
            if self.hp<=0:
                self.kill()
                return

        #Ice blade freeze and Lightning blade slow
        if now<self.freeze:
            pass #Does nothing before freeze

        elif now<self.slow:
            self.pos+=self.vel*0.2

        else:
            self.pos+=self.vel 
        

        # I asked Gemini for the Physics that the game ball vs ball uses of the player when in motion
        self.rect.center=self.pos
        # self.pos+=self.vel #We don't want 2x velocity yet as it will be called twice...for NOW
        self.hit_rect.centerx=self.pos.x

        #Checks mob collision and applies damage cooldown using pg.time.get_ticks()
        #to make sure the collision starts the dmg but goes on cooldown/stops the dmg on the last hit.
        mob_hits=pg.sprite.spritecollide(self, self.game.all_mobs, False, collide_hit_rect)
        if mob_hits:
            now=pg.time.get_ticks()
            if now-self.last_hit>500:
                self.last_hit=now
                #I plan to eventually change collision to projectile as it will just result in a draw ALL the time...unless I do it where it's
                #only the first one in the collision actually takes the dmg.
                # self.hp-=COLLISION_DMG#The actual damage when collides #I already have it now with conditions for shield
                # mob_hits[0].hp-=COLLISION_DMG #Same for mob but mob_hits is a list so makes sense for it to be the first hit. #Same-I have it on the bottom.
                mob_hits[0].vel*=-1 #Mob bounces backwards after collision like player

                #When debugging I noticed collide_with_walls only push player and not mob which led to the player clipping through when the wall and mob
                #collided with wall and each other so I made it so it will push BOTH cats.
                #Asked Gemini how I would start and reccomened me a 360 degree push-apart vector bounce so BOTH cats separate and bounce cleanly on impact.
                catpush_dir=self.pos-mob_hits[0].pos
                if catpush_dir.length()>0:
                    catpush_dir=catpush_dir.normalize()
                    self.pos+=catpush_dir*10
                    mob_hits[0].pos-=catpush_dir*12
                    self.vel=catpush_dir*self.vel.length()
                    mob_hits[0].vel=-catpush_dir*mob_hits[0].vel.length()
                self.game.wall_snd.play()

                #Applying shield and dmg and asked gemini how I would make it so the dmg boost won't work on the shield in pygame and 
                # it reccomened me to use an if and else statement inside the expression (ternary operator) and it didn't cross my mind that I can
                #add a conditional expression in my calculation.
                if now>=self.shield:
                    self.hp-=COLLISION_DMG*(2 if now<mob_hits[0].dmg else 1)

                if now>=mob_hits[0].shield:
                    mob_hits[0].hp-=COLLISION_DMG*(2 if now < self.dmg else 1)


            #Checks if player or mob is defeated
            if self.hp<=0:
                self.kill()
            if mob_hits[0].hp<=0:
                mob_hits[0].kill()



        #When collides with wall
        collide_with_walls(self, self.game.all_walls,'x')
        self.hit_rect.centery = self.pos.y
        collide_with_walls(self, self.game.all_walls,'y')
        self.rect.center = self.hit_rect.center

        # Collisions with mob (Checks collision using wall collision method).
        self.hit_rect.centerx=self.pos.x
        collide_with_walls(self, self.game.all_mobs,'x')
        self.hit_rect.centery=self.pos.y
        collide_with_walls(self, self.game.all_mobs,'y')
        self.rect.center=self.hit_rect.center

        

           
        #Non of these utilities are needed so we won't call their functions
        # self.is_jumping()
        # self.acc=vec(0,PLAYER_GRAV)#Gravity
        # self.get_keys()#Process the clicked key
        # self.acc.x+=self.vel.x*PLAYER_FRIC
        # self.acc.y+=self.vel.y*self.cofric
        # self.rect.center=self.pos
        # self.pos+=self.vel+0.5*self.acc
        # self.vel+=self.acc
        # hits=pg.sprite.spritecollide(self,self.game.all_coins,True)
        # if hits:
        #     for i in range(100): # Run a loop 100 times to generate multiple particles once a coin is hit.
        #         Particle(self.game, hits[0].x, hits[0].y)
        #     self.coins += 1
        #     #Sound will play when coin is hit
        #     self.game.pickup_snd.play()
        #     self.game.score += 1
        # # self.pos+=self.vel*self.game.dt
        # self.hit_rect.centerx=self.pos.x
        # collide_with_walls(self,self.game.all_walls,'x')
        # self.hit_rect.centery=self.pos.y
        # if collide_with_walls(self,self.game.all_walls,'y'):
        #     self.jumping=False# to make sure to update whether you can jump or not.
        #     # self.rect.center=self.hit_rect.center
        


#Making a wall class to call in main.py to make the wall.
class Wall(Sprite):
    def __init__(self,game,x,y):
            self.groups=game.all_sprites, game.all_walls
            Sprite.__init__(self, self.groups)
            self.game=game
            self.image=pg.Surface((TILESIZE,TILESIZE))
            self.image.fill(WALL_COLOR)
            pg.draw.rect(self.image, WALL_BORDOR,(0,0,TILESIZE,TILESIZE),2) #Draws specifically on the bordor of the wall and colors it.
            self.rect=self.image.get_rect()
            self.vx, self.vy=0,0
            self.x=x*TILESIZE
            self.y=y*TILESIZE
            self.rect.x=self.x
            self.rect.y=self.y
            # print("wall initialized")
            # print(self.rect.x)
            # print(self.rect.y)
# Making a particle class to call in main.py to make the particles.
class Particle(Sprite):
    def __init__(self,game,x,y):
            self.groups=game.all_sprites, game.all_particles #Makes a sprite group for particles
            Sprite.__init__(self, self.groups)
            self.game=game
            #Scales the particles by dividing it by 8 and filling it with a white color.
            self.image=pg.Surface((TILESIZE/8,TILESIZE/8))
            self.image.fill(WHITE)
            self.rect=self.image.get_rect()
            self.vel=vec(randint(-180,180),randint(-180,180))#Gives randomized vector
            self.pos=vec(x,y)
            #Sets particle speed randomly
            self.speed=randint(-5,10)
            if self.speed==0:
                self.speed=2
            #A cooldown timer that ticks when the particle is generated
            self.countdown=Timer()
            self.countdown.event_time=floor(pg.time.get_ticks()/1000)
            print(self.rect.x)
            print(self.rect.y)
            print(str(len(self.game.all_particles)))
    # Checks whether after a certain amount of time it will kill the particle and so it scatters around.
    def update(self):
        # self.countdown.ticking()
        self.pos+=self.vel*self.speed*self.game.dt
        self.rect.center = self.pos
        # self.rect.x+=self.speed*randint(-5,5)
        # self.rect.y+=self.speed*randint(-5,5)
        #If countdown is bigger than giving time one initiated then it kills the particle.
        if self.countdown.get_delta()>0.5:
            self.kill()
            print("NOOO:(")

# Making a confetti class to call in main.py to make the confetti for the winning cat cutscene.
# Similar to Particle, but falls straight down and wraps back to the top.
class Confetti(Sprite):
    def __init__(self,game,color):
            self.groups=game.all_confetti #Adds itself to the cutscene/creates a sprite group (superclass)
            Sprite.__init__(self, self.groups)
            self.image=pg.Surface((8,8))
            self.image.fill(color)
            self.rect=self.image.get_rect()
            self.rect.x=randint(0,WIDTH)#Random horizontal spawn
            self.rect.y=randint(-HEIGHT,0)#Starts above the screen and falls down randomly
            self.speed=randint(4,9)#Random fall speed
    #Moves each confetti downward each frame and resets it to the top after it falls off the bottom of the screen
    def update(self):
        self.rect.y+=self.speed#Moves confetti down each frame
        #Goes back to the top
        if self.rect.y>HEIGHT:
            self.rect.y=randint(-40,0) 
            self.rect.x=randint(0,WIDTH)

            

#Making a coin class since why not:
class Coin(Sprite):
     #Making a Coin class to input a coin sprite when called in main.py
     def __init__(self, game, x, y):
        #Making the coin group
        self.groups = game.all_sprites, game.all_coins
        Sprite.__init__(self, self.groups)
        self.game = game
        self.image = pg.Surface((TILESIZE, TILESIZE))
        #The shape of the coin itself and color
        pg.draw.circle(self.image, (YELLOW), (16, 16), 16)
        self.rect = self.image.get_rect()
        self.image.set_colorkey(BLACK)
        self.x = x*TILESIZE
        self.y = y*TILESIZE
        self.rect.x = self.x
        self.rect.y = self.y
        print(self.rect.x)
        print(self.rect.y)
#Making a Mob class to input a mob sprite when called in main.py
class Mob(Sprite):
    def __init__(self,game,x,y):
            self.groups=game.all_sprites, game.all_mobs #Sprite group for mob
            Sprite.__init__(self, self.groups)
            self.game=game
            #Inputs the images for the mob
            self.mobcat=Spritesheet(path.join(self.game.img_dir,"catblade_spritesheet.png"))
            # self.evilcat=Spritesheet(path.join(self.game.img_dir,"evilcat.png"))
            # self.cutycat=Spritesheet(path.join(self.game.img_dir,"cutycat.jpg"))
            self.last_update=0
            self.current_frame=0
            self.load_images() #To load images, literally
            self.image=pg.Surface((TILESIZE,TILESIZE))
            self.image.fill(RED)
            self.rect=self.image.get_rect()
            #Speed, position, and direction of the mob and enviroments that effect the mob
            self.speed=1
            self.vx, self.vy=500,0
            self.x=x*TILESIZE
            self.y=y*TILESIZE
            self.rect.x=self.x
            self.rect.y=self.y
            self.speed = 100
            self.vel = vec(MOB_LAUNCH_SPEED,0).rotate(randint(0,360)) #So the direction is random at 360 degrees unless I make it so it's multiplayer
            self.pos = vec(x*TILESIZE,y*TILESIZE)
            self.x = x*TILESIZE
            self.y = y*TILESIZE
            self.rect.x = self.x
            self.rect.y = self.y
            self.coins=0
            self.pos=vec(x*TILESIZE,y*TILESIZE)
            self.dir = "none"
            self.last_update = 0
            self.current_frame = 0
            self.hit_rect = MOB_HIT_RECT #Mob collides with walls
            self.hp=MOB_HP #Gives mob health when initialized
            self.freeze=0 #Timer when ice freeze ends
            self.slow=0 #Timer when lightning slow ends
            self.burn=0 #Timer when fire burn ends
            self.burn_tick=0 #Tiner when 1-second burn damage ticks ends
            self.shield=0 #Timer when shield ends
            self.dmg=0 #Timer when 2x dmg boost ends
            self.last_blade=pg.time.get_ticks() #as the mob needs to follow the timer when using the blade
            self.blade_cooldown=randint(100,1500) #The mob's blade cooldown will be tied to RNG (1/10 second to 1.5 seconds) so it's difficulty changes
            print("mob initialized")
            print(self.rect.x)
            print(self.rect.y)
    #Cycles mob animation frames (to animate the mob basically)
    def animate(self):
        # use the time element to get now
        now = pg.time.get_ticks()
        if now - self.last_update > 350:
            self.last_update = now
            self.current_frame = (self.current_frame + 1) % len(self.idle_frames) #Updating frames from previous frame
            bottom = self.rect.bottom
            self.image = self.idle_frames[self.current_frame]
            self.rect = self.image.get_rect()
            self.rect.bottom = bottom
            
    #Gets the animations from the spritesheet
    def load_images(self):
        self.idle_frames = [self.mobcat.get_image(0,TILESIZE,TILESIZE, TILESIZE,CAT_SCALE), #Defines spritesheet
                            self.mobcat.get_image(TILESIZE,TILESIZE,TILESIZE, TILESIZE,CAT_SCALE) #Defines spritesheet
                            ]
        # self.run_frames= [self.cutycat.get_image(0,0,TILESIZE, TILESIZE), #Defines spritesheet
        #                   self.cutycat.get_image(TILESIZE,0,TILESIZE,TILESIZE) #Defines spritesheet
        #                   ]
    # uses autocomplete by creating a chase method using pos vectors and obj as a parameter
    def chase(self, obj): 
        if self.pos.x < obj.pos.x:
            self.vel.x = self.speed
            self.dir = "right"
        elif self.pos.x > obj.pos.x:
            self.vel.x = -self.speed
            self.dir = "left"
        else:
            self.vel.x = 0
        if self.pos.y < obj.pos.y:
            self.vel.y = self.speed
        elif self.pos.y > obj.pos.y:
            self.vel.y = -self.speed
        else:
            self.vel.y = 0

    #Updating velocity
    def update(self):
        #Thanks pygame for the .right
        # if self.rect.right>WIDTH or self.rect.x<0:
        #      self.speed*=-1
        #      self.y+=TILESIZE
        #Animation
        # self.x+=self.vx*self.game.dt*self.speed
        # self.rect.x=self.x
        # self.rect.y=self.y
        self.animate()
        #Mob waits until player is ready...or at least when it's initialized which is fine for now
        if not self.game.player.launched:
            self.rect.center=self.pos
            return
        # self.chase(self.game.player) #Chase is not needed anymore 
        # self.pos += self.vel #Called in blade conditions now and I don't want the mob to go 2 times the speed...YET...as I want a fast-paced game.
        self.hit_rect.centerx = self.pos.x
        collide_with_walls(self, self.game.all_walls, 'x')
        self.hit_rect.centery = self.pos.y
        collide_with_walls(self, self.game.all_walls, 'y')
        self.rect.center = self.hit_rect.center


        #Applies freeze/burn/slow
        #Fire blade deals 5 HP every 1 second for 5 seconds
        now=pg.time.get_ticks()
        if now<self.burn and now-self.burn_tick>1000:
            self.burn_tick=now
            self.hp-=5
            if self.hp<=0:
                self.kill()
                return
        #Freeze blade stops cat
        if now<self.freeze:
            pass #Does nothing when checking if cat is not frozen during the time
        #lightning blade slows cat
        elif now<self.slow:
            self.pos+=self.vel*0.5 #Half the velocity if hit by lightning blade

        else:
            self.pos+=self.vel


        #Asked Gemini how I would make an enemy sprite shoot randomly and it reccomended me to check my conditions like for me it would be
        #if enemy launched, unfrozen, and off cooldown then it can shoot and normalize direction vector toward player position to make sure blade
        #is the same speed no matter how far away the player is.
        if self.game.player.launched and now>=self.freeze and now-self.last_blade>self.blade_cooldown:
            aim_dir=self.game.player.pos-self.pos
            if aim_dir.length()>0:
                self.last_blade=now
                self.blade_cooldown=randint(1000,4000) #RNG blade cooldown once aim
                Blade(self.game, self.pos.x, self.pos.y, self.vel.normalize(), owner="mob") #Parameters for blade class so it fires when moving
                self.game.shoot_snd.play() #Plays sound when shooting blade




#Asked Gemini how I would structure a sprite that will have cooldown and become a projectile and reccomened me to make a class with my desires attributes
# I basically copied everything the particle class had but changed it to fit the desires attributes and physics for my blade to become a projectile.
class Blade(Sprite):
    def __init__(self, game, x, y, direction, owner="player"):
        self.groups=game.all_sprites, game.all_blades
        Sprite.__init__(self, self.groups)# Adds Blade to all_sprites and all_blades when fired so it will be effected by their attributes
        self.game=game
        self.owner=owner #So each owner's blade can hit each other
        #Image for blades
        self.spritesheet=Spritesheet(path.join(self.game.img_dir, "blade_spritesheet.png"))

        #Randomly picks 1 out of 3 blade types to shoot with unique attributes to it by using if statements
        random_blade=randint(1,3)
        #Ice blade
        if random_blade==1:
            self.element="ice" #Blue blade
            self.image=self.spritesheet.get_image(0, TILESIZE, TILESIZE, TILESIZE, 2)
        #Fire blade
        elif random_blade==2:
            self.element="fire"#Red blade
            self.image=self.spritesheet.get_image(TILESIZE, TILESIZE, TILESIZE, TILESIZE, 2)

        #Lightning Blade
        else:
            self.element="lightning" #Purple blade
            self.image=self.spritesheet.get_image(TILESIZE*2, TILESIZE, TILESIZE, TILESIZE, 2)
        #Attributes
        self.rect=self.image.get_rect()
        self.pos=vec(x, y)
        self.vel=direction*BLADE_SPEED
        self.rect.center=self.pos


        
            

    #To call specifically in blade class
    def update(self):
        self.pos+=self.vel
        self.rect.center=self.pos

        #Disseapers if it hits the walls
        if pg.sprite.spritecollide(self, self.game.all_walls, False):
            #So not only blade will disseaper but will damage the player by 5 to prevent spam/the need to time it when shooting.
            #Will now even warn player that you lose 5 hp if you miss
            if self.owner=="player":
                self.game.player.hp-=5
                self.game.player.miss_dmg+=5
            if self.game.player.miss_dmg>=20 and not self.game.warned:
                self.game.player.spam_warning=pg.time.get_ticks()+5000 #Warns for 5 seconds  
                self.game.warned=True #So it's a one time thing per game launch, not round! 
            self.kill()

        # #Deals damage and hits the enemy with the help of the collide method (This is mob cat). #Around used below for target
        # mob_hits=pg.sprite.spritecollide(self, self.game.all_mobs, False)

        #Picks a target based on who shot it so the blade can damage the enemy cat.
        target=None
        #Player attacking mob
        if self.owner=="player":
            mob_hits=pg.sprite.spritecollide(self, self.game.all_mobs, False)
            if mob_hits:
                target=mob_hits[0]

        #Mob attacking Player
        elif self.owner=="mob":
            if self.rect.colliderect(self.game.player.hit_rect):
                target=self.game.player

        #Attributes to what happens when blade hits target
        if target:
            now=pg.time.get_ticks()

            #Applying the blade timer in update
            if self.element=="ice":
                target.freeze=now+1000 #1 second freeze

            elif self.element=="fire":
                target.burn=now+5000 #5 second burn

            elif self.element=="lightning":
                target.slow=now+2000 #2 second slow

            if now>=target.shield:
                #I honestly could of used a ternary operator but it was too late when I realized
                if self.owner=="player" and now<self.game.player.dmg:
                    target.hp-=BLADE_DMG*2
                else:
                    target.hp-=BLADE_DMG

            #Kills target and makes blade dissappear
            if target.hp<=0:
                target.kill()
            self.kill()
        


        #Used in top for target which consists this but now mob can also attack.
        # if mob_hits:
        #     #attributes
        #     target=mob_hits[0]
        #     now=pg.time.get_ticks()
        #     # target.hp-=BLADE_DMG #I used it in the bottom to factor in shield
        #     #If cat has shield then it won't take dmg from collision
        #     if now>target.shield:
        #         target.hp-= BLADE_DMG*(2 if now<self.game.player.dmg else 1) #Used a ternary operator like earlier

        #     #To kill mob once less or equal to zero hp.
        #     if mob_hits[0].hp<=0:
        #         mob_hits[0].kill()
        #     self.kill()


            # #Applying the blade timer in update 
            # if self.element=="ice":
            #     target.freeze=now+3000 #3 second freeze

            # elif self.element=="fire":
            #     target.burn=now+5000 #5 second burn

            # elif self.element=="lightning":
            #     target.slow=now+3000 #3 second slow

            # else:
            #     if target.hp<=0:
            #         target.kill()
            #     self.kill()

#I will treat Jewel like the coin sprite but with some cooler attributes tied to it >:)
class Jewel(Sprite):
    def __init__(self, game):
        self.groups=game.all_sprites, game.all_jewels
        Sprite.__init__(self, self.groups)
        self.game=game
        self.spritesheet=Spritesheet(path.join(self.game.img_dir, "blade_spritesheet.png"))


        #RNG picks blue, green, or RED Jewel (same as blade code structure)
        roll=randint(1,3)
        if roll==1:
            self.jewel="shield" #Blue Jewel
            self.image=self.spritesheet.get_image(0, 0, TILESIZE, TILESIZE, 2)

        elif roll==2:
            self.jewel="heal" #Green Jewel
            self.image=self.spritesheet.get_image(TILESIZE, 0, TILESIZE, TILESIZE, 2)

        else:
            self.jewel="dmg" #Red Jewel
            self.image=self.spritesheet.get_image(TILESIZE*2, 0, TILESIZE, TILESIZE, 2) 

        #Spawns randomly inside map
        self.rect=self.image.get_rect()
        self.rect.center=(randint(TILESIZE*3,WIDTH-TILESIZE*3), randint(TILESIZE*3,HEIGHT-TILESIZE*3)) #So it spawns inside the court and now where the
        #borders are


    #Applies the buff to the cat that touched the unique jewel.
    def buff(self, cat):
        now=pg.time.get_ticks()
        if self.jewel=="shield":
            cat.shield=now+1200 #1.2 second shield

        elif self.jewel=="heal":
            cat.hp=cat.hp+10 #Heals +10 hp

        elif self.jewel=="dmg":
            cat.dmg=now+2000 #2 second 2x dmg buff

        
        self.kill() #so the jewel dissappers after being picked up

    #Checks whether player or mob cat touches the jewel
    def update(self):
        #Checks if Jewel collided with player through self.game.player.hit_rect and returns a buff if yes
        if self.rect.colliderect(self.game.player.hit_rect):
            self.buff(self.game.player)
            return
        #Checks to see if the Jewel hit the mob through mob_hits
        mob_hits=pg.sprite.spritecollide(self, self.game.all_mobs, False)   
        if mob_hits:
            self.buff(mob_hits[0])

            
            
        





         
    

            
    
    