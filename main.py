"""Main entry point for AGV Warehouse Simulation."""

import pygame
import sys

from src.simulation import Simulation
from src.visualizer import Visualizer


def main():
    """Initialize and run the game loop."""
    simulation = Simulation()
    visualizer = Visualizer(simulation)
    clock = pygame.time.Clock()

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_SPACE:
                    simulation.toggle_pause()
                elif event.key == pygame.K_r:
                    simulation.reset()
                elif event.key == pygame.K_UP:
                    simulation.increase_speed()
                elif event.key == pygame.K_DOWN:
                    simulation.decrease_speed()

        simulation.update()
        visualizer.draw()
        clock.tick(60)

    visualizer.quit()
    sys.exit(0)


if __name__ == "__main__":
    main()
