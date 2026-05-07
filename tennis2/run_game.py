import pygame
import sys
import sqlite3
import os
import datetime
# --- Подключаем написанные мной функции для вывода активных/пассивных таблиц, модальных окон, грфиков и т.д. ---
from my_ui_module import *




# --- Константы: Размер экрана игры ---
SCREEN_WIDTH, SCREEN_HEIGHT = 900, 700
FPS = 60 
# --- скорость отрисовки ---

mpicture1 = "tennis1.gif"
mpicture2 = "tennis2.gif"

# --- Заголовки для таблицы итогов ---
columns = ["Место", "Имя игрока", "Дата игры", "Набрано баллов", "Уровень"]

DB_NAME = "PingPong.db"
TABLE_NAME = "Players"

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BLUE = (0, 0, 255)
RED = (255, 0, 0)
DARK_RED = (180, 0, 0)
GREEN = (0, 180, 0)
GRAY = (200, 200, 200)

# --- Классы --- Подключение БД, инициализация курсора

class DBManager:
    def __init__(self, db_name=DB_NAME):
        self.db_name = db_name
        self.conn = None
        self.cursor = None
        self.db_connect()
        self.table_setup()

    def db_connect(self):  
        # --- Подключаем БД ---
        self.conn = sqlite3.connect(self.db_name)
        self.cursor = self.conn.cursor()

    def table_setup(self):
        # Проверка наличия таблицы Players и создание при отсутствии
        self.cursor.execute(f'''
            CREATE TABLE IF NOT EXISTS {TABLE_NAME} (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                datetime TEXT NOT NULL,
                result INTEGER NOT NULL,
                level TEXT NOT NULL
            )
        ''')
        self.conn.commit()

    def add_player_result(self, name, datetime_str, result, level):  
        # --- Добавим результаты игры в таблицу БД ---
        self.cursor.execute(f'''
            INSERT INTO {TABLE_NAME} (name, datetime, result, level)
            VALUES (?, ?, ?, ?)
        ''', (name, datetime_str, result, level))
        self.conn.commit()

    def get_top5(self):  # --- Выводим 5 лучших игроков ---
        self.cursor.execute(f'''
            SELECT name, datetime, result, level FROM {TABLE_NAME}
            ORDER BY result DESC, datetime ASC
            LIMIT 5
        ''')
        results = self.cursor.fetchall()
        data = []
        for i, row in enumerate(results, 1):
            # row: (name, datetime, result, level)
            data.append([i] + list(row))
        return data

    def close(self):
        self.conn.close()


class Paddle: 
    # --- Класс для Ракетки Игрока, которая двигается вверх и вниз ---
    WIDTH = 20
    HEIGHT = 150
    SPEED = 7
    COLOR = (0, 255, 0)

    def __init__(self, x, y, screen):
        self.x = x
        self.y = y
        self.screen = screen
        self.rect = pygame.Rect(self.x, self.y, self.WIDTH, self.HEIGHT)
        self.speed = self.SPEED

    def move_up(self):
        self.y -= self.speed
        if self.y < 0:
            self.y = 0
        self.rect.y = self.y

    def move_down(self):
        self.y += self.speed
        if self.y + self.HEIGHT > SCREEN_HEIGHT:
            self.y = SCREEN_HEIGHT - self.HEIGHT
        self.rect.y = self.y

    def draw(self):
        pygame.draw.rect(self.screen, self.COLOR, self.rect)


class Ball:   
    # --- Класс для отрисовки Мяча ---
    RADIUS = 15
    COLOR = BLUE

    def __init__(self, x, y, screen, speed):
        self.x = x
        self.y = y
        self.screen = screen
        self.speed_x = speed  # по горизонтали
        self.speed_y = speed
        self.reset_speed = speed
        self.rect = pygame.Rect(self.x - self.RADIUS, self.y - self.RADIUS, self.RADIUS*2, self.RADIUS*2)

    def reset(self):
        self.x = SCREEN_WIDTH // 2
        self.y = SCREEN_HEIGHT // 2
        self.speed_x = self.reset_speed if self.speed_x > 0 else -self.reset_speed
        self.speed_y = self.reset_speed

    def update(self, paddle_rect):
        # Движение мяча
        self.x += self.speed_x
        self.y += self.speed_y
        self.rect.x = self.x - self.RADIUS
        self.rect.y = self.y - self.RADIUS

        # Отражение от верхней и нижней стен
        if self.y - self.RADIUS <= 0:
            self.speed_y = -self.speed_y
            self.y = self.RADIUS
        elif self.y + self.RADIUS >= SCREEN_HEIGHT:
            self.speed_y = -self.speed_y
            self.y = SCREEN_HEIGHT - self.RADIUS

        # Проверка столкновения с ракеткой (паддлом игрока)
        if paddle_rect.colliderect(self.rect):
            # Проверка, что мяч не прошел под ракеткой по условию 
            # Если мяч с нижней стороны ракетки, он может пройти через нее после отражения от стены.
            # В нашем случае мяч отражается, даже если касается ракетки.
            if self.speed_x < 0:  # мяч летит к paddles (слева)
                self.speed_x = -self.speed_x
                # Смещение мяча чуть вправо
                self.x = paddle_rect.right + self.RADIUS

        # Отражение мяча от правой стены ()
        if self.x + self.RADIUS >= SCREEN_WIDTH:
            self.speed_x = -self.speed_x
            self.x = SCREEN_WIDTH - self.RADIUS

    def draw(self):
        pygame.draw.circle(self.screen, self.COLOR, (int(self.x), int(self.y)), self.RADIUS)


class Game:
    def __init__(self, screen):
        self.screen = screen
        self.clock = pygame.time.Clock()
        self.db = DBManager()

        self.paddle = Paddle(50, SCREEN_HEIGHT // 2 - Paddle.HEIGHT // 2, screen)
        # Скорость мяча по уровню ставим позже
        self.ball = None

        self.score = 0
        self.misses = 0
        self.max_misses = 5

        self.nick = "Аноним"
        self.level = "Новичок"
        self.ball_speed = 3

        self.running = True

        self.msg = ""
        self.msg_color = BLUE
        self.msg_timer = 0.0

    def display_message(self, text, color=BLUE, duration=2.0, bold=False): 
        # --- отражаем сообщения внизу экрана ---
        self.msg = text
        self.msg_color = color
        self.msg_timer = duration
        self.msg_bold = bold

    def draw_messages(self):
        if self.msg_timer > 0:
            font_msg = pygame.font.SysFont("arial", 30, bold=self.msg_bold)
            text_surf = font_msg.render(self.msg, True, self.msg_color)
            text_rect = text_surf.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 40))
            self.screen.blit(text_surf, text_rect)

    def draw_scoreboard(self):
        # Табло с данными игры (упрощенно — прямоугольник с рамкой)
        rect_w, rect_h = 300, 80
        rect_x = SCREEN_WIDTH // 2 - rect_w // 2
        rect_y = 10

        pygame.draw.rect(self.screen, BLACK, (rect_x - 5, rect_y - 5, rect_w + 10, rect_h + 10))  
        pygame.draw.rect(self.screen, GRAY, (rect_x, rect_y, rect_w, rect_h))
        pygame.draw.rect(self.screen, BLACK, (rect_x, rect_y, rect_w, rect_h), 3)

        font = pygame.font.SysFont("arial", 28, bold=True)
        score_text = f"Набрано очков: {self.score}"
        miss_text = f"Осталось мячей: {self.max_misses - self.misses}"

        score_surf = font.render(score_text, True, BLACK)
        miss_surf = font.render(miss_text, True, BLACK)

        # Располагаем текста в табло:
        self.screen.blit(score_surf, (rect_x + 20, rect_y + 15))
        self.screen.blit(miss_surf, (rect_x + 20, rect_y + 45))

    def clear_screen(self):  
        # --- очистка экрана ---
        self.screen.fill(WHITE)
        pygame.display.flip()

    def show_top5(self):
        # Вывод топ-5, заголовок по центру,
        # функция my_fn_table_passive_2(screen, columns, data)
        top5 = self.db.get_top5()
        if not top5:
            # если база пуста, то сообщить
            font = pygame.font.SysFont("arial", 35)
            self.screen.fill(WHITE)
            text = "Топ 5 игроков пока пуст"
            surf = font.render(text, True, BLACK)
            rect = surf.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2))
            self.screen.blit(surf, rect)
            pygame.display.flip()
            pygame.time.wait(5000)
            return

        # Формат данных: [[индекс, name, datetime, result, level], ...]
        # Передаем в my_fn_table_passive_2 как есть
        self.screen.fill(WHITE)
        # Заголовок по центру (сгруппируем для удобства)
        font_header = pygame.font.SysFont("arial", 28, bold=True)
        header_text = "Рейтинг 5 лучших игроков:"
        header_surf = font_header.render(header_text, True, BLACK)
        header_rect = header_surf.get_rect(center=(SCREEN_WIDTH//2, 28))
        self.screen.blit(header_surf, header_rect)

        # Условимся, что my_fn_table_passive_2 рисует с отступом от текущ позиции
        # Вызываем её на скрин
        my_fn_table_passive_2(self.screen, columns, top5)

        pygame.display.flip()
        pygame.time.wait(5000) 
        # --- пауза 5 секунд ---

        self.clear_screen()

    def get_nick(self): 
        # --- берем ник пользователя. мышь не активна ---
        # Ввод никнейма до Enter
        font = pygame.font.SysFont("arial", 28)
        input_box = pygame.Rect(SCREEN_WIDTH//2 - 200, SCREEN_HEIGHT//2 - 25, 400, 50)
        color_inactive = pygame.Color('lightskyblue3')
        color_active = pygame.Color('dodgerblue2')
        color = color_inactive
        active = False
        text = ''
        done = False

        self.screen.fill(WHITE)
        prompt = font.render("Введите свой никнейм Игрока (enter)", True, BLACK)
        self.screen.blit(prompt, (SCREEN_WIDTH//2 - prompt.get_width()//2, SCREEN_HEIGHT//2 - 80))
        pygame.display.flip()

        while not done:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if input_box.collidepoint(event.pos):
                        active = not active
                    else:
                        active = False
                    color = color_active if active else color_inactive
                elif event.type == pygame.KEYDOWN:
                    if active:
                        if event.key == pygame.K_RETURN:
                            done = True
                        elif event.key == pygame.K_BACKSPACE:
                            text = text[:-1]
                        else:
                            # Ограничим длину ника
                            if len(text) < 20:
                                text += event.unicode

            self.screen.fill(WHITE)
            self.screen.blit(prompt, (SCREEN_WIDTH//2 - prompt.get_width()//2, SCREEN_HEIGHT//2 - 80))
            # отрисовка input_box
            pygame.draw.rect(self.screen, color, input_box, 2)

            txt_surface = font.render(text, True, BLACK)
            self.screen.blit(txt_surface, (input_box.x + 10, input_box.y + 10))

            pygame.display.flip()
            self.clock.tick(FPS)

        # Очищаем экран после ввода
        self.clear_screen()

        nick = text.strip()
        if not nick:
            nick = "Аноним"
        return nick

    def choose_level(self): 
        # --- Выбор уровня сложности игры от этого зависит скорость полета мяча ---
        font = pygame.font.SysFont("arial", 32)
        title_font = pygame.font.SysFont("arial", 40, bold=True)

        options = ["Новичок", "Специалист", "Эксперт"]
        speeds = {"Новичок": 3, "Специалист": 5, "Эксперт": 7}
        selected = 0

        # Функция отрисовки меню выбора уровня сложности
        def draw_menu():
            self.screen.fill(WHITE)
            title_text = title_font.render("Выбор уровня сложности игры:", True, BLACK)
            self.screen.blit(title_text, (SCREEN_WIDTH//2 - title_text.get_width()//2, 120))

            for i, option in enumerate(options):
                if i == selected:
                    color = BLUE
                    pygame.draw.rect(self.screen, GRAY, (SCREEN_WIDTH // 2 - 150, 200 + i * 70, 300, 50))
                else:
                    color = BLACK
                option_text = font.render(option, True, color)
                self.screen.blit(option_text, (SCREEN_WIDTH//2 - option_text.get_width()//2, 210 + i * 70))
            pygame.display.flip()

        choosing = True
        while choosing:
            draw_menu()
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_UP:
                        selected = (selected - 1) % len(options)
                    elif event.key == pygame.K_DOWN:
                        selected = (selected + 1) % len(options)
                    elif event.key == pygame.K_RETURN:
                        choosing = False
                    elif event.key == pygame.K_ESCAPE:
                        # Подтверждение выхода
                        res = my_fn_mod_ok_cancel(self.screen, "Подтверждение", "Вы хотите выйти из Игры? \n Нажмите ОК или Cancel и Выберите действие.", mpicture1)
                        if res:
                            pygame.quit()
                            sys.exit()
                        else:
                            # продолжаем выбор
                            pass
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    # Проверим клик по опциям:
                    mx, my = event.pos
                    for i in range(len(options)):
                        rect = pygame.Rect(SCREEN_WIDTH // 2 - 150, 200 + i * 70, 300, 50)
                        if rect.collidepoint(mx, my):
                            selected = i
                            choosing = False

            self.clock.tick(FPS)

        level = options[selected]
        speed = speeds[level]
        self.clear_screen()
        return level, speed

    def show_rules(self):
        my_fn_mod_info(self.screen, "Правила игры PingPong:", 
                       "1. Вам предложат ввести ваше ФИО (никнейм).  \n"
                       "2. Вам предложат выбрать уровень сложности игры.  \n"
                       "3. Вам нужно набрать максимальное число баллов обыгрывая компьютер,  \n"
                       " но, после 5 пропущенных вами мячей игра будет закончена ...  \n"
                       "4. Если вы войдете в пятерку лучших  \n"
                       " мы покажем ваше место в 5 лучших!", mpicture2)

    def game_over(self):
        # Запись результатов
        now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.db.add_player_result(self.nick, now_str, self.score, self.level)

        # Проверяем топ-5
        top5 = self.db.get_top5()

        # Проверяем, вошел ли игрок в топ-5
        place = None
        for row in top5:
            idx, name, dt, res, lvl = row
            if name == self.nick and res == self.score and lvl == self.level:
                place = idx
                break

        if place is not None:
            # Поздравляем
            my_fn_confetti(self.screen, "Поздравляем вас! \n Вы вошли в число лучших игроков!", 'congrats.wav')

        # Повторный вывод рейтинга 
        self.show_top5()

    def run(self):
        # Проверяем базу - уже в DBManager при инициализации

        # Выводим правила
        self.show_rules()

        # Запрос ника
        self.nick = self.get_nick()

        # Выбор уровня сложности
        self.level, self.ball_speed = self.choose_level()
        print("уровень сложности и скорость мяча: ", self.level, self.ball_speed)

        # Инициализируем мяч с выбранной скоростью
        self.ball = Ball(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2, self.screen, self.ball_speed)

        # вывод топ-5 лучших игроков до старта (по условию 2)
        self.show_top5()

        # Начинаем игровой цикл
        font = pygame.font.SysFont("arial", 20)
        last_msg_time = 0

        while self.running:
            self.clock.tick(FPS)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False

                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        # ESC -> подтверждение выхода
                        res = my_fn_mod_ok_cancel(self.screen, "Подтверждение", "Вы хотите выйти из Игры? \n Нажмите ОК или Cancel и Выберите действие.", mpicture1)
                        if res:
                            self.running = False
                        else:
                            # возобновляем игру
                            pass

            keys = pygame.key.get_pressed()
            if keys[pygame.K_UP]:
                self.paddle.move_up()
            if keys[pygame.K_DOWN]:
                self.paddle.move_down()

            # Обновление мяча
            prev_x = self.ball.x
            self.ball.update(self.paddle.rect)

            # Проверка очков и пропущенных мячей
            # Логика: если мяч коснулся левой стены -> игрок пропустил мяч
            if self.ball.x - self.ball.RADIUS <= 0:
                self.misses += 1
                if self.misses < self.max_misses:
                    self.display_message("На один мяч меньше!", RED, duration=2.0)
                    # Reset ball
                    self.ball.reset()
                else:
                    # Последний мяч пропущен
                    self.display_message("Игра закончена! :(", DARK_RED, duration=2.0, bold=True)
                    pygame.display.flip()
                    # Маленькая пауза, чтобы сообщение отобразилось
                    pygame.time.delay(2000)
                    self.running = False
                    break

            # Если мяч отразился от ракетки (то есть повернулась скорость по x с минус на плюс)
            # Проверим условие отражения:
            # Движение мяча по оси Х в прошлый момент было отрицательным, сейчас — положительным -> очко игрока
            if prev_x >= self.ball.x and self.ball.speed_x > 0:
                self.score += 1
                self.display_message("Отлично!  Еще очко.", BLUE, duration=2.0)
            #else:
            #    print("Очки не считаются!!! prev_x > self.ball.x and self.ball.speed_x > 0: ", prev_x,self.ball.x,self.ball.speed_x )
                
            # Отрисовка экрана
            self.screen.fill(WHITE)
            self.paddle.draw()
            self.ball.draw()
            self.draw_scoreboard()
            self.draw_messages()

            pygame.display.flip()

            # Таймер сообщения
            if self.msg_timer > 0:
                self.msg_timer -= 1 / FPS
                if self.msg_timer <= 0:
                    self.msg = ""

        # Игра закончилась
        self.game_over()
        self.db.close()


def main(): # --- инициализация игры. запуск. завершение  ---
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Игра PingPong - Инжинириум - автор: КАВ, 2026.")

    game = Game(screen)
    game.run()
    pygame.quit()
    sys.exit()

 # --- запуск игры. определяем этот файл как основной для запуска с помощью __name__ == "__main__"  ---
if __name__ == "__main__":
    main()
