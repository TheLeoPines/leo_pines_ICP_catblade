#Sources:
#Gemini (https://gemini.google.com)-debugging, pygame concepts (HSVA, sin bounce, vectors, collision push-apart, and ternary operators)
#CS50 AI (https://cs50.ai)-questions about pygame code structures
#OpenGameArt: https://opengameart.org-All images and audios
#CREDITS:
#Code inspired by game dev Chris Bradfield who was inspired by Notch
#Images:
#Cat sprite sheet was made using scofanogd and shangri-la Cat piskel art in opengameart.org
#Blade sprite sheet was made using Mumu's flare varation items and Jewels piskel art in opengameart.org
#Audio Source:
#Meow audio for collision by IgnasD in opengameart.org
#Background audio by ISAo fight scene audio in opengameart.org
#Blade shooting audio by cyklon698 gun shot audio in opengameart.org
#Winning music audio by Fupi disco audio in opengameart.org
#Losing music audio by MouthlessGames sad audio in opengameart.org
#Tying music audio by Alex_089 sad audio in opengameart.org


import pygame as pg #Importing pygame as "pg"
from os import path
from sprites import * #Importing from a different made file to access on this file.
from settings import * #Importing from a different made file to access on this file.
from utils import * #Importing froma  different made file to access on this file.
from math import sin#Used to make the winning cat bounce smoothly up and down I researched on google (gemini) and reccomened me to use sin
#as my bounce was buggy and so it follows like a sin graph wave.

'''


Data types: Boolean, JSON, strings.

Input (events):Keyboard, mouse, right click, voice,
power button, eye tracking, camera, gyroscoping, electrostatic, location, volume, 
microphone.


Process: cursor position, position of the player, physics.

Output: Graphics - things are drawn, sounds: jump, power up, walking, haptics.


GAME: Cat Blade 

GOALS: To win a battle vs a variety of cat vs. cat

RULES: You cannot go through walls, you cannot control the movement of the cat, you must bounce between walls, 
and lastly cats must take dmg and the cats must collide eventually.

FEEDBACK: Will pause the game and potray winning animation or losing animation once the player or mob gets less than or equal to 0 hp.
 Will show score ontop before next game begins. Each round ends when a cat reaches 0 HP, then replays.

FREEDOM: You can go any direction you want and choose any cat you want and shoot your blade whenever you want 
(without any pay wall or experience behind it). The game is free to access.

DESIGN GOALS: A mouse controlled aim indicator, a one time launch per round and shoot projectiles mechanism,
ricochet physics(like the DVD animation or ball vs ball), unique powerups, and a health/damage system with a match ending animation or cutscene.

ALPHA ADDITIONS: Open arena map, 360° mouse-controlled aim indicator, one-time launch
using normalized vectors, and ball vs ball wall/mob ricochet collision physics.

BETA ADDITIONS: HP/damage system with low-HP blink, Spacebar blade projectile with cooldown,
custom spritesheets/arena, and animated win/lose/tie cutscenes with audio.

FINAL RELEASE ADDITIONS: Elemental Blade status effects (Ice/Fire/Lightning), random Arena Jewel pickups,
Mob RNG blade shooting, RGB Tutorial screen, visual HP bars, and anti-spam miss penalty.

'''
#Making the class game that uses all the mechanincs to make it
class Game:
    #Inputing screen and title that won't disappear when the player starts the program.
    def __init__(self):
        pg.init()
        pg.mixer.init()
        self.screen=pg.display.set_mode((WIDTH, HEIGHT))
        pg.display.set_caption(TITLE)
        self.running=True 
        self.playing=True
        self.clock=pg.time.Clock()
        self.high_score=0
        self.score=0
        self.warned=False #So the spam warning only appears once per game and not round so it's not repititive.

    #Loads external game files like images and audios and etc...
    def load_data(self,map):
        self.game_dir=path.dirname(__file__)
        self.game_save_file = path.join(self.game_dir, "highscore.txt")
        self.img_dir=path.join(self.game_dir, 'images')
        #Sound handling
        self.snd_dir=path.join(self.game_dir,'audio')
        self.wall_snd = pg.mixer.Sound(path.join(self.snd_dir, "Meow_Collide.ogg"))
        self.shoot_snd = pg.mixer.Sound(path.join(self.snd_dir, "Blade_Shooting.wav"))
        self.win_snd = pg.mixer.Sound(path.join(self.snd_dir, "Winning_music.ogg"))
        self.lose_snd = pg.mixer.Sound(path.join(self.snd_dir, "Losing_music.mp3"))
        self.tie_snd = pg.mixer.Sound(path.join(self.snd_dir, "Tying_music.mp3"))
        self.map=Map(path.join(self.game_dir,map))
        #Tries to open a new file unless already made
        try:
            with open(self.game_save_file,'x',encoding="utf-8") as file:
                file.write("Hello!")

        except FileExistsError:
            pass  
             
        #Tries to read score to new made file and if nothing to read then set to 0 until updated
        with open(self.game_save_file,'r') as file:
            try:
                self.high_score=int(file.read())
            except:
                 pass
                # self.high_score=0

    #Outputing a sprite/a character to controlled and outputing a wall and mob.
    def new(self):
        self.load_data('level1.txt')
        self.jewel=pg.time.get_ticks() #Timer for Jewel
        #Creates sprite groups to organize and update all game objects together(super classes)
        self.all_sprites=pg.sprite.Group()
        self.all_walls=pg.sprite.Group()
        self.all_mobs=pg.sprite.Group()
        self.all_coins = pg.sprite.Group()
        self.all_particles=pg.sprite.Group()
        self.all_blades=pg.sprite.Group()
        self.all_confetti=pg.sprite.Group()
        self.all_jewels=pg.sprite.Group()
    
    
#Enumarating from map to titles to make player and walls as a tile.
        for row, tiles in enumerate(self.map.data):
            for col, tile, in enumerate(tiles):
                if tile=='1':
                    Wall(self,col,row)#For Wall in map
                if tile=="M":
                    Mob(self, col, row)#For mob in map
                if tile=="C":
                        Coin(self,col,row)
                # if tile =='P':
                    #Player (self,col,row)
        for row, tiles in enumerate(self.map.data):
            for col, tile, in enumerate(tiles):
                if tile=='P':
                    self.player=Player(self,col, row)#For player is map
        #Background music
        pg.mixer.music.load(path.join(self.snd_dir,"Background_music.mp3"))
        pg.mixer.music.play(loops=-1)


    #Main game loop-tracks, runs, and draws
    def run(self):
         self.playing=True
         while self.playing: #so it ends the round without closing the window
            self.dt=self.clock.tick(FPS)/1000
            self.events()
            self.update()
            self.draw()


   #Handles user input
    def events(self):
        for event in pg.event.get():
            if event.type == pg.QUIT:
                if self.score>self.high_score: 
                    with open(path.join(self.game_dir,self.game_save_file),'w') as f:
                        f.write(str(self.score))

                #To quit the game
                if self.playing:
                    self.playing = False
                self.running=False #To fix the aiming preventing the game from stopping
                    
            #Mouse click launches the cat towards the mouse position
            # (I asked gemini how I would register a mouse click in py game and it suggested me to use pg.MOUSEBUTTONDOWN and event.button==1)
            # So, I connected it to pg.mouse.get_pos() and self.player.launch() and it works!
            if event.type==pg.MOUSEBUTTONDOWN and event.button==1:
                mouse_pos=pg.mouse.get_pos()
                self.player.launch(mouse_pos)

            #Checks if player can shoot and only can space bar will work (You can't aim the projectile)
            if event.type==pg.KEYDOWN and event.key==pg.K_SPACE:
                self.player.shoot_blade()
            
    #Text attributes
    def draw_text(self,text,size,color,x,y):
        font_name=pg.font.match_font('arial')
        font=pg.font.Font(font_name,size)
        text_surface=font.render(text,True,color)
        text_rect=text_surface.get_rect()
        text_rect.midtop=(x,y)
        self.screen.blit(text_surface,text_rect)
    
    #Calculates next frame it renders and updates the screen with the new frame. Also updates all sprites attributes.
    def update(self):
        self.all_sprites.update()
        #Checks if match it over and under certain conditions you win, lose, or tie/draw with score going up/down.
        if self.player.hp<=0 and len(self.all_mobs)==0: #Debugged and found out its been treating it as a group rather than a number. So len works.
            self.result="tie!~meow"
            self.playing=False
        elif len(self.all_mobs)==0:
            self.result="WINNER!~MEOW"
            self.score+=1
            self.playing=False
        elif self.player.hp<=0:
            self.result="You lost ~mmmeow~ "
            self.score-=1
            self.playing=False

        #Spawns a random Jewel every 1.5 seconds
        now=pg.time.get_ticks()
        if self.player.launched and now-self.jewel>1500 and len(self.all_jewels)<6:#Ethan Dang reccomended me to cap out the jewels/health but I want overflow.
            self.jewel=now
            Jewel(self)
             


    #Output of filling out the sprites with color and drawing/rendering the sprites/screen
    def draw(self):
        #This order matters as the first things are on the botton because they are the first to be drawn
        #The last lines are on the top
        self.screen.fill(BGCOLOR)
        #Basketball map is place holder for now, I need to decide if more maps or change it or keep it
        pg.draw.line(self.screen,ARENA_LINE,(WIDTH/2,0), (WIDTH/2,HEIGHT),3) #Center dividing 
        pg.draw.circle(self.screen, ARENA_LINE, (WIDTH/2,HEIGHT/2), 180, 4) #Battle ring
        pg.draw.circle(self.screen, ARENA_LINE, (WIDTH/2,HEIGHT/2), 60, 4) #Inner center
        rgb=pg.Color(0)
        rgb.hsva=((pg.time.get_ticks()//10)%360, 100, 100, 100)
        self.draw_text("CAT BLADE", 40, rgb, WIDTH/2, 38)#Title of game on match while playing
        self.all_sprites.draw(self.screen)
        death_blinker=(pg.time.get_ticks()//200)%2==0 #Every 200ms or longer depending on whether I want to give the user epilepsy...which I don't...


        #I asked Gemini how would I make an aim indacator disseaper after an event occurs(launches) and
        #told me to add a if not statement. This also draws the aim indacator so it hits two birds in one stone.
        if not self.player.launched:
            rgb = pg.Color(0) #Will apply RGB to everything I can think of now as its visual appealing lol and I learned it from Tuterial function
            rgb.hsva = ((pg.time.get_ticks() // 10) % 360, 100, 100, 100)
            mouse_pos=pg.mouse.get_pos()
            pg.draw.line(self.screen, rgb, self.player.rect.center, mouse_pos,3)


        #Asked Gemini how I would make the hp indicator follow the ball and it told me to just center it using a if and for statement with five 
        #parameters for the draw_text:HP, font, color, x position, and y position. The rest I just integrated myself. Same goes for other indicators
        if self.player.hp>0:
            #To set dimensions of health bar
            bar_x=self.player.rect.centerx-50
            bar_y=self.player.rect.top-15
            pg.draw.rect(self.screen, RED, (bar_x, bar_y, 100, 10))
            pg.draw.rect(self.screen, GREEN, (bar_x, bar_y, self.player.hp, 10))
            #When cat is low hp it will blinker red
            if self.player.hp<=25 and death_blinker:
                pg.draw.rect(self.screen, RED, self.player.rect, 4) #Death_blinker border
                self.draw_text(f"HP: {self.player.hp}", 24, RED, self.player.rect.centerx, self.player.rect.bottom+2)
            else:
                #To have a number also below the cat by applying RGB learned from Gemini when making Tutorial Page.
                rgb=pg.Color(0)
                rgb.hsva=((pg.time.get_ticks() // 10) % 360, 100, 100, 100)
                self.draw_text(f"HP: {self.player.hp}", 24, rgb, self.player.rect.centerx, self.player.rect.bottom+2)
        #To apply the same to mob by copying the same attirubtes over and just tweaking varaible names
        for mob in self.all_mobs: #I should probably make it self.mob but I don't want to tweak the groups already set by Mr. Cozort as I plan for one mob.
             if mob.hp>0:
                bar_x=mob.rect.centerx-50
                bar_y=mob.rect.top-15
                #Health bar
                pg.draw.rect(self.screen, RED, (bar_x, bar_y, 100, 10))
                pg.draw.rect(self.screen, GREEN, (bar_x, bar_y, mob.hp, 10))
                #RGB health below
                rgb=pg.Color(0)
                rgb.hsva=((pg.time.get_ticks() // 10) % 360, 100, 100, 100)
                self.draw_text(f"HP: {mob.hp}", 24, rgb, mob.rect.centerx, mob.rect.bottom+2)

        #Actually calling the spam warning made in sprites so player doesn't spam.
        if pg.time.get_ticks()<self.player.spam_warning:
             self.draw_text("By the way...missing a blade cost 5 hp...so you better not miss!~meow!", 28, RED, WIDTH/2, HEIGHT-65)

        #Already copied and tweaked above
        # for mob in self.all_mobs: #sprite group/super class
        #     if mob.hp>0:
        #         #To apply RGB learned from Gemini when making tutorial page.
        #         rgb = pg.Color(0)
        #         rgb.hsva = ((pg.time.get_ticks() // 10) % 360, 100, 100, 100)
        #         self.draw_text(str(mob.hp),32, RGB, mob.rect.centerx, mob.rect.centery-8)



        # #Displays FPS and current match score. #I don't need this anymore
        # self.draw_text(f"Frames per second:{1/self.dt}", 24, WHITE, WIDTH/2, HEIGHT/4) #I will keep this for now....
        # # self.draw_text(f"Coins:{self.player.coins}", 24, WHITE, WIDTH/2, HEIGHT/7) #not needed as no coins
        # self.draw_text(f"Score:{self.score}", 24, WHITE, WIDTH/2, HEIGHT/9)
        # # self.draw_text(f"High Score:{self.high_score}", 24, WHITE, WIDTH/2, HEIGHT/12) #doesn't make sense to have
        pg.display.flip()

    #Pauses the game, shows the result, and waits for any key press to restart.
    def results(self):
        if not self.running: #I learned that I had to use this in order to stop the game once user presses x. Thanks Cs50 ai.
            return
        # self.draw_text(self.result, 64, WHITE, WIDTH/2, HEIGHT/3)
        # self.draw_text("Press any key to play again", 24, WHITE, WIDTH/2, HEIGHT/2)
        # pg.display.flip()
        waiting = True

        #Loads cats from player sprite sheet
        player_cat=self.player.spritesheet.get_image(0, 0, TILESIZE, TILESIZE, RESULTS_SCALE)
        mob_cat=self.player.spritesheet.get_image(0, TILESIZE, TILESIZE, TILESIZE, RESULTS_SCALE)

        pg.mixer.music.stop() #so the music doesn't overlap with the background music
        #Visual Results
        if self.result=="WINNER!~MEOW":
            bg_color, colors, cats=WIN_BG[0], [YELLOW, WHITE, BLUE, RED], [player_cat]
            self.win_snd.play()

        elif self.result=="You lost ~mmmeow~ ":
            bg_color, colors, cats=LOSE_BG, [RED, ASH_RED, ASH_GRAY], [mob_cat]
            self.lose_snd.play()

        else:
            bg_color, colors, cats = BGCOLOR, [WHITE, YELLOW], [player_cat, mob_cat]
            self.tie_snd.play()
        #I realized it was running before colors existed so I had to put it down here.
        for i in range(50): #Spawns 50 confetti sprites with random colors from the colors list
                            Confetti(self, colors[randint(0,len(colors)-1)])

        start_time=pg.time.get_ticks() #Tracks when the cutscene begins

        #Asked gemini how to make a pause/restart loop in pygame and reccomended me a waiting flag and events which I just implemented to this code base.
        #Now I am also using this for cutscenes.
        while waiting:
            self.clock.tick(FPS)
            for event in pg.event.get():
                if event.type==pg.QUIT:
                    waiting=False
                    self.running=False
                #Allows restarting through key or click after 5 seconds.
                if (event.type==pg.KEYUP or event.type==pg.MOUSEBUTTONUP) and pg.time.get_ticks()-start_time>5000:
                                waiting=False
            #To actually activate the disco with time
            if self.result=="WINNER!~MEOW":
                bg_color=WIN_BG[(pg.time.get_ticks()//250)%len(WIN_BG)]

            #Draws background and updates/draws confetti (50 for now and randomizes colors)
            self.screen.fill(bg_color)
            self.all_confetti.update()
            self.all_confetti.draw(self.screen)

            #Asked Gemini how I would make my sprite in pygame be able to bounce and it reccomeneded me to use sin and I just applied the rest of the desired
            #attributes to it.
            bounce=sin(pg.time.get_ticks()/150)*20
            if len(cats)==1:
                self.screen.blit(cats[0], cats[0].get_rect(center=(WIDTH/2, HEIGHT/2+bounce)))
            else:
                self.screen.blit(cats[0], cats[0].get_rect(center=(WIDTH/2-110, HEIGHT/2+bounce)))
                self.screen.blit(cats[1], cats[1].get_rect(center=(WIDTH/ 2+110, HEIGHT/2-bounce)))

            self.draw_text(self.result, 64, WHITE, WIDTH/2, HEIGHT/6)
            #Once 5 seconds is done, the prompt will be drawn
            if pg.time.get_ticks()-start_time>5000:
                             self.draw_text("Press any key or click to start a new match", 24, WHITE, WIDTH/2, HEIGHT*0.80)
            pg.display.flip()
        pg.mixer.stop() #Stops the music once a new round begins


    #Tutorial/instruction screen shown once game opens by using wait loops
    def Tutorial_screen(self):
        #For the tutorial screen to wait until player is ready to begin
            waiting=True
            while waiting:
                self.clock.tick(FPS)
                for event in pg.event.get():
                    if event.type==pg.QUIT:
                        waiting=False
                        self.running=False
         
                    if event.type==pg.KEYUP or event.type==pg.MOUSEBUTTONDOWN:
                        waiting=False

                #Instructions part but visual appealing!
                rgb=pg.Color(0) #Asked Gemini if pygame has an in built RGB rainbow effect and it does by giving me this and hsva function
                #Then it told me to cycles the rainbow each frame using hsva which just stands for Hue, Saturation, Value, and Alpha that descbribes color
                #that transfers to RGB.
                rgb.hsva=((pg.time.get_ticks()//10)%360, 100, 100, 100) 
                self.screen.fill(BGCOLOR)
                self.draw_text("CAT BLADE", 64, rgb, WIDTH/2, 50)
                self.draw_text("You are the cutie patootie pookie wookie gray cat! Defeat the vicious black cat!", 26, WHITE, WIDTH/2, 150)
                self.draw_text("CONTROLS:", 36, rgb, WIDTH/2, 200)
                self.draw_text("Move mouse to aim and left click to launch", 22, WHITE, WIDTH/2, 250)
                self.draw_text("Press Space while moving to shoot a random blade (cooldown varies and you cannot aim!)", 20, WHITE, WIDTH/2, 300)
                self.draw_text("ELEMENTAL BLADES (RNG based):", 36, rgb, WIDTH/2, 360)
                self.draw_text("Ice = Freeze 1s   |   Fire = Burn 5s   |   Lightning = Slow 2s", 30, WHITE, WIDTH/2, 400)
                self.draw_text("ARENA JEWEL PICKUPS:", 36, rgb, WIDTH/2, 465)
                self.draw_text("Blue = 1.2s Shield   |  Green = +10 HP   |    Red = 2s 2x Damage", 22, WHITE, WIDTH / 2, 505)
                self.draw_text("PRESS ANY KEY OR CLICK TO START!", 50, RED, WIDTH/2, 600)
                pg.display.flip()

#This runs the game
if __name__ == "__main__":
    g=Game()

g.Tutorial_screen() #Shows tutorial before the first match is runned but after game is initiated
#To run the game without the program quitting.
while g.running:
     g.new()
     g.run()
     g.results()


