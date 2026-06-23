import pygame
import json
import os
import sys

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

    def adjust_relationship(self, amount):
        self.relationship += amount

    def dialogue(self, items, action, choice=None):      
        # ===================== SISTER =====================
        if self.name == "Sister":
            if action == "talk":
                return "*she is inconsolable*"
            # Add more Sister interactions later  
        # ===================== BROTHER =====================
        elif self.name == "Brother":
            
            if action == "give_item" and choice == "drumsticks":
                if not items["drumsticks"].given:
                    items["drumsticks"].given = True
                    self.adjust_relationship(2)
                    return "Hey thanks I've been looking for these"
                else:
                    return "I already have those..."
            
            elif action == "ask_concert":
                if choice == "mcr":
                    self.adjust_relationship(1)
                    return "Obviously they're my favourite band"
                elif choice == "taylor":
                    self.adjust_relationship(-1)
                    return "Are you serious...?"
            
            elif action == "click_drumkit":
                if self.relationship >= 3:
                    return "You should try it sometime"
                else:
                    return "Don't touch that"
            
            # Default responses based on relationship
            if self.relationship < 0:
                return "*he ignores you*"
            else:
                return "*he barely looks up from his phone*"
        # ===================== MOTHER =====================
        elif self.name == "Mother":
            if action == "talk":
                return "*she laughs and inhales deeply from her cigarette*"
            # Add more Mother interactions later
        # ===================== FATHER =====================
        elif self.name == "Father":
            if action == "talk":
                return "*he throws the bottle at you, it shatters on the wall next to your head*"
            # Add more Father interactions later

        # Fallback
        return "..."
        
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
    def __init__(self, x, y, file_path, alpha=255, scale=1.0, hover_alpha=150):
        # Load and scale the image
        img = pygame.image.load(file_path).convert_alpha()
        
        if scale != 1.0:
            new_width = int(img.get_width() * scale)
            new_height = int(img.get_height() * scale)
            img = pygame.transform.scale(img, (new_width, new_height))
        
        self.original_image = img
        self.rect = self.original_image.get_rect(topleft=(x, y))
        
        self.alpha = alpha
        self.hover_alpha = hover_alpha
        self.hovered = False

    def update(self, mouse_pos):
        self.hovered = self.rect.collidepoint(mouse_pos)

    def draw(self, screen):
        img = self.original_image.copy()
        
        current_alpha = self.hover_alpha if self.hovered else self.alpha
        img.set_alpha(current_alpha)
        
        screen.blit(img, self.rect)

    def is_clicked(self, event):
        return (event.type == pygame.MOUSEBUTTONDOWN and
                event.button == 1 and
                self.rect.collidepoint(event.pos))

def quit():
        pygame.quit()
        sys.exit()

def start(screen, start_time, my_font, clock):

    alpha = 255
    fade = False
    titles = [
    my_font.render("Sonder | the feeling one has on realising that", True, (255,255,255)),
    my_font.render(" that every other individual one sees", True, (255,255,255)),
    my_font.render(" has a life as full and real as one’s own,", True, (255,255,255)),
    my_font.render(" in which they are the central character", True, (255,255,255)),
    my_font.render(" and others, including oneself, have", True, (255,255,255)),
    my_font.render(" secondary or insignificant roles.", True, (255,255,255))
    ]
    startup = True
    while startup:

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                quit()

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
        return "Bedroom", {"good": 0, "neutral": 0, "bad": 0}

    with open(path) as f:
        all_saves = json.load(f)

    data = all_saves.get(f"slot {slot}")

    if not data:
        print(f"Slot {slot} is empty, starting fresh")
        return "Bedroom", {"good": 0, "neutral": 0, "bad": 0}

    for name, obj in family.items():
        obj.from_dict(data["family"][name])
    for name, obj in items.items():
        obj.from_dict(data["interactables"][name])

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
    btn_clear   = Button(575, 535, 250, 55, "Clear",   my_font)
    btn_confirm = Button(530, 535, 160, 55, "Confirm", my_font)
    btn_cancel  = Button(700, 535, 160, 55, "Cancel",  my_font)
    btn_quit    = Button(575, 610, 250, 55, "Quit",    my_font)

    btn_check1 = Button(510, 310, 55, 55, "", my_font)
    btn_check2 = Button(510, 385, 55, 55, "", my_font)
    btn_check3 = Button(510, 460, 55, 55, "", my_font)

    buttons      = [btn_slot1, btn_slot2, btn_slot3]
    check_buttons = [btn_check1, btn_check2, btn_check3]
    selected     = [False, False, False]

    clearing = False

    while True:
        mouse_pos = pygame.mouse.get_pos()
        for btn in buttons:
            btn.update(mouse_pos)
        for btn in check_buttons:
            btn.update(mouse_pos)
        btn_quit.update(mouse_pos)
        if clearing:
            btn_confirm.update(mouse_pos)
            btn_cancel.update(mouse_pos)
        else:
            btn_clear.update(mouse_pos)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                quit()
                return None, None
            if btn_quit.is_clicked(event):
                quit()
                return None, None

            if not clearing:
                for i in range(3):
                    if buttons[i].is_clicked(event):
                        slot_data = get_slot_info(i + 1)
                        if slot_data:
                            load_game(family, items, i + 1)
                        else:
                            family, items = create_objects()
                        return "game", i+1

                if btn_clear.is_clicked(event):
                    clearing = True
                    selected = [False, False, False]

            else:
                for i in range(3):
                    if check_buttons[i].is_clicked(event):
                        selected[i] = not selected[i]

                if btn_confirm.is_clicked(event):
                    for i in range(3):
                        if selected[i]:
                            delete_save(i + 1)
                    clearing = False
                    selected = [False, False, False]

                if btn_cancel.is_clicked(event):
                    clearing = False
                    selected = [False, False, False]

        screen.fill((0, 0, 0))
        screen.blit(title, title_rect)

        slots = [get_slot_info(1), get_slot_info(2), get_slot_info(3)]

        for i in range(3):
            label = f"Room: {slots[i]['player']['current_room']}" if slots[i] else "Empty"
            status = my_font.render(label, True, (150, 150, 150))
            buttons[i].draw(screen)
            screen.blit(status, (buttons[i].rect.right + 10, buttons[i].rect.centery - 10))

            if clearing:
                check_buttons[i].draw(screen)
                center = (check_buttons[i].rect.centerx, check_buttons[i].rect.centery)
                if selected[i]:
                    pygame.draw.circle(screen, (255, 255, 255), center, 15)
                else:
                    pygame.draw.circle(screen, (80, 80, 80), center, 15)
                    pygame.draw.circle(screen, (180, 180, 180), center, 15, 2)

        if clearing:
            btn_confirm.draw(screen)
            btn_cancel.draw(screen)
        else:
            btn_clear.draw(screen)

        btn_quit.draw(screen)
        pygame.display.flip()
        clock.tick(60)

def game(screen, my_font, clock, rooms, current_room, family, items, ending_prog, slot):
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
                save_game(family, items, current_room, ending_prog, slot)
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
                save_game(family, items, current_room, ending_prog, slot)
                return "menu"

        current_room = room_order[i]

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