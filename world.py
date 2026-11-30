import pygame

class World:
    def __init__(self, assets):
        # === map assets === #
        self.map_image = pygame.image.load(assets / "world_map.png").convert()

        # === map configuration === #
        self.width = self.map_image.get_width()
        self.height = self.map_image.get_height()

        # === collision configuration === #
        self.walkable_area = pygame.Rect(35, 175, 1465, 705)

    def draw(self, screen, camera):
        screen_pos = camera.world_to_screen(pygame.Vector2(0, 0))
        scaled_width = int(self.width * camera.zoom)
        scaled_height = int(self.height * camera.zoom)
        scaled_map = pygame.transform.scale(self.map_image, (scaled_width, scaled_height))

        screen.blit(scaled_map, screen_pos)
