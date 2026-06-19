import pgzrun
import random





# Configurações da Janela
WIDTH = 800
HEIGHT = 520
TITLE = "Caçador de cristal"

# Cores
BACKGROUND = (22, 28, 43)
FLOOR = (47, 56, 77)
BUTTON = (53, 69, 101)
BUTTON_HOVER = (73, 93, 132)
WHITE = (240, 244, 248)
CYAN = (91, 222, 205)

# Estados do jogo
STATE_MENU = "menu"
STATE_PLAYING = "playing"
STATE_WIN = "win"
STATE_LOSE = "lose"

# Funções auxiliares para sons (ignora se não existir arquivo)
def play_sound(name):
    try:
        # Pega o som diretamente pelo nome, sem precisar da biblioteca 'os'
        sound = getattr(sounds, name, None)
        if sound:
            sound.play()
    except Exception:
        pass

def draw_scene():
    """Desenha o fundo do jogo"""
    screen.fill(BACKGROUND)
    # Chão simples
    screen.draw.filled_rect(Rect(0, HEIGHT-40, WIDTH, 40), FLOOR)

def draw_message(title, subtitle):
    """Desenha mensagem de vitória/derrota"""
    screen.draw.filled_rect(Rect(200, 180, 400, 120), BUTTON)
    screen.draw.rect(Rect(200, 180, 400, 120), CYAN)
    screen.draw.text(title, center=(400, 220), fontsize=48, color=WHITE)
    screen.draw.text(subtitle, center=(400, 270), fontsize=28, color=CYAN)

# Classes do jogo (praticamente as mesmas, com pequenos ajustes)

class Animation:
    def __init__(self, actor, idle_frames, move_frames):
        self.actor = actor
        self.idle_frames = idle_frames
        self.move_frames = move_frames
        self.frame = 0
        self.timer = 0

    def update(self, moving):
        self.timer += 1
        if self.timer >= 8:
            self.timer = 0
            self.frame = (self.frame + 1) % 4

        if moving:
            self.actor.image = self.move_frames[self.frame]
        else:
            self.actor.image = self.idle_frames[self.frame]


class Hero:
    def __init__(self):
        self.actor = Actor("hero_idle_0", (80, 400))
        self.speed = 4
        self.life = 3
        self.safe_time = 0
        self.animation = Animation(
            self.actor,
            ["hero_idle_0", "hero_idle_1", "hero_idle_2", "hero_idle_3"],
            ["hero_run_0", "hero_run_1", "hero_run_2", "hero_run_3"],
        )

    def update(self):
        moving = False

        if keyboard.left or keyboard.a:
            self.actor.x -= self.speed
            moving = True
        if keyboard.right or keyboard.d:
            self.actor.x += self.speed
            moving = True
        if keyboard.up or keyboard.w:
            self.actor.y -= self.speed
            moving = True
        if keyboard.down or keyboard.s:
            self.actor.y += self.speed
            moving = True

        # Limites da tela
        self.actor.x = max(24, min(WIDTH - 24, self.actor.x))
        self.actor.y = max(120, min(HEIGHT - 34, self.actor.y))

        if self.safe_time > 0:
            self.safe_time -= 1

        self.animation.update(moving)

    def draw(self):
        # Efeito piscante quando invulnerável
        if self.safe_time % 10 < 5:
            self.actor.draw()

    def hit(self):
        if self.safe_time == 0:
            self.life -= 1
            self.safe_time = 60
            play_sound("hurt.wav")


class Enemy:
    def __init__(self, x, y, left, right):
        self.actor = Actor("enemy_walk_0", (x, y))
        self.left = left
        self.right = right
        self.speed = random.choice([2, 3])
        self.direction = random.choice([-1, 1])
        self.animation = Animation(
            self.actor,
            ["enemy_idle_0", "enemy_idle_1", "enemy_idle_2", "enemy_idle_3"],
            ["enemy_walk_0", "enemy_walk_1", "enemy_walk_2", "enemy_walk_3"],
        )

    def update(self):
        self.actor.x += self.speed * self.direction

        if self.actor.x < self.left or self.actor.x > self.right:
            self.direction *= -1

        self.animation.update(True)

    def draw(self):
        self.actor.draw()


class Crystal:
    def __init__(self, x, y):
        self.actor = Actor("crystal_0", (x, y))
        self.frames = ["crystal_0", "crystal_1", "crystal_2", "crystal_3"]
        self.frame = 0
        self.timer = 0
        self.visible = True

    def update(self):
        self.timer += 1
        if self.timer >= 9:
            self.timer = 0
            self.frame = (self.frame + 1) % 4
            self.actor.image = self.frames[self.frame]

    def draw(self):
        if self.visible:
            self.actor.draw()


class Button:
    def __init__(self, text, y):
        self.text = text
        self.rect = Rect(250, y, 300, 55)

    def draw(self):
        # Usa a posição global do mouse (atualizada pelo pgzero)
        color = BUTTON_HOVER if self.rect.collidepoint(mouse_pos) else BUTTON
        screen.draw.filled_rect(self.rect, color)
        screen.draw.rect(self.rect, CYAN)
        screen.draw.text(self.text, center=self.rect.center, fontsize=28, color=WHITE)

    def clicked(self, pos):
        return self.rect.collidepoint(pos)


class Game:
    def __init__(self):
        self.hero = Hero()
        self.enemies = [
            Enemy(230, 240, 140, 380),
            Enemy(530, 340, 420, 720),
            Enemy(420, 450, 180, 650),
        ]
        self.crystals = [
            Crystal(160, 180),
            Crystal(380, 250),
            Crystal(660, 180),
            Crystal(250, 430),
            Crystal(620, 430),
        ]
        self.score = 0
        self.finished = False
        self.lost = False

    def update(self):
        if self.finished or self.lost:
            return

        self.hero.update()

        for enemy in self.enemies:
            enemy.update()
            if self.hero.actor.colliderect(enemy.actor):
                self.hero.hit()

        for crystal in self.crystals:
            crystal.update()
            if crystal.visible and self.hero.actor.colliderect(crystal.actor):
                crystal.visible = False
                self.score += 1
                play_sound("coin.wav")

        if self.score == len(self.crystals):
            self.finished = True
            play_sound("win.wav")

        if self.hero.life <= 0:
            self.lost = True
            play_sound("wlose.wav")

    def draw(self):
        draw_scene()

        for crystal in self.crystals:
            crystal.draw()
        for enemy in self.enemies:
            enemy.draw()

        self.hero.draw()

        screen.draw.text("Crystals: " + str(self.score) + "/5", (20, 20), fontsize=30, color=WHITE)
        screen.draw.text("Life: " + str(self.hero.life), (20, 55), fontsize=30, color=WHITE)

        if self.finished:
            draw_message("You won!", "Click to return")
        if self.lost:
            draw_message("Game over", "Click to retry")


# Variáveis globais do jogo
current_state = STATE_MENU
game = None
start_button = Button("Start Game", 200)
sound_button = Button("Sound: ON", 280)
music_button = Button("Music: ON", 360)
mouse_pos = (0, 0)  # será atualizada pelo evento on_mouse_move

def update():
    global current_state, game

    if current_state == STATE_PLAYING and game is not None:
        game.update()
        if game.finished:
            current_state = STATE_WIN
        elif game.lost:
            current_state = STATE_LOSE
    # Menu e estados finais não precisam de update contínuo

def draw():
    global current_state, game

    if current_state == STATE_MENU:
        screen.fill(BACKGROUND)
        screen.draw.text("Crystal Hunter", center=(WIDTH//2, 80), fontsize=64, color=CYAN)
        start_button.draw()
        sound_button.draw()
        music_button.draw()
    elif current_state == STATE_PLAYING:
        if game:
            game.draw()
    elif current_state == STATE_WIN:
        if game:
            game.draw()  # mostra a tela final do jogo (com a mensagem)
    elif current_state == STATE_LOSE:
        if game:
            game.draw()

def on_mouse_move(pos):
    global mouse_pos
    mouse_pos = pos

def on_mouse_down(pos):
    global current_state, game

    if current_state == STATE_MENU:
        if start_button.clicked(pos):
            game = Game()
            current_state = STATE_PLAYING
        elif sound_button.clicked(pos):
            # Alterna som (apenas exemplo, sem implementação real)
            pass
        elif music_button.clicked(pos):
            pass
    elif current_state in (STATE_WIN, STATE_LOSE):
        # Ao clicar em qualquer lugar, volta ao menu
        current_state = STATE_MENU
        game = None

# Inicia o jogo com pgzrun
pgzrun.go()