import warnings
warnings.filterwarnings("ignore", message="pkg_resources is deprecated")
import pygame
import sys
import random

# Инициализация Pygame
pygame.init()

# Настройки экрана
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Движущийся квадрат с камерой")

# Настройки мира (больше, чем экран)
WORLD_WIDTH = 2000
WORLD_HEIGHT = 2000

# Цвета
WHITE = (255, 255, 255)
RED = (255, 0, 0)
BLACK = (0, 0, 0)
YELLOW = (255, 255, 0)
FLOOR_COLOR1 = (100, 100, 100)  # Темно-серый
FLOOR_COLOR2 = (150, 150, 150)  # Светло-серый

# Цвета для дополнительных квадратов
COLORS = [
    (0, 255, 0),    # Зеленый
    (0, 0, 255),    # Синий
    (255, 0, 255),  # Фиолетовый
    (0, 255, 255),  # Голубой
    (255, 165, 0),  # Оранжевый
    (128, 0, 128),  # Пурпурный
    (255, 192, 203), # Розовый
    (0, 128, 0),    # Темно-зеленый
    (75, 0, 130),   # Индиго
    (139, 69, 19)   # Коричневый
]

# Настройки игрока
player_size = 40
player_x = WORLD_WIDTH // 2
player_y = WORLD_HEIGHT // 2
player_speed = 5

# Настройки текстуры пола
TILE_SIZE = 50  # Размер плитки

# Настройки дополнительных квадратов
NUM_SQUARES = 50  # Количество дополнительных квадратов
MIN_SQUARE_SIZE = 20
MAX_SQUARE_SIZE = 60
squares = []

# Функция для проверки пересечения прямоугольников
def rectangles_intersect(rect1, rect2):
    x1, y1, w1, h1 = rect1
    x2, y2, w2, h2 = rect2
    return (x1 < x2 + w2 and x1 + w1 > x2 and
            y1 < y2 + h2 and y1 + h1 > y2)

# Функция для создания квадрата без пересечений
def create_non_overlapping_square(existing_squares, player_rect, max_attempts=100):
    for _ in range(max_attempts):
        square_size = random.randint(MIN_SQUARE_SIZE, MAX_SQUARE_SIZE)
        square_x = random.randint(0, WORLD_WIDTH - square_size)
        square_y = random.randint(0, WORLD_HEIGHT - square_size)
        square_color = random.choice(COLORS)
        
        new_square_rect = (square_x, square_y, square_size, square_size)
        
        # Проверяем пересечение с игроком
        if rectangles_intersect(new_square_rect, player_rect):
            continue
            
        # Проверяем пересечение с существующими квадратами
        overlaps = False
        for square in existing_squares:
            existing_rect = (square['x'], square['y'], square['size'], square['size'])
            if rectangles_intersect(new_square_rect, existing_rect):
                overlaps = True
                break
                
        if not overlaps:
            return {
                'x': square_x,
                'y': square_y,
                'size': square_size,
                'color': square_color
            }
    
    # Если не удалось создать непересекающийся квадрат после max_attempts попыток
    return None

# Создание игрока
player_rect = (player_x, player_y, player_size, player_size)

# Создание случайных квадратов без пересечений
for _ in range(NUM_SQUARES):
    square = create_non_overlapping_square(squares, player_rect)
    if square:
        squares.append(square)

# Камера
camera_x = 0
camera_y = 0

# Функция для создания текстуры пола
def create_floor_texture():
    texture = pygame.Surface((TILE_SIZE * 2, TILE_SIZE * 2))
    # Создаем шахматный узор
    for y in range(2):
        for x in range(2):
            color = FLOOR_COLOR1 if (x + y) % 2 == 0 else FLOOR_COLOR2
            pygame.draw.rect(texture, color, 
                           (x * TILE_SIZE, y * TILE_SIZE, TILE_SIZE, TILE_SIZE))
    return texture

# Создаем текстуру пола
floor_texture = create_floor_texture()

# Главный игровой цикл
clock = pygame.time.Clock()
running = True

while running:
    # Обработка событий
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
    
    # Обработка управления
    keys = pygame.key.get_pressed()
    
    # Сохраняем старую позицию для проверки столкновений
    old_player_x, old_player_y = player_x, player_y
    
    if keys[pygame.K_LEFT] or keys[pygame.K_a]:
        player_x -= player_speed
    if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
        player_x += player_speed
    if keys[pygame.K_UP] or keys[pygame.K_w]:
        player_y -= player_speed
    if keys[pygame.K_DOWN] or keys[pygame.K_s]:
        player_y += player_speed
    
    # Проверка границ мира
    player_x = max(0, min(player_x, WORLD_WIDTH - player_size))
    player_y = max(0, min(player_y, WORLD_HEIGHT - player_size))
    
    # Проверка столкновений с квадратами
    player_rect = (player_x, player_y, player_size, player_size)
    for square in squares:
        square_rect = (square['x'], square['y'], square['size'], square['size'])
        if rectangles_intersect(player_rect, square_rect):
            # Если есть столкновение, возвращаем игрока на старую позицию
            player_x, player_y = old_player_x, old_player_y
            break
    
    # Обновление камеры (следим за игроком)
    camera_x = player_x - SCREEN_WIDTH // 2
    camera_y = player_y - SCREEN_HEIGHT // 2
    
    # Ограничение камеры границами мира
    camera_x = max(0, min(camera_x, WORLD_WIDTH - SCREEN_WIDTH))
    camera_y = max(0, min(camera_y, WORLD_HEIGHT - SCREEN_HEIGHT))
    
    # Отрисовка
    screen.fill(BLACK)
    
    # Отрисовка текстуры пола (с учетом камеры)
    start_tile_x = (camera_x // TILE_SIZE) * TILE_SIZE
    start_tile_y = (camera_y // TILE_SIZE) * TILE_SIZE
    
    for y in range(start_tile_y, start_tile_y + SCREEN_HEIGHT + TILE_SIZE * 2, TILE_SIZE):
        for x in range(start_tile_x, start_tile_x + SCREEN_WIDTH + TILE_SIZE * 2, TILE_SIZE):
            if 0 <= x < WORLD_WIDTH and 0 <= y < WORLD_HEIGHT:
                screen.blit(floor_texture, 
                          (x - camera_x, y - camera_y),
                          area=(x % (TILE_SIZE * 2), y % (TILE_SIZE * 2), TILE_SIZE, TILE_SIZE))
    
    # Отрисовка дополнительных квадратов (с учетом камеры)
    for square in squares:
        pygame.draw.rect(screen, square['color'], 
                        (square['x'] - camera_x, square['y'] - camera_y, 
                         square['size'], square['size']))
    
    # Отрисовка игрока (с учетом камеры)
    pygame.draw.rect(screen, RED, 
                    (player_x - camera_x, player_y - camera_y, 
                     player_size, player_size))
    
    # Отрисовка подсказок управления
    font = pygame.font.SysFont(None, 36)
    controls_text = font.render("Управление: Стрелки или WASD, ESC - выход", True, YELLOW)
    screen.blit(controls_text, (10, SCREEN_HEIGHT - 40))
    
    # Обновление экрана
    pygame.display.flip()
    
    # Ограничение FPS
    clock.tick(60)

# Завершение работы
pygame.quit()
sys.exit()
