"""Visualizer module for Pygame rendering."""

import pygame


class Visualizer:
    """Handle all Pygame rendering."""

    def __init__(self, simulation, window_size=(500, 400)):
        """Initialize Pygame and create display.

        Args:
            simulation: Simulation object to visualize
            window_size: Tuple of (width, height) for window
        """
        pygame.init()
        self.simulation = simulation
        self.window_size = window_size
        self.screen = pygame.display.set_mode(window_size)
        pygame.display.set_caption("AGV Warehouse Simulation")

        self.colors = {
            'background': (40, 40, 40),
            'track': (100, 100, 100),
            'tile': (180, 180, 180),
            'tile_border': (120, 120, 120),
            'side_tile': (140, 160, 140),
            'side_tile_border': (100, 120, 100),
            'agv': (0, 120, 255),
            'waypoint': (255, 200, 0),
            'text': (255, 255, 255),
            'paused': (255, 100, 100),
            'order': (100, 255, 100),
        }

        self.font = pygame.font.Font(None, 24)
        self.large_font = pygame.font.Font(None, 36)

        track = self.simulation.track
        bounds = track.get_track_bounds()
        track_width = bounds[2] - bounds[0] + track.tile_size
        track_height = bounds[3] - bounds[1] + track.tile_size

        # Account for side tiles in offset calculation
        self.offset_x = (window_size[0] - track_width) // 2 + track.tile_size
        self.offset_y = (window_size[1] - track_height) // 2 + track.tile_size

    def draw(self):
        """Render entire frame."""
        self.screen.fill(self.colors['background'])
        self.draw_side_tiles()
        self.draw_track()
        self.draw_waypoints()
        self.draw_agv()
        self.draw_info()
        pygame.display.flip()

    def draw_track(self):
        """Draw track outline and tiles."""
        track = self.simulation.track
        tile_size = track.tile_size

        for i, (x, y) in enumerate(track.tiles):
            screen_x = x + self.offset_x
            screen_y = y + self.offset_y

            pygame.draw.rect(
                self.screen,
                self.colors['tile'],
                (screen_x, screen_y, tile_size, tile_size)
            )
            pygame.draw.rect(
                self.screen,
                self.colors['tile_border'],
                (screen_x, screen_y, tile_size, tile_size),
                1
            )

    def draw_side_tiles(self):
        """Draw side tiles at each waypoint."""
        track = self.simulation.track
        tile_size = track.tile_size

        for label, (x, y) in track.side_tiles.items():
            screen_x = x + self.offset_x
            screen_y = y + self.offset_y

            pygame.draw.rect(
                self.screen,
                self.colors['side_tile'],
                (screen_x, screen_y, tile_size, tile_size)
            )
            pygame.draw.rect(
                self.screen,
                self.colors['side_tile_border'],
                (screen_x, screen_y, tile_size, tile_size),
                1
            )

    def draw_waypoints(self):
        """Draw waypoint labels (X, Y, Z, D)."""
        track = self.simulation.track
        tile_size = track.tile_size

        label_offsets = {
            'X': (-25, 0),
            'Y': (tile_size + 5, 0),
            'Z': (tile_size + 5, 0),
            'D': (0, -20),
        }

        for label, index in track.waypoints.items():
            x, y = track.get_tile_position(index)
            screen_x = x + self.offset_x
            screen_y = y + self.offset_y

            offset = label_offsets.get(label, (0, 0))
            text_surface = self.large_font.render(
                label, True, self.colors['waypoint']
            )
            self.screen.blit(
                text_surface,
                (screen_x + offset[0], screen_y + offset[1])
            )

    def draw_agv(self):
        """Draw AGV as colored rectangle."""
        agv = self.simulation.agv
        track = self.simulation.track
        tile_size = track.tile_size

        x, y = agv.get_pixel_position()
        screen_x = x + self.offset_x
        screen_y = y + self.offset_y

        padding = 3
        pygame.draw.rect(
            self.screen,
            self.colors['agv'],
            (
                screen_x + padding,
                screen_y + padding,
                tile_size - 2 * padding,
                tile_size - 2 * padding
            )
        )

    def draw_info(self):
        """Draw pause state, order, and instructions."""
        instructions = "SPACE: Pause | R: Reset | Up/Down: Speed | ESC: Quit"
        text_surface = self.font.render(
            instructions, True, self.colors['text']
        )
        text_rect = text_surface.get_rect(
            centerx=self.window_size[0] // 2,
            bottom=self.window_size[1] - 10
        )
        self.screen.blit(text_surface, text_rect)

        if self.simulation.is_paused():
            paused_text = self.large_font.render(
                "PAUSED", True, self.colors['paused']
            )
            paused_rect = paused_text.get_rect(
                centerx=self.window_size[0] // 2,
                top=10
            )
            self.screen.blit(paused_text, paused_rect)

        # Position info
        pos_text = f"Position: Tile {self.simulation.agv.get_position()}"
        pos_surface = self.font.render(pos_text, True, self.colors['text'])
        self.screen.blit(pos_surface, (10, 10))

        # Status info
        status_text = f"Status: {self.simulation.get_status_string()}"
        status_surface = self.font.render(status_text, True, self.colors['text'])
        self.screen.blit(status_surface, (10, 30))

        # Speed info
        speed_text = f"Speed: {self.simulation.speed}x"
        speed_surface = self.font.render(speed_text, True, self.colors['text'])
        self.screen.blit(speed_surface, (10, 50))

        # Order info
        order = self.simulation.get_order()
        if order:
            order_text = f"Order: {order.get_display_string()}"
            order_surface = self.font.render(
                order_text, True, self.colors['order']
            )
            self.screen.blit(order_surface, (10, 70))

    def quit(self):
        """Clean up Pygame."""
        pygame.quit()
