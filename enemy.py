import pygame

class Enemy:
    def __init__(self, position):
        # === enemy attributes === #
        self.position = pygame.Vector2(position)
        self.speed = 50
        self.damage = 10

        # === seperation configuration === #
        self.seperation_radius = 24
        self.seperation_strength = 1.5

        # === health configuration === #
        self.max_health = 100
        self.health = self.max_health

        # === collision configuration === #
        self.hitbox = pygame.Rect(0, 0, 16, 16)
        self.hitbox.center = self.position

    def get_seperation(self, active_enemies):
        seperation = pygame.Vector2(0, 0)
        for enemy in active_enemies:
            if enemy is self:
                continue
            difference = self.position - enemy.position
            distance = difference.length()
            if 0 < distance < self.seperation_radius:
                strength = 1 - (distance / self.seperation_radius)
                seperation += difference.normalize() * strength
        return seperation

    def move(self, dt, player, active_enemies):
        direction = pygame.Vector2(player.hitbox.center) - self.position
        seperation = self.get_seperation(active_enemies)
        if direction.length() > 0:
            direction = direction.normalize()
            direction += seperation * self.seperation_strength
            if direction.length() > 0:
                direction = direction.normalize()
            self.position += direction * self.speed * dt
            
        self.hitbox.center = self.position

    def take_damage(self, damage):
        self.health -= damage
        if self.health < 0:
            self.health = 0

    def is_dead(self):
        return self.health <= 0

    def draw(self, screen, camera):
        screen_position = camera.world_to_screen(self.position)
        scaled_width = int(self.hitbox.width * camera.zoom)
        scaled_height = int(self.hitbox.height * camera.zoom)
        rect = pygame.Rect(0, 0, scaled_width, scaled_height)
        rect.center = screen_position
        pygame.draw.rect(screen, "red", rect)