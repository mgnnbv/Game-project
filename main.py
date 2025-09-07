import random
import time
import pygame

end_time = None


def init_sounds():
    pygame.mixer.init()

    shot_sound_path = r'sounds/korotkiy-zvuk-vyistrela-iz-blastera.wav'
    explosion_sound_path = r'sounds/lazernyiy-vzryiv.wav'
    death_sound_path = r'sounds/peasantdeath.mp3'

    shot_sound = pygame.mixer.Sound(shot_sound_path)
    get_shot_sound = pygame.mixer.Sound(explosion_sound_path)
    death_sound = pygame.mixer.Sound(death_sound_path)

    shot_sound.set_volume(0.35)
    get_shot_sound.set_volume(0.3)
    death_sound.set_volume(0.5)

    return shot_sound, get_shot_sound, death_sound


shot_sound, get_shot_sound, death_sound = init_sounds()


class GameSprite(pygame.sprite.Sprite):
    def __init__(self, filename, x, y, size_x, size_y, speed):
        super().__init__()
        self.image = pygame.transform.scale(pygame.image.load(filename),(size_x, size_y))
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.speed = speed

    def reset(self):
        window.blit(self.image, (self.rect.x, self.rect.y))


class Player(GameSprite):
    def move(self):
        keys = pygame.key.get_pressed()
        if (keys[pygame.K_LEFT] or keys[pygame.K_a]) and self.rect.x >= 5:
            self.rect.x -= self.speed
        elif (keys[pygame.K_RIGHT] or keys[pygame.K_d]) and self.rect.x <= 1200:
            self.rect.x += self.speed
        if (keys[pygame.K_UP] or keys[pygame.K_w])and self.rect.y >= 100:
            self.rect.y -= self.speed
        elif (keys[pygame.K_DOWN] or keys[pygame.K_s]) and self.rect.y <= 630:
            self.rect.y += self.speed

    def fire(self):
        bullet_1 = Bullet('all_spirites/bullet.png', self.rect.right-15, self.rect.top+10, 30, 30, 7)
        bullet_2 = Bullet('all_spirites/bullet.png', self.rect.left-15, self.rect.top+10, 30, 30, 7)
        bullets.add(bullet_1, bullet_2)


class Enemy(GameSprite):
    def __init__(self, filename, x, y, size_x, size_y, speed):
        super().__init__(filename, x, y, size_x, size_y, speed)
        self.direction_1 = random.choice(['right', 'left'])
        self.direction_2 = random.choice(['up', 'down'])

    def move(self):
        if self.rect.x <= 0:
            self.direction_1 = 'right'
        elif self.rect.x >= width - 75:
            self.direction_1 = 'left'

        if self.direction_1 == 'right':
            self.rect.x += self.speed
        else:
            self.rect.x -= self.speed

        if self.direction_2 == 'up':
            self.rect.y += self.speed
            if self.rect.y >= 650:
                self.direction_2 = 'down'

        else:
            self.rect.y -= self.speed
            if self.rect.y <= 30:
                self.direction_2 = 'up'


class Bullet(GameSprite):

    def update(self):
        if self.rect.y < -10:
            self.kill()
        self.rect.y -= self.speed


pygame.init()

pygame.mixer.music.load('sounds/audio.mp3')
pygame.mixer.music.play(-1)
pygame.mixer.music.set_volume(0.5)

width = 1280
height = 720
pygame.display.set_caption('Starcraft III')
window = pygame.display.set_mode((width, height))
icon = pygame.image.load('all_spirites/ship.ico')
pygame.display.set_icon(icon)

background = pygame.image.load('all_spirites/wallhaven.jpg')
background = pygame.transform.smoothscale(background, (width, height))

sprite = Player('all_spirites/ship.png', width // 2, height - 80, 70, 70, 5)
enemies = pygame.sprite.Group()
for i in range(5):
    x = random.randint(0, width - 75)
    speed = random.randint(3, 10)
    enemy = Enemy('all_spirites/enemy.png', x, 10, 70, 70, speed)
    enemies.add(enemy)

bullets = pygame.sprite.Group()

run = True
bad_finish = False
good_finish = False
wait = 0

count = 0
waves = 0
pygame.font.init()
font = pygame.font.SysFont('Times New Roman', 30)

while run:
    pygame.display.update()
    pygame.time.delay(20)

    if bad_finish or good_finish:
        if end_time is None:
            end_time = time.time()
            pygame.mixer.music.fadeout(3000)
        elif time.time() - end_time > 3:
            run = False

        window.blit(background, (0, 0))
        font = pygame.font.SysFont('Times New Roman', 80)
        if bad_finish:
            text = 'Вы проиграли!!'
        else:
            text = 'Вы победили!!'
        game_over_text = font.render(text, True, (255, 255, 255))
        text_rect = game_over_text.get_rect(center=(width // 2, height // 2))
        window.blit(game_over_text, text_rect)

        continue

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                if wait == 0:
                    sprite.fire()
                    wait = 1
                    shot_sound.play()
                else:
                    wait -= 1

    if not bad_finish and not good_finish:

        count_of_point = font.render(f'CЧЕТ: {count}', True, (255, 255, 255))
        count_of_waves = font.render(f'Волна №: {waves}', True, (255, 255, 255))
        window.blit(background, (0, 0))
        window.blit(count_of_point, (10, 670))
        window.blit(count_of_waves, (10, 630))
        sprite.reset()
        sprite.move()

        for enemy in enemies:
            enemy.reset()
            enemy.move()

        bullets.update()
        bullets.draw(window)

        for enemy in enemies:
            hits = pygame.sprite.groupcollide(enemies, bullets, True, True)
            for _ in hits:
                get_shot_sound.play()
                count += 1

        for enemy in enemies:
            if pygame.sprite.collide_rect(sprite, enemy):
                bad_finish = True
                death_sound.play()
    if len(enemies) == 0:
        waves += 1
        count_of_enemies = random.randint(1, 10)
        for _ in range(count_of_enemies):
            enemy = Enemy('all_spirites/enemy.png',
            random.randint(0, width - 75), 10, 70, 70, random.randint(3, 10))
            enemies.add(enemy)
    if count == 55:
        good_finish = True
