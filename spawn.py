import pygame
import random
from enemy import Enemy

class Spawner:
    def __init__(self):
        # === spawn configuration === #
        self.spawn_interval = 1.0
        self.spawn_timer = 0

        # === spawn position constraints === #
        self.min_spawn_distance = 150

        # === difficulty configuration === #
        self.min_spawn_interval = 0.25
        self.spawn_interval_decay = 0.01

    def update(self, dt, world, player):
        self.spawn_interval -= self.spawn_interval_decay * dt
        if self.spawn_interval < self.min_spawn_interval:
            self.spawn_interval = self.min_spawn_interval
        self.spawn_timer += dt
        if self.spawn_timer >= self.spawn_interval:
            self.spawn_timer -= self.spawn_interval
            position = self.get_spawn_position(world, player)
            return Enemy(position)

    def get_spawn_position(self, world, player):
        while True:
            x = random.randint(world.walkable_area.left, world.walkable_area.right - 1)
            y = random.randint(world.walkable_area.top, world.walkable_area.bottom - 1)
            position = pygame.Vector2(x, y)
            distance = position.distance_to(player.hitbox.center)
            if distance >= self.min_spawn_distance:
                return(x, y)
