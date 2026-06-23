import pygame
import sys
from func_bank import *

pygame.init()

screen = pygame.display.set_mode((1400, 700))
pygame.display.set_caption("Sonder")
title_font = pygame.font.SysFont('STSong', 48)
normal_font = pygame.font.SysFont('STSong', 32)

clock = pygame.time.Clock()
start_time = pygame.time.get_ticks()

def load_background(path):
    try:
        img = pygame.image.load(path).convert()
        return pygame.transform.scale(img, (1400, 700))
    except FileNotFoundError:
        print(f"ERROR: Missing background → {path}")
        surf = pygame.Surface((1400, 700))
        surf.fill((255, 0, 255))  # Pink error placeholder
        return surf


# Load all room backgrounds (scaled to fit)
rooms = {
    "Bedroom":     load_background("Assets/Bedroom.jpg"),
    "Living Room": load_background("Assets/Living Room.jpg"),
    "Kitchen":     load_background("Assets/Kitchen.jpg"),
    "Basement":    load_background("Assets/Basement.jpg")
}

family, items = create_objects()

start(screen, start_time, normal_font, clock)

state = "menu"
while state != "quit":
    if state == "menu":
        state, slot = main_menu(screen, title_font, normal_font, clock, family, items)
    elif state == "game":
        current_room, ending_prog = load_game(family, items, slot)
        state = game(screen, normal_font, clock, rooms, current_room, family, items, ending_prog, slot)
    elif state == "about":
        state = about(screen, title_font, normal_font, clock)

sys.exit()