import pygame
import sys
import math
import random

# -- Самописный модуль с функциями построения таблиц активных/пассивных, графиков, модальных окон... --- #


pygame.init()
pygame.font.init()

# Цвета
COLORS = {
    "black": (0, 0, 0),
    "white": (255, 255, 255),
    "gray": (200, 200, 200),
    "light_gray": (230, 230, 230),
    "highlight": (180, 220, 240),
    "red": (220, 50, 50),
    "green": (50, 220, 50),
    "blue": (50, 120, 220),
    "yellow": (240, 220, 50),
    "purple": (160, 60, 160),
    "pink": (255, 100, 180),
}

# Шрифты
FONT_NAME = pygame.font.get_default_font()
FONT = pygame.font.SysFont(FONT_NAME, 18)
FONT_BOLD = pygame.font.SysFont(FONT_NAME, 24, bold=True)
FONT_15EM = pygame.font.SysFont(FONT_NAME, 24, bold=False)


def f_render_text_center(surface, text, rect, font, color):
    txt_surf = font.render(str(text), True, color)
    txt_rect = txt_surf.get_rect(center=rect.center)
    surface.blit(txt_surf, txt_rect)


def f_scale_image(image, max_w, max_h):
    w, h = image.get_size()
    scale = min(max_w / w, max_h / h)
    new_size = (int(w * scale), int(h * scale))
    return pygame.transform.smoothscale(image, new_size)


def f_split_text_lines(text, font, max_width):
    words = text.split(' ')
    lines = []
    cur_line = ""
    for word in words:
        test_line = (cur_line + " " + word).strip()
        if font.size(test_line)[0] <= max_width:
            cur_line = test_line
        else:
            if cur_line:
                lines.append(cur_line)
            cur_line = word
    if cur_line:
        lines.append(cur_line)
    return lines


# -------------------------- ПАССИВНЫЕ ТАБЛИЦЫ ---------------------------

def my_fn_table_passive_1(screen, col_names, data, start_y=50):
    f_table_draw_passive(screen, col_names, data, start_y, variant=1)


def my_fn_table_passive_2(screen, col_names, data, start_y=50):
    f_table_draw_passive(screen, col_names, data, start_y, variant=2)


def my_fn_table_passive_3(screen, col_names, data, start_y=50):
    f_table_draw_passive(screen, col_names, data, start_y, variant=3)


def f_table_draw_passive(screen, col_names, data, start_y, variant=1):
    w = screen.get_width()
    cols = len(col_names)
    rows = len(data)
    col_w, row_h = 120, 30
    total_w = cols * col_w
    x0 = (w - total_w) // 2
    y0 = start_y

    if variant == 1:
        header_bg = COLORS["white"]
        header_fg = COLORS["black"]
        row_colors = [COLORS["white"], COLORS["light_gray"]]
    elif variant == 2:
        header_bg = COLORS["blue"]
        header_fg = COLORS["white"]
        row_colors = [COLORS["white"], COLORS["light_gray"]]
    elif variant == 3:
        header_bg = COLORS["gray"]
        header_fg = COLORS["black"]
        row_colors = [COLORS["white"], (180, 220, 220)]
    else:
        header_bg = COLORS["white"]
        header_fg = COLORS["black"]
        row_colors = [COLORS["white"], COLORS["light_gray"]]

    header_font = FONT_BOLD if variant == 3 else FONT

    # Заголовок
    for i, col in enumerate(col_names):
        rect = pygame.Rect(x0 + i * col_w, y0, col_w, row_h)
        pygame.draw.rect(screen, header_bg, rect)
        pygame.draw.rect(screen, COLORS["black"], rect, 1)
        f_render_text_center(screen, col, rect, header_font, header_fg)

    # Данные
    for r in range(rows):
        bg = row_colors[r % 2]
        rect_row = pygame.Rect(x0, y0 + (r + 1) * row_h, total_w, row_h)
        pygame.draw.rect(screen, bg, rect_row)
        for c in range(cols):
            rect_cell = pygame.Rect(x0 + c * col_w, y0 + (r + 1) * row_h, col_w, row_h)
            pygame.draw.rect(screen, COLORS["black"], rect_cell, 1)
            val = str(data[r][c]) if c < len(data[r]) else ""
            f_render_text_center(screen, val, rect_cell, FONT, COLORS["black"])


# -------------------------- АКТИВНЫЕ ТАБЛИЦЫ ---------------------------

def my_fn_table_active_1(screen, col_names, data, start_y, mouse_pos):
    f_table_draw_active(screen, col_names, data, start_y, mouse_pos, variant=1)


def my_fn_table_active_2(screen, col_names, data, start_y, mouse_pos):
    f_table_draw_active(screen, col_names, data, start_y, mouse_pos, variant=2)


def my_fn_table_active_3(screen, col_names, data, start_y, mouse_pos):
    f_table_draw_active(screen, col_names, data, start_y, mouse_pos, variant=3)


def f_table_draw_active(screen, col_names, data, start_y, mouse_pos, variant=1):
    w = screen.get_width()
    cols = len(col_names)
    rows = len(data)
    col_w, row_h = 120, 30
    total_w = cols * col_w
    x0 = (w - total_w) // 2
    y0 = start_y

    row_idx = None
    if x0 <= mouse_pos[0] <= x0 + total_w and y0 + row_h <= mouse_pos[1] <= y0 + (rows + 1) * row_h:
        row_idx = (mouse_pos[1] - y0 - row_h) // row_h

    if variant == 1:
        header_bg = COLORS["white"]
        header_fg = COLORS["black"]
        row_colors = [COLORS["white"], COLORS["light_gray"]]
    elif variant == 2:
        header_bg = COLORS["blue"]
        header_fg = COLORS["white"]
        row_colors = [COLORS["white"], COLORS["light_gray"]]
    elif variant == 3:
        header_bg = COLORS["gray"]
        header_fg = COLORS["black"]
        row_colors = [COLORS["white"], (180, 220, 220)]
    else:
        header_bg = COLORS["white"]
        header_fg = COLORS["black"]
        row_colors = [COLORS["white"], COLORS["light_gray"]]

    header_font = FONT_BOLD if variant == 3 else FONT

    # Заголовок
    for i, col in enumerate(col_names):
        rect = pygame.Rect(x0 + i * col_w, y0, col_w, row_h)
        pygame.draw.rect(screen, header_bg, rect)
        pygame.draw.rect(screen, COLORS["black"], rect, 1)
        f_render_text_center(screen, col, rect, header_font, header_fg)

    # Данные
    for r in range(rows):
        bg = COLORS["highlight"] if r == row_idx else row_colors[r % 2]
        rect_row = pygame.Rect(x0, y0 + (r + 1) * row_h, total_w, row_h)
        pygame.draw.rect(screen, bg, rect_row)
        for c in range(cols):
            rect_cell = pygame.Rect(x0 + c * col_w, y0 + (r + 1) * row_h, col_w, row_h)
            pygame.draw.rect(screen, COLORS["black"], rect_cell, 1)
            val = str(data[r][c]) if c < len(data[r]) else ""
            f_render_text_center(screen, val, rect_cell, FONT, COLORS["black"])


# -------------------------- МОДАЛЬНЫЕ ОКНА ---------------------------

def my_fn_mod_info(screen, title, message, img_path=None):
    return f_modal_message(screen, title, message, img_path)


def my_fn_mod_ok_cancel(screen, title, message, img_path=None):
    return f_modal_ok_cancel(screen, title, message, img_path)


def my_fn_mod_input(screen, title, message, img_path=None):
    return f_modal_input(screen, title, message, img_path)


def f_modal_message(screen, title, message, img_path):
    w, h = screen.get_size()
    win_w, win_h = int(0.6 * w), int(0.6 * h)
    win_rect = pygame.Rect((w - win_w) // 2, (h - win_h) // 2, win_w, win_h)
    surface = pygame.Surface((win_w, win_h))
    clock = pygame.time.Clock()
    btn_w, btn_h = 100, 40
    btn_rect = pygame.Rect((win_w - btn_w) // 2, win_h - btn_h - 15, btn_w, btn_h)
    cross_rect = pygame.Rect(win_w - 30, 5, 25, 25)
    img = None
    if img_path:
        try:
            raw_img = pygame.image.load(img_path).convert_alpha()
            max_w, max_h = win_w - 40, win_h - 150
            img = f_scale_image(raw_img, max_w, max_h)
        except Exception:
            img = None
    running = True
    result = False
    while running:
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                mx, my = e.pos
                rel_x, rel_y = mx - win_rect.left, my - win_rect.top
                if btn_rect.collidepoint(rel_x, rel_y):
                    result = True
                    running = False
                elif cross_rect.collidepoint(rel_x, rel_y):
                    result = False
                    running = False

        surface.fill(COLORS["white"])
        pygame.draw.rect(surface, COLORS["black"], surface.get_rect(), 3)
        title_surf = FONT_BOLD.render(title, True, COLORS["black"])
        surface.blit(title_surf, ((win_w - title_surf.get_width()) // 2, 10))

        pygame.draw.line(surface, COLORS["red"], (cross_rect.left + 5, cross_rect.top + 5), (cross_rect.right - 5, cross_rect.bottom - 5), 3)
        pygame.draw.line(surface, COLORS["red"], (cross_rect.right - 5, cross_rect.top + 5), (cross_rect.left + 5, cross_rect.bottom - 5), 3)

        y_off = 50
        for line in message.split('\n'):
            msg_surf = FONT.render(line, True, COLORS["black"])
            surface.blit(msg_surf, ((win_w - msg_surf.get_width()) // 2, y_off))
            y_off += msg_surf.get_height() + 5

        if img:
            img_rect = img.get_rect(center=(win_w // 2, y_off + img.get_height() // 2))
            surface.blit(img, img_rect)
            y_off += img.get_height() + 15

        pygame.draw.rect(surface, COLORS["blue"], btn_rect)
        btn_text = FONT.render("ОК", True, COLORS["white"])
        surface.blit(btn_text, (btn_rect.centerx - btn_text.get_width() // 2, btn_rect.centery - btn_text.get_height() // 2))

        screen.fill(COLORS["gray"])
        screen.blit(surface, win_rect.topleft)
        pygame.display.flip()
        clock.tick(30)
    return result


def f_modal_ok_cancel(screen, title, message, img_path):
    w, h = screen.get_size()
    win_w, win_h = int(0.6 * w), int(0.6 * h)
    win_rect = pygame.Rect((w - win_w) // 2, (h - win_h) // 2, win_w, win_h)
    surface = pygame.Surface((win_w, win_h))
    clock = pygame.time.Clock()

    btn_w, btn_h = 100, 40
    gap = 20
    btn_ok_rect = pygame.Rect((win_w - 2 * btn_w - gap) // 2, win_h - btn_h - 15, btn_w, btn_h)
    btn_cancel_rect = pygame.Rect(btn_ok_rect.right + gap, btn_ok_rect.top, btn_w, btn_h)
    cross_rect = pygame.Rect(win_w - 30, 5, 25, 25)
    img = None
    if img_path:
        try:
            raw_img = pygame.image.load(img_path).convert_alpha()
            max_w, max_h = win_w - 40, win_h - 150
            img = f_scale_image(raw_img, max_w, max_h)
        except Exception:
            img = None

    running = True
    result = False
    while running:
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                mx, my = e.pos
                rel_x, rel_y = mx - win_rect.left, my - win_rect.top
                if btn_ok_rect.collidepoint(rel_x, rel_y):
                    result = True
                    running = False
                elif btn_cancel_rect.collidepoint(rel_x, rel_y) or cross_rect.collidepoint(rel_x, rel_y):
                    result = False
                    running = False

        surface.fill(COLORS["white"])
        pygame.draw.rect(surface, COLORS["black"], surface.get_rect(), 3)
        title_surf = FONT_BOLD.render(title, True, COLORS["black"])
        surface.blit(title_surf, ((win_w - title_surf.get_width()) // 2, 10))

        pygame.draw.line(surface, COLORS["red"], (cross_rect.left + 5, cross_rect.top + 5), (cross_rect.right - 5, cross_rect.bottom - 5), 3)
        pygame.draw.line(surface, COLORS["red"], (cross_rect.right - 5, cross_rect.top + 5), (cross_rect.left + 5, cross_rect.bottom - 5), 3)

        y_off = 50
        for line in message.split('\n'):
            msg_surf = FONT.render(line, True, COLORS["black"])
            surface.blit(msg_surf, ((win_w - msg_surf.get_width()) // 2, y_off))
            y_off += msg_surf.get_height() + 5

        if img:
            img_rect = img.get_rect(center=(win_w // 2, y_off + img.get_height() // 2))
            surface.blit(img, img_rect)
            y_off += img.get_height() + 15

        pygame.draw.rect(surface, COLORS["blue"], btn_ok_rect)
        btn_ok_text = FONT.render("ОК", True, COLORS["white"])
        surface.blit(btn_ok_text, (btn_ok_rect.centerx - btn_ok_text.get_width() // 2, btn_ok_rect.centery - btn_ok_text.get_height() // 2))

        pygame.draw.rect(surface, COLORS["gray"], btn_cancel_rect)
        btn_cancel_text = FONT.render("Cancel", True, COLORS["black"])
        surface.blit(btn_cancel_text, (btn_cancel_rect.centerx - btn_cancel_text.get_width() // 2, btn_cancel_rect.centery - btn_cancel_text.get_height() // 2))

        screen.fill(COLORS["gray"])
        screen.blit(surface, win_rect.topleft)
        pygame.display.flip()
        clock.tick(30)
    return result


def f_modal_input(screen, title, message, img_path):
    w, h = screen.get_size()
    win_w, win_h = int(0.6 * w), int(0.6 * h)
    win_rect = pygame.Rect((w - win_w) // 2, (h - win_h) // 2, win_w, win_h)
    surface = pygame.Surface((win_w, win_h))
    clock = pygame.time.Clock()

    btn_w, btn_h = 100, 40
    gap = 20
    btn_ok_rect = pygame.Rect((win_w - 2 * btn_w - gap) // 2, win_h - btn_h - 15, btn_w, btn_h)
    btn_cancel_rect = pygame.Rect(btn_ok_rect.right + gap, btn_ok_rect.top, btn_w, btn_h)
    cross_rect = pygame.Rect(win_w - 30, 5, 25, 25)
    img = None
    if img_path:
        try:
            raw_img = pygame.image.load(img_path).convert_alpha()
            max_w, max_h = win_w - 110, win_h - 200      #40  280
            img = f_scale_image(raw_img, max_w, max_h)
        except Exception:
            img = None

    input_rect = pygame.Rect(20, 100, win_w - 40, 35)
    user_text = ""
    input_active = False

    running = True
    result = ""

    while running:
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                mx, my = e.pos
                rel_x, rel_y = mx - win_rect.left, my - win_rect.top
                if btn_ok_rect.collidepoint(rel_x, rel_y):
                    result = user_text
                    running = False
                elif btn_cancel_rect.collidepoint(rel_x, rel_y) or cross_rect.collidepoint(rel_x, rel_y):
                    result = ""
                    running = False
                elif input_rect.collidepoint(rel_x, rel_y):
                    input_active = True
                else:
                    input_active = False
            elif e.type == pygame.KEYDOWN and input_active:
                if e.key == pygame.K_BACKSPACE:
                    user_text = user_text[:-1]
                elif e.key == pygame.K_RETURN:
                    result = user_text
                    running = False
                else:
                    if len(user_text) < 50 and e.unicode.isprintable():
                        user_text += e.unicode

        surface.fill(COLORS["white"])
        pygame.draw.rect(surface, COLORS["black"], surface.get_rect(), 3)

        title_surf = FONT_BOLD.render(title, True, COLORS["black"])
        surface.blit(title_surf, ((win_w - title_surf.get_width()) // 2, 10))

        pygame.draw.line(surface, COLORS["red"], (cross_rect.left + 5, cross_rect.top + 5), (cross_rect.right - 5, cross_rect.bottom - 5), 3)
        pygame.draw.line(surface, COLORS["red"], (cross_rect.right - 5, cross_rect.top + 5), (cross_rect.left + 5, cross_rect.bottom - 5), 3)

        y_off = 50
        for line in message.split('\n'):
            msg_surf = FONT.render(line, True, COLORS["black"])
            surface.blit(msg_surf, ((win_w - msg_surf.get_width()) // 2, y_off))
            y_off += msg_surf.get_height() + 5

        # Поле ввода
        color_box = COLORS["white"] if input_active else COLORS["light_gray"]
        pygame.draw.rect(surface, color_box, input_rect, 0)
        pygame.draw.rect(surface, COLORS["black"], input_rect, 2)

        txt_surf = FONT.render(user_text, True, COLORS["black"])
        surface.blit(txt_surf, (input_rect.x + 5, input_rect.y + (input_rect.height - txt_surf.get_height()) // 2))

        if img:
            y_im = y_off + 10
            img_rect = img.get_rect(center=(win_w // 2, y_im + img.get_height() // 2 + 50))
            surface.blit(img, img_rect)

        # Кнопки
        pygame.draw.rect(surface, COLORS["blue"], btn_ok_rect)
        btn_ok_text = FONT.render("ОК", True, COLORS["white"])
        surface.blit(btn_ok_text, (btn_ok_rect.centerx - btn_ok_text.get_width() // 2, btn_ok_rect.centery - btn_ok_text.get_height() // 2))

        pygame.draw.rect(surface, COLORS["gray"], btn_cancel_rect)
        btn_cancel_text = FONT.render("Cancel", True, COLORS["black"])
        surface.blit(btn_cancel_text, (btn_cancel_rect.centerx - btn_cancel_text.get_width() // 2, btn_cancel_rect.centery - btn_cancel_text.get_height() // 2))

        screen.fill(COLORS["gray"])
        screen.blit(surface, win_rect.topleft)
        pygame.display.flip()
        clock.tick(30)

    return result


# -------------------------- ГРАФИКИ ---------------------------

def my_fn_graph(screen, values, labels, chart_type, title):
    w, h = screen.get_size()
    margin = 80
    plot_rect = pygame.Rect(margin, margin + 50, w - 2 * margin, h - 2 * margin - 50)
    screen.fill(COLORS["white"])

    font_title = FONT_BOLD
    font_label = FONT

    title_surf = font_title.render(title, True, COLORS["black"])
    screen.blit(title_surf, ((w - title_surf.get_width()) // 2, 10))

    n = len(values)
    total = sum(values) if sum(values) != 0 else 1
    colors = [COLORS["blue"], COLORS["red"], COLORS["green"], COLORS["yellow"], COLORS["purple"], COLORS["pink"]]

    if chart_type.lower() == "bar":
        max_val = max(values) or 1
        bar_w = plot_rect.width // n
        for i, val in enumerate(values):
            bar_h = int((val / max_val) * (plot_rect.height - 50))
            x = plot_rect.left + i * bar_w
            y = plot_rect.bottom - bar_h
            color = colors[i % len(colors)]
            pygame.draw.rect(screen, color, (x + 5, y, bar_w - 10, bar_h))
            label_surf = font_label.render(str(labels[i]), True, COLORS["black"])
            screen.blit(label_surf, (x + bar_w // 2 - label_surf.get_width() // 2, plot_rect.bottom + 5))
            val_surf = font_label.render(str(val), True, COLORS["black"])
            screen.blit(val_surf, (x + bar_w // 2 - val_surf.get_width() // 2, y - 20))

    elif chart_type.lower() == "pie":
        center = plot_rect.center
        radius = min(plot_rect.width, plot_rect.height) // 3
        start_angle = 0.0
        for i, val in enumerate(values):
            portion = val / total
            sweep = portion * 2 * math.pi
            color = colors[i % len(colors)]

            points = [center]
            steps = max(2, int(sweep * 60))
            for j in range(steps + 1):
                angle = start_angle + (j / steps) * sweep
                x = center[0] + math.cos(angle) * radius
                y = center[1] + math.sin(angle) * radius
                points.append((x, y))
            pygame.draw.polygon(screen, color, points)
            start_angle += sweep

        legend_x = plot_rect.right - 150
        legend_y = plot_rect.top + 20
        for i, label in enumerate(labels):
            rect = pygame.Rect(legend_x, legend_y + i * 30, 20, 20)
            pygame.draw.rect(screen, colors[i % len(colors)], rect)
            label_surf = font_label.render(label, True, COLORS["black"])
            screen.blit(label_surf, (legend_x + 30, legend_y + i * 30))

    elif chart_type.lower() == "line":
        max_val = max(values)
        min_val = min(values)
        if max_val == min_val:
            max_val += 1
            min_val -= 1

        left = plot_rect.left + 50
        bottom = plot_rect.bottom - 40
        width = plot_rect.width - 70
        height = plot_rect.height - 80

        pygame.draw.line(screen, COLORS["black"], (left, plot_rect.top + 10), (left, bottom), 2)
        pygame.draw.line(screen, COLORS["black"], (left, bottom), (plot_rect.right - 10, bottom), 2)

        steps = 5
        for i in range(steps + 1):
            y = bottom - i * height / steps
            val = min_val + (max_val - min_val) * i / steps

            # Пунктир сетки
            for x_dash in range(left, plot_rect.right - 10, 7):
                pygame.draw.line(screen, COLORS["gray"], (x_dash, y), (x_dash + 3, y), 1)

            pygame.draw.line(screen, COLORS["gray"], (left, y), (plot_rect.right - 10, y), 1)
            val_surf = FONT.render(f"{val:.1f}", True, COLORS["black"])
            screen.blit(val_surf, (left - val_surf.get_width() - 10, y - val_surf.get_height() // 2))

        n = len(values)
        if n < 2:
            n = 2
        x_spacing = width / (n - 1)
        points = []
        for i, val in enumerate(values):
            x = left + i * x_spacing
            y = bottom - (val - min_val) * height / (max_val - min_val)
            points.append((x, y))

        if len(points) > 1:
            pygame.draw.lines(screen, COLORS["blue"], False, points, 3)

        for p in points:
            pygame.draw.circle(screen, COLORS["red"], (int(p[0]), int(p[1])), 6)

        for i, label in enumerate(labels):
            x = left + i * x_spacing
            label_surf = FONT.render(str(label), True, COLORS["black"])
            label_rect = label_surf.get_rect(center=(x, bottom + 20))
            screen.blit(label_surf, label_rect)

    pygame.display.flip()


# -------------------------- КОНФЕТТИ И МИГАЮЩИЙ ТЕКСТ ---------------------------

def my_fn_confetti(screen, text, music_file=None):
    w, h = screen.get_size()
    clock = pygame.time.Clock()

    if music_file:
        try:
            pygame.mixer.music.load(music_file)
            pygame.mixer.music.play()
        except Exception as e:
            print("Music load/play error:", e)

    font = FONT_15EM
    max_width = int(w * 0.9)
    lines = f_split_text_lines(text, font, max_width)

    start_ticks = pygame.time.get_ticks()
    running = True

    while running:
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.mixer.music.stop()
                pygame.quit()
                sys.exit()

        screen.fill(COLORS["black"])

        # Конфетти
        for _ in range(150):
            x = random.randint(0, w)
            y = random.randint(0, h)
            size = random.randint(5, 15)
            color = random.choice([COLORS["red"], COLORS["green"], COLORS["blue"], COLORS["yellow"], COLORS["purple"], COLORS["pink"]])
            pygame.draw.rect(screen, color, (x, y, size, size))

        # Мигающий цвет и белая тонкая обводка
        t = pygame.time.get_ticks()
        color = (
            (t // 100) % 2 * 255,
            0,
            (t // 70) % 2 * 255
        )
        y_off = (h - (len(lines) * (font.get_height() + 5))) // 2
        for line in lines:
            surf = font.render(line, True, color)
            rect = surf.get_rect(center=(w // 2, y_off + font.get_height() / 2))
            # Обводка
            for dx in range(-1, 2):
                for dy in range(-1, 2):
                    if dx == 0 and dy == 0:
                        continue
                    outline_surf = font.render(line, True, COLORS["white"])
                    screen.blit(outline_surf, rect.move(dx, dy))
            screen.blit(surf, rect)
            y_off += font.get_height() + 5

        pygame.display.flip()
        clock.tick(60)

        if pygame.time.get_ticks() - start_ticks > 5000:
            running = False

    pygame.mixer.music.stop()
    screen.fill(COLORS["white"])
    pygame.display.flip()