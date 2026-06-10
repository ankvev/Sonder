import pygame
from func_bank import *

pygame.init()

screen = pygame.display.set_mode((1400, 700))
pygame.display.set_caption("Sonder")
my_font = pygame.font.SysFont('Arial', 32)

clock = pygame.time.Clock()
start_time = pygame.time.get_ticks()

start(screen, start_time, my_font, clock)

state = "menu"
while state != "quit":
    if state == "menu":
        state = main_menu(screen, my_font, clock)
    elif state == "game":
        state = game(screen, my_font, clock)