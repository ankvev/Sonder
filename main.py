import pygame

# Initialize Pygame
pygame.init()

# Set up a simple window
screen = pygame.display.set_mode((400, 300))
pygame.display.set_caption("Pygame Test")

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    
    screen.fill((0, 0, 0)) # Fill screen with black
    pygame.display.flip()

pygame.quit()