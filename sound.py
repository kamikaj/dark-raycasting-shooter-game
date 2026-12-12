import pygame as pg
import random

class Sound:
    def __init__(self, game):
        self.game = game
        pg.mixer.init()
        self.path = 'resources/sound/'
        self.shotgun = pg.mixer.Sound(self.path + 'shotgun.wav')
        self.npc_pain = pg.mixer.Sound(self.path + 'npc_pain.wav')
        self.npc_death = pg.mixer.Sound(self.path + 'npc_death.wav')
        self.npc_shot = pg.mixer.Sound(self.path + 'npc_attack.wav')
        self.theme = pg.mixer.Sound(self.path + 'theme.mp3')
        self.player_death = pg.mixer.Sound(self.path + f"player/death/0.wav")

    def get_player_pain(self):
        random_number = random.randint(0, 5)
        pg.mixer.Sound(self.path + f"player/pain/{random_number}.wav").play()

    def get_player_voice(self):
        random_number = random.randint(0, 30)
        if(random_number <= 3):
            pg.mixer.Sound(self.path + f"player/voice/{random_number}.wav").play()
