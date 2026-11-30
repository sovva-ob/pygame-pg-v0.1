import pygame

class Camera:
    def __init__(self, screen):
        # === camera configuration === #
        self.width = screen.get_width()
        self.height = screen.get_height()
        self.zoom = 2

        # === camera state === #
        self.offset = pygame.Vector2(0, 0)

    def follow(self, target_pos, world):
        self.offset.x = target_pos.x - (self.width / self.zoom) / 2
        self.offset.y = target_pos.y - (self.height / self.zoom) / 2

        max_x = world.width - (self.width / self.zoom)
        max_y = world.height - (self.height / self.zoom)

        self.offset.x = max(0, min(self.offset.x, max_x))
        self.offset.y = max(0, min(self.offset.y, max_y))

    def world_to_screen(self, world_pos):
        return (world_pos - self.offset) * self.zoom

    def screen_to_world(self, screen_pos):
        return (screen_pos / self.zoom) + self.offset