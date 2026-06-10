import pygame

def quit(event):
    if event.type == pygame.QUIT:
        pygame.quit()

def start(screen, start_time, my_font, clock):

    alpha = 255
    fade = False
    titles = [
    my_font.render("Sonder | the feeling one has on realizing that", True, (255,255,255)),
    my_font.render(" that every other individual one sees", True, (255,255,255)),
    my_font.render(" has a life as full and real as one’s own,", True, (255,255,255)),
    my_font.render(" in which they are the central character", True, (255,255,255)),
    my_font.render(" and others, including oneself, have", True, (255,255,255)),
    my_font.render(" secondary or insignificant roles.", True, (255,255,255))
    ]
    startup = True
    while startup:

        for event in pygame.event.get():
            quit(event)

        screen.fill((0,0,0))

        if pygame.time.get_ticks() - start_time > 10000:
            fade = True

        if fade and alpha > 0:
            alpha = max(0, alpha - 2)

        y = 250
        x = 380
        i = 0
        for title in titles:
            if i >= 1:
                x = 480
                title.set_alpha(alpha)
                screen.blit(title, (x, y))
            else:
                title.set_alpha(alpha)
                screen.blit(title, (x, y))
            i += 1
            y += 30

        pygame.display.flip()

        if alpha == 0:
            startup = False
            break

        clock.tick(60)

class Button:
    def __init__(self, x, y, width, height, text, font):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = font.render(text, True, (255, 255, 255))
        self.text_rect = self.text.get_rect(center=self.rect.center)
        self.hovered = False

    def draw(self, screen):
        color = (80, 80, 80) if self.hovered else (40, 40, 40)
        pygame.draw.rect(screen, color, self.rect, border_radius=8)
        pygame.draw.rect(screen, (180, 180, 180), self.rect, width=1, border_radius=8)
        screen.blit(self.text, self.text_rect)

    def update(self, mouse_pos):
        self.hovered = self.rect.collidepoint(mouse_pos)

    def is_clicked(self, event):
        return (event.type == pygame.MOUSEBUTTONDOWN and
                event.button == 1 and
                self.rect.collidepoint(event.pos))


def main_menu(screen, my_font, clock):
    title = my_font.render("Sonder", True, (255, 255, 255))
    title_rect = title.get_rect(center=(700, 280))

    btn_start = Button(575, 370, 250, 55, "Start Game", my_font)
    btn_quit  = Button(575, 445, 250, 55, "Quit",       my_font)

    while True:
        mouse_pos = pygame.mouse.get_pos()
        btn_start.update(mouse_pos)
        btn_quit.update(mouse_pos)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return "quit"
            if btn_start.is_clicked(event):
                return "game"
            if btn_quit.is_clicked(event):
                pygame.quit()
                return "quit"

        screen.fill((0, 0, 0))
        screen.blit(title, title_rect)
        btn_start.draw(screen)
        btn_quit.draw(screen)

        pygame.display.flip()
        clock.tick(60)

        return "menu"


def game(screen, my_font, clock, rooms):
    current_room = "Bedroom" # PLACEHOLDER UPDATE TO CALL ROOM FROM SAVE FILE DONT FORGET THIS DUMBASS 
    i = rooms.index(current_room)

    btn_menu = Button(20, 20, 180, 45, "Main Menu", my_font)
    current_room = "Bedroom" # PLACEHOLDER UPDATE TO CALL ROOM FROM SAVE FILE DONT FORGET THIS DUMBASS
    i = rooms.index(current_room)

    SCREEN_W, SCREEN_H = screen.get_size()
    EDGE_ZONE = 100  # px wide clickable strip on each side

    while True:
        mouse_pos = pygame.mouse.get_pos()
        btn_menu.update(mouse_pos)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return "quit"

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return "menu"
                if event.key == pygame.K_LEFT and i > 0:
                    i -= 1
                if event.key == pygame.K_RIGHT and i < len(rooms) - 1:
                    i += 1

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                x, y = event.pos
                if mouse_pos[1] < SCREEN_H:  # anywhere on screen vertically
                    if x < EDGE_ZONE and i > 0:
                        i -= 1
                    elif x > SCREEN_W - EDGE_ZONE and i < len(rooms) - 1:
                        i += 1

            if btn_menu.is_clicked(event):
                return "menu"

        current_room = rooms[i]
        
        # Game Logic

        if current_room == rooms[0][1]:
            screen.blit(rooms[0][1], (0, 0)) 
            pass
        elif current_room == rooms[1][1]:
            screen.blit(rooms[1][1], (0, 0)) 
            pass
        elif current_room == rooms[2][1]:
            screen.blit(rooms[2][1], (0, 0)) 
            pass
        elif current_room == rooms[3][1]:
            screen.blit(rooms[3][1], (0, 0)) 
            pass
        elif current_room == rooms[4]:
            screen.blit(rooms[4][1], (0, 0)) 
            # PLACE CHARACTERS OR OBJECTS BELLOW HERE
            pass


        
        btn_menu.draw(screen)
        left_btn.draw(screen)
        right_btn.draw(screen)

        pygame.display.flip()
        clock.tick(60)