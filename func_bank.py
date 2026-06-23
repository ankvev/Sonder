import pygame
import json
import os
import sys

# ===================== FAMILY CLASS =====================
class Family:
    def __init__(self, name):
        self.name = name
        self.dia_index = 0
        self.relationship = 0 # Default relationship starts at 0

    def to_dict(self):
        return {"dia_index": self.dia_index, "relationship": self.relationship}

    def from_dict(self, data):
        self.dia_index = data["dia_index"]
        self.relationship = data["relationship"]

    def adjust_relationship(self, amount):
        self.relationship = max(-10, min(10, self.relationship + amount))

    def dialogue(self, items, action, choice=None):
        # ===================== SISTER =====================
        if self.name == "Sister":
            if action == "talk":
                if self.dia_index == 0:
                    self.dia_index = 1
                    return "*she wipes her eyes* I just feel like no one really sees me anymore..."
                elif self.dia_index == 1:
                    self.dia_index = 2
                    return "*she looks at you* ...Do you actually care?"
                elif self.dia_index == 2:
                    self.dia_index = 3
                    return "*she stays quiet* ...Thank you for not leaving."
                else:
                    return "*she leans against you*"

        # ===================== FATHER =====================
        elif self.name == "Father":
            if action == "talk":
                if self.dia_index == 0:
                    self.dia_index = 1
                    return "*he glares* What the hell do you want?"
                elif self.dia_index == 1:
                    self.dia_index = 2
                    return "*he sighs* ...I don't know how to fix any of this."
                else:
                    return "*he turns back to the TV*"

        # ===================== MOTHER =====================
        elif self.name == "Mother":
            if action == "talk":
                if self.dia_index == 0:
                    self.dia_index = 1
                    return "*she laughs nervously* I'm fine!"
                elif self.dia_index == 1:
                    self.dia_index = 2
                    return "*her voice cracks* ...You don't have to pretend with me."
                else:
                    return "*she takes another drink*"

        # ===================== BROTHER =====================
        elif self.name == "Brother":
            if action == "talk":
                if self.dia_index == 0:
                    self.dia_index = 1
                    return "*he takes his headphones off* ...What do you want?"
                elif self.dia_index == 1:
                    self.dia_index = 2
                    return "*he looks tired* I just want everyone to stop pretending."
                elif self.dia_index == 2:
                    self.dia_index = 3
                    return "*he shrugs* It's whatever."
                else:
                    return "*he stays quiet*"

            if action == "give_item" and choice == "drumsticks":
                if not items["drumsticks"].given:
                    items["drumsticks"].given = True
                    self.adjust_relationship(2)
                    return "Hey... thanks. I've been looking for these."
                return "I already have those."

            if action == "ask_concert":
                if choice == "mcr":
                    self.adjust_relationship(1)
                    return "Obviously they're my favourite band."
                elif choice == "taylor":
                    self.adjust_relationship(-1)
                    return "Are you serious right now?"

        return "..."


# ===================== INTERACTABLE CLASS =====================
class Interactable:
    def __init__(self, name):
        self.name = name
        self.picked_up = False
        self.given = False

    def to_dict(self):
        return {"picked_up": self.picked_up, "given": self.given}

    def from_dict(self, data):
        self.picked_up = data["picked_up"]
        self.given = data["given"]


# ===================== BUTTON CLASS =====================
class Button:
    def __init__(self, x, y, width, height, text, font, text_color=(255, 255, 255)):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.font = font
        self.text_color = text_color
        self.hovered = False

    def update(self, mouse_pos):
        self.hovered = self.rect.collidepoint(mouse_pos)

    def draw(self, screen):
        bg = (70, 70, 90) if self.hovered else (40, 40, 55)
        border = (180, 180, 200) if self.hovered else (120, 120, 140)
        pygame.draw.rect(screen, bg, self.rect, border_radius=10)
        pygame.draw.rect(screen, border, self.rect, width=2, border_radius=10)
        text_surf = self.font.render(self.text, True, self.text_color)
        text_rect = text_surf.get_rect(center=self.rect.center)
        screen.blit(text_surf, text_rect)

    def is_clicked(self, event):
        return (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.rect.collidepoint(event.pos))


def quit():
    pygame.quit()
    sys.exit()


def safe_execute(func, *args, default=None, error_message="Something went wrong"):
    try:
        return func(*args)
    except Exception as e:
        print(f"{error_message}: {e}")
        return default


def save_game(family, items, current_room, ending_prog, slot):
    path = "save.json"
    def _save():
        if os.path.exists(path):
            with open(path, "r") as f:
                all_saves = json.load(f)
        else:
            all_saves = {}
        all_saves[f"slot {slot}"] = {
            "player": {"ending_prog": ending_prog, "current_room": current_room},
            "family": {name: obj.to_dict() for name, obj in family.items()},
            "interactables": {name: obj.to_dict() for name, obj in items.items()}
        }
        with open(path, "w") as f:
            json.dump(all_saves, f, indent=4)
    safe_execute(_save, default=None, error_message="Failed to save the game")


def load_game(family, items, slot):
    path = "save.json"
    def _load():
        if not os.path.exists(path):
            return "Bedroom", {"good": 0, "neutral": 0, "bad": 0}
        with open(path) as f:
            all_saves = json.load(f)
        data = all_saves.get(f"slot {slot}")
        if not data:
            return "Bedroom", {"good": 0, "neutral": 0, "bad": 0}
        for name, obj in family.items():
            obj.from_dict(data["family"][name])
        for name, obj in items.items():
            obj.from_dict(data["interactables"][name])
        return data["player"]["current_room"], data["player"]["ending_prog"]
    return safe_execute(_load, default=("Bedroom", {"good": 0, "neutral": 0, "bad": 0}), error_message="Error loading game")


def get_slot_info(slot):
    path = "save.json"
    def _get_data():
        if not os.path.exists(path): return None
        with open(path) as f:
            all_saves = json.load(f)
        return all_saves.get(f"slot {slot}")
    return safe_execute(_get_data, default=None, error_message="Failed to read save file")


def delete_save(slot):
    path = "save.json"
    def _delete():
        if not os.path.exists(path): return
        with open(path) as f:
            all_saves = json.load(f)
        all_saves[f"slot {slot}"] = None
        with open(path, "w") as f:
            json.dump(all_saves, f, indent=4)
    safe_execute(_delete, default=None, error_message="Failed to delete save")


def create_objects():
    family = {
        "Sister": Family("Sister"),
        "Father": Family("Father"),
        "Mother": Family("Mother"),
        "Brother": Family("Brother")
    }
    items = {
        "bear": Interactable("bear"),
        "beer": Interactable("beer"),
        "flowers": Interactable("flowers"),
        "drumsticks": Interactable("drumsticks")
    }
    return family, items


def start(screen, start_time, normal_font, clock):
    alpha = 255
    fade = False
    titles = [
        normal_font.render("Sonder | the feeling one has on realising that", True, (255,255,255)),
        normal_font.render(" that every other individual one sees", True, (255,255,255)),
        normal_font.render(" has a life as full and real as one’s own,", True, (255,255,255)),
        normal_font.render(" in which they are the central character", True, (255,255,255)),
        normal_font.render(" and others, including oneself, have", True, (255,255,255)),
        normal_font.render(" secondary or insignificant roles.", True, (255,255,255))
    ]
    startup = True
    while startup:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                quit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                startup = False

        screen.fill((0, 0, 0))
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
            i += 1
            y += 30

        pygame.display.flip()
        if alpha == 0:
            startup = False
            break
        clock.tick(60)


def main_menu(screen, title_font, normal_font, clock, family, items):
    title = title_font.render("Sonder", True, (255, 255, 255))
    title_rect = title.get_rect(center=(700, 120))

    btn_slot1 = Button(500, 200, 400, 60, "Slot 1", normal_font)
    btn_slot2 = Button(500, 280, 400, 60, "Slot 2", normal_font)
    btn_slot3 = Button(500, 360, 400, 60, "Slot 3", normal_font)
    btn_clear = Button(500, 460, 180, 50, "Clear", normal_font)
    btn_confirm = Button(500, 530, 180, 50, "Confirm", normal_font)
    btn_cancel = Button(720, 530, 180, 50, "Cancel", normal_font)
    btn_quit = Button(1200, 20, 160, 45, "Quit", normal_font)
    btn_about = Button(40, 20, 160, 45, "About", normal_font)

    btn_check1 = Button(460, 200, 50, 50, "", normal_font)
    btn_check2 = Button(460, 280, 50, 50, "", normal_font)
    btn_check3 = Button(460, 360, 50, 50, "", normal_font)

    buttons = [btn_slot1, btn_slot2, btn_slot3]
    check_buttons = [btn_check1, btn_check2, btn_check3]
    selected = [False, False, False]
    clearing = False

    while True:
        mouse_pos = pygame.mouse.get_pos()
        for btn in buttons + check_buttons + [btn_quit, btn_about]:
            btn.update(mouse_pos)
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
            if btn_about.is_clicked(event):
                return "about", None

            if not clearing:
                for i in range(3):
                    if buttons[i].is_clicked(event):
                        slot_data = get_slot_info(i + 1)
                        if slot_data:
                            load_game(family, items, i + 1)
                        else:
                            family, items = create_objects()
                        return "game", i + 1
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

        screen.fill((20, 20, 35))
        screen.blit(title, title_rect)

        slots = [get_slot_info(1), get_slot_info(2), get_slot_info(3)]
        for i in range(3):
            label = f"Room: {slots[i]['player']['current_room']}" if slots[i] else "Empty"
            status = normal_font.render(label, True, (160, 160, 180))
            buttons[i].draw(screen)
            screen.blit(status, (buttons[i].rect.right + 15, buttons[i].rect.centery - 12))

            if clearing:
                check_buttons[i].draw(screen)
                center = check_buttons[i].rect.center
                if selected[i]:
                    pygame.draw.circle(screen, (200, 200, 220), center, 18)
                else:
                    pygame.draw.circle(screen, (60, 60, 80), center, 18)
                    pygame.draw.circle(screen, (140, 140, 160), center, 18, 2)

        if clearing:
            btn_confirm.draw(screen)
            btn_cancel.draw(screen)
        else:
            btn_clear.draw(screen)

        btn_quit.draw(screen)
        btn_about.draw(screen)
        pygame.display.flip()
        clock.tick(60)


def about(screen, title_font, normal_font, clock):
    title = title_font.render("About Sonder", True, (255, 255, 255))
    lines = [
        "Sonder is a psychological story game",
        "about realising that everyone around you",
        "has a life as complex and real as your own.",
        "",
        "Focus on your family's emotions and relationships.",
        "Every choice affects how they feel.",
        "",
        "No complex controls — just think and click.",
        "",
        "Created for HSC Software 2026"
    ]
    rendered_lines = [normal_font.render(line, True, (200, 200, 210)) for line in lines]
    btn_back = Button(600, 620, 200, 50, "Back to Menu", normal_font)

    running = True
    while running:
        mouse_pos = pygame.mouse.get_pos()
        btn_back.update(mouse_pos)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                quit()
            if btn_back.is_clicked(event):
                running = False

        screen.fill((20, 20, 35))
        screen.blit(title, title.get_rect(center=(700, 100)))
        y = 180
        for line in rendered_lines:
            rect = line.get_rect(center=(700, y))
            screen.blit(line, rect)
            y += 38
        btn_back.draw(screen)
        pygame.display.flip()
        clock.tick(60)


def game(screen, normal_font, clock, rooms, current_room, family, items, ending_prog, slot):
    btn_menu = Button(20, 650, 180, 45, "Main Menu", normal_font)

    room_order = ["Bedroom", "Living Room", "Kitchen", "Basement"]
    i = room_order.index(current_room)

    message = ""
    game_ended = False

    def get_total_relationship():
        return sum(f.relationship for f in family.values())

    def get_ending():
        total = get_total_relationship()
        if total >= 8:
            return "good"
        elif total >= 2:
            return "neutral"
        else:
            return "bad"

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
                    current_room = room_order[i]
                    message = ""
                if event.key == pygame.K_RIGHT and i < len(room_order) - 1:
                    i += 1
                    current_room = room_order[i]
                    message = ""

                if event.key == pygame.K_e and not game_ended:
                    ending_type = get_ending()
                    game_ended = True

                # ===================== NUMBER KEY HANDLING =====================
                if not game_ended and event.key in [pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4]:
                    choice = event.key - pygame.K_0

                    # ========== BEDROOM (Sister) ==========
                    if current_room == "Bedroom":
                        if choice == 1:
                            message = family["Sister"].dialogue(items, "talk")
                        elif choice == 2:
                            if not items["bear"].picked_up:
                                items["bear"].picked_up = True
                                message = "You find the teddy bear under the bed."
                            elif not items["bear"].given:
                                items["bear"].given = True
                                family["Sister"].adjust_relationship(3)
                                message = "You give her the teddy bear. She holds it tightly and her breathing slowly calms."
                            else:
                                message = "You already gave her the teddy bear."

                    # ========== LIVING ROOM (Father) ==========
                    elif current_room == "Living Room":
                        if choice == 1:
                            message = family["Father"].dialogue(items, "talk")
                            family["Father"].adjust_relationship(-2)
                        elif choice == 2:
                            if not items["beer"].picked_up:
                                items["beer"].picked_up = True
                                message = "You pick up the beer from the table."
                            elif not items["beer"].given:
                                items["beer"].given = True
                                family["Father"].adjust_relationship(3)
                                message = "He takes the beer. After a long silence he mutters, 'You aren't so bad.'"
                            else:
                                message = "You already gave him a beer."

                    # ========== KITCHEN (Mother) ==========
                    elif current_room == "Kitchen":
                        if choice == 1:
                            message = family["Mother"].dialogue(items, "talk")
                        elif choice == 2:
                            if not items["flowers"].picked_up:
                                items["flowers"].picked_up = True
                                message = "You pick up the flowers from the counter."
                            elif not items["flowers"].given:
                                items["flowers"].given = True
                                family["Mother"].adjust_relationship(2)
                                message = "She accepts the flowers. For a moment, the frantic energy leaves her eyes."
                            else:
                                message = "You already gave her flowers."

                    # ========== BASEMENT (Brother) ==========
                    elif current_room == "Basement":
                        if choice == 1:
                            message = family["Brother"].dialogue(items, "talk")
                        elif choice == 2:
                            if not items["drumsticks"].picked_up:
                                items["drumsticks"].picked_up = True
                                message = "You find the drumsticks on the floor."
                            elif not items["drumsticks"].given:
                                message = family["Brother"].dialogue(items, "give_item", "drumsticks")
                            else:
                                message = "You already gave him the drumsticks."
                        elif choice == 3:
                            if family["Brother"].dia_index == 0:
                                message = family["Brother"].dialogue(items, "ask_concert", "mcr")
                                family["Brother"].adjust_relationship(1)
                            else:
                                message = "He talks about his music for a while."
                                family["Brother"].adjust_relationship(1)
                        elif choice == 4:
                            if family["Brother"].dia_index == 0:
                                message = family["Brother"].dialogue(items, "ask_concert", "taylor")
                                family["Brother"].adjust_relationship(-1)
                            else:
                                message = "He looks at you strangely for a moment."

            if btn_menu.is_clicked(event):
                save_game(family, items, current_room, ending_prog, slot)
                return "menu"

        screen.fill((20, 20, 35))

        if game_ended:
            ending_type = get_ending()

            # ===================== ENDING TEXT ON 2 LINES =====================
            if ending_type == "good":
                line1 = "Turns out its true that reaching out and getting to know"
                line2 = "the people I share my life with really helps. I'm truly glad I did."
            elif ending_type == "neutral":
                line1 = "Nothings changed... I thought if I were to reach out maybe I could"
                line2 = "learn more about those around me and make things better. I was wrong."
            else:
                line1 = "They hate me... I just messed up every time I tried to talk to them"
                line2 = "or help them out, why do I even try."

            end_surf1 = normal_font.render(line1, True, (255, 255, 200))
            end_surf2 = normal_font.render(line2, True, (255, 255, 200))

            screen.blit(end_surf1, end_surf1.get_rect(center=(700, 320)))
            screen.blit(end_surf2, end_surf2.get_rect(center=(700, 360)))

            btn_menu.draw(screen)
            pygame.display.flip()
            clock.tick(60)
            continue

        room_title = normal_font.render(current_room.upper(), True, (255, 220, 180))
        screen.blit(room_title, (100, 30))

        if current_room == "Bedroom":
            line1 = "The room feels heavy with silence."
            line2 = "Sister is curled up in the corner, crying quietly."
        elif current_room == "Living Room":
            line1 = "The TV casts a cold light across the room."
            line2 = "Father sits rigid on the couch, gripping a bottle tightly."
        elif current_room == "Kitchen":
            line1 = "Smoke lingers in the air like a second presence."
            line2 = "Mother moves with restless, anxious energy."
        else:
            line1 = "It's dark and quiet down here."
            line2 = "Brother lies on a mattress, headphones on."

        desc_text1 = normal_font.render(line1, True, (200, 200, 210))
        desc_text2 = normal_font.render(line2, True, (200, 200, 210))
        screen.blit(desc_text1, (100, 75))
        screen.blit(desc_text2, (100, 105))

        # ===================== DYNAMIC ACTIONS (OPTIONS DISAPPEAR AFTER USE) =====================
        if current_room == "Bedroom":
            if family["Sister"].dia_index == 0:
                actions = "1. Talk to Sister"
                if not items["bear"].given:
                    if items["bear"].picked_up:
                        actions += "     2. Give her the teddy bear"
                    else:
                        actions += "     2. Look under the bed"
            else:
                actions = "1. Ask why she's crying"
                if not items["bear"].given and items["bear"].picked_up:
                    actions += "     2. Give her the teddy bear"

        elif current_room == "Living Room":
            if family["Father"].dia_index == 0:
                actions = "1. Talk to Father"
                if not items["beer"].given:
                    if items["beer"].picked_up:
                        actions += "     2. Give him a beer"
                    else:
                        actions += "     2. Check the table"
            else:
                actions = "1. Ask what's wrong"
                if not items["beer"].given and items["beer"].picked_up:
                    actions += "     2. Give him a beer"

        elif current_room == "Kitchen":
            if family["Mother"].dia_index == 0:
                actions = "1. Talk to Mother"
                if not items["flowers"].given:
                    if items["flowers"].picked_up:
                        actions += "     2. Give her flowers"
                    else:
                        actions += "     2. Look around the counter"
            else:
                actions = "1. Ask if she's okay"
                if not items["flowers"].given and items["flowers"].picked_up:
                    actions += "     2. Give her flowers"

        else:
            if family["Brother"].dia_index == 0:
                actions = "1. Talk to Brother"
                if not items["drumsticks"].given:
                    if items["drumsticks"].picked_up:
                        actions += "     2. Give Drumsticks"
                    else:
                        actions += "     2. Search the floor"
                actions += "     3. Ask about MCR     4. Ask about Taylor Swift"
            else:
                actions = "1. Ask why he's pushing everyone away"
                if not items["drumsticks"].given:
                    if items["drumsticks"].picked_up:
                        actions += "     2. Give Drumsticks"
                    else:
                        actions += "     2. Search the floor"
                actions += "     3. Ask about his music     4. Ask if he's okay"

        action_text = normal_font.render(actions, True, (180, 200, 255))
        screen.blit(action_text, (100, 145))

        if message:
            msg_text = normal_font.render(message, True, (255, 255, 200))
            screen.blit(msg_text, (100, 200))

        hint = normal_font.render("Left/Right = Change Room   |   E = End the Day", True, (150, 150, 180))
        screen.blit(hint, (100, 560))

        rel_text = normal_font.render(f"Family Bond: {get_total_relationship()}", True, (200, 180, 255))
        screen.blit(rel_text, (100, 600))

        btn_menu.draw(screen)
        pygame.display.flip()
        clock.tick(60)