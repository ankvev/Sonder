import pygame
import json
import os

class Family:
    def __init__(self, name):
        self.name = name
        self.dia_index = 0
        self.relationship = 0
    
    def to_dict(self):
        return {
            "dia_index": self.dia_index,
            "relationship": self.relationship
        }

    def from_dict(self, data):
        self.dia_index = data["dia_index"]
        self.relationship = data["relationship"]

class Interactable:
    def __init__(self, name):
        self.name = name
        self.picked_up = False
        self.given = False

    def to_dict(self):
        return {
            "picked_up": self.picked_up,
            "given": self.given
        }

    def from_dict(self, data):
        self.picked_up = data["picked_up"]
        self.given = data["given"]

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

def save_game(family, items, current_room, ending_prog, slot):
    path = "save.json"
    if os.path.exists(path):
        with open(path) as f:
            all_saves = json.load(f)
    else:
        all_saves = {}

    all_saves[f"slot {slot}"] = {
        "player": {
            "ending_prog": ending_prog,
            "current_room": current_room
        },
        "family": {name: obj.to_dict() for name, obj in family.items()},
        "interactables": {name: obj.to_dict() for name, obj in items.items()}
    }

    with open(path, "w") as f:
        json.dump(all_saves, f, indent=4)

def load_game(family, items, slot):
    path = "save.json"
    if not os.path.exists(path):
        print("No save file found")
        return None, None

    with open(path) as f:
        all_saves = json.load(f)

    if f"slot {slot}" not in all_saves:
        print(f"Slot {slot} is empty")
        return None, None
    
    data = all_saves[f"slot {slot}"]

    for name, obj in family.items():
        obj.from_dict(data["family"][name])
    for name, obj in items.items():
        obj.from_dict(data["interactables"][name])

    # return these so main.py can update its variables
    return data["player"]["current_room"], data["player"]["ending_prog"]

def create_objects():
    family = {
        "Sister":   Family("Sister"),
        "Father":   Family("Father"),
        "Mother":   Family("Mother"),
        "Brother":  Family("Brother")
    }
    items = {
        "bear":       Interactable("bear"),
        "beer":       Interactable("beer"),
        "flowers":    Interactable("flowers"),
        "drumsticks": Interactable("drumsticks")
    }
    return family, items

def get_slot_info(slot):
    path = "save.json"
    if not os.path.exists(path):
        return None
    with open(path) as f:
        all_saves = json.load(f)
    return all_saves.get(f"slot {slot}")  # returns None if slot is empty

def delete_save(slot):
    path = "save.json"
    if not os.path.exists(path):
        return
    with open(path) as f:
        all_saves = json.load(f)
    all_saves[f"slot {slot}"] = None
    with open(path, "w") as f:
        json.dump(all_saves, f, indent=4)

def main_menu(screen, my_font, clock, family, items):
    title = my_font.render("Sonder", True, (255, 255, 255))
    title_rect = title.get_rect(center=(700, 250))

    btn_slot1 = Button(575, 310, 250, 55, "Slot 1", my_font)
    btn_slot2 = Button(575, 385, 250, 55, "Slot 2", my_font)
    btn_slot3 = Button(575, 460, 250, 55, "Slot 3", my_font)
    btn_del = Button(575, 535, 250, 55, "Delete", my_font)
    btn_quit  = Button(575, 610, 250, 55, "Quit",   my_font)

    while True:
        mouse_pos = pygame.mouse.get_pos()
        btn_slot1.update(mouse_pos)
        btn_slot2.update(mouse_pos)
        btn_slot3.update(mouse_pos)
        btn_del.update(mouse_pos)
        btn_quit.update(mouse_pos)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return None, None
            if btn_quit.is_clicked(event):
                pygame.quit()
                return None, None
            for i in range(3):
                if buttons[i].is_clicked(event):
                    slot_data = get_slot_info(i + 1)
                    if slot_data:
                        current_room = slot_data["player"]["current_room"]
                        load_game(family, items, i + 1)
                    else:
                        current_room = "Bedroom"
                        family, items = create_objects()
                    return "game", current_room
            
        screen.fill((0, 0, 0))
        screen.blit(title, title_rect)

        # show slot status next to each button
        slots = [get_slot_info(1), get_slot_info(2), get_slot_info(3)]
        buttons = [btn_slot1, btn_slot2, btn_slot3]

        for i in range(3):
            label = f"Room: {slots[i]['player']['current_room']}" if slots[i] else "Empty"
            status = my_font.render(label, True, (150, 150, 150))
            buttons[i].draw(screen)
            screen.blit(status, (buttons[i].rect.right + 10, buttons[i].rect.centery - 10))

        btn_del.draw(screen)
        btn_quit.draw(screen)
        pygame.display.flip()
        clock.tick(60)

def game(screen, my_font, clock, rooms, current_room):
    btn_menu = Button(20, 20, 180, 45, "Main Menu", my_font)
    
    room_order = ["Bathroom", "Bedroom", "Living Room", "Kitchen", "Basement"]
    i = room_order.index(current_room)

    SCREEN_W, SCREEN_H = screen.get_size()
    EDGE_ZONE = 100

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
                if event.key == pygame.K_RIGHT and i < len(room_order) - 1:
                    i += 1

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                x, y = event.pos
                if y < SCREEN_H:
                    if x < EDGE_ZONE and i > 0:
                        i -= 1
                    elif x > SCREEN_W - EDGE_ZONE and i < len(room_order) - 1:
                        i += 1

            if btn_menu.is_clicked(event):
                return "menu"

        current_room = room_order[i]

        # draw current room
        screen.fill((0, 0, 0))
        screen.blit(rooms[current_room], (0, 0))

        # Game Logic
        if current_room == "Bathroom":
            pass
        elif current_room == "Bedroom":
            pass
        elif current_room == "Living Room":
            pass
        elif current_room == "Kitchen":
            pass
        elif current_room == "Basement":
            pass

        btn_menu.draw(screen)
        pygame.display.flip()
        clock.tick(60)