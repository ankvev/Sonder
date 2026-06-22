import pygame
import sys
from func_bank import *

pygame.init()

screen = pygame.display.set_mode((1400, 700))
pygame.display.set_caption("Sonder")
my_font = pygame.font.SysFont('Arial', 32)

clock = pygame.time.Clock()
start_time = pygame.time.get_ticks()

rooms = {
    "Bathroom": pygame.image.load("Assests/Bathroom.png").convert(),
    "Bedroom": pygame.image.load("Assests/Bedroom.png").convert(),
    "Living Room": pygame.image.load("Assests/Living Room.png").convert(),
    "Kitchen": pygame.image.load("Assests/KitchenUnfinished.png").convert(),
    "Basement": pygame.image.load("Assests/Basement.png").convert()
} 

family, items = create_objects()

start(screen, start_time, my_font, clock)

state = "menu"
while state != "quit":
    if state == "menu":
        state, slot = main_menu(screen, my_font, clock, family, items)
    elif state == "game":
        current_room, ending_prog = load_game(family, items, slot)
        state = game(screen, my_font, clock, rooms, current_room, family, items, ending_prog, slot)

sys.exit()