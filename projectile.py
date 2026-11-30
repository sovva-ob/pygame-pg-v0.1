import pygame

class Projectile:
    def __init__(self, position, direction, assets):
        # === projectile attributes === #
        self.position = pygame.Vector2(position)
        self.direction = pygame.Vector2(direction)
        self.speed = 350
        self.scale = 1.25
        self.damage = 100

        if self.direction.length() > 0:
            self.direction = self.direction.normalize()

        # === projectile state === #
        self.state = "flying"

        # === collision configuration === #
        self.hitbox_radius = 3 * self.scale
        self.hitbox_offset = 4 * self.scale

        # === sprite sheets === #
        self.shoot_sheet = pygame.image.load(assets / "fire_bolt.png").convert_alpha()
        self.hit_sheet = pygame.image.load(assets / "fire_bolt_hit.png").convert_alpha()

        # === animation configuration === #
        self.frame_size = 16
        self.frame_count = 8
        self.current_frame = 0
        self.animation_timer = 0
        self.animation_speed = 0.08

        self.shoot_animation = self.get_animation(self.shoot_sheet)
        self.hit_animation = self.get_animation(self.hit_sheet)

        self.current_animation = self.shoot_animation

    def get_animation(self, sheet):
        frames = []
        for frame in range(self.frame_count):
            x = frame * self.frame_size
            image = sheet.subsurface((x, 0, self.frame_size, self.frame_size))
            frames.append(image)
        return frames

    def move(self, dt):
        if self.state == "flying":
            self.position += self.direction * self.speed * dt

    def get_hitbox_center(self):
        return self.position + self.direction * self.hitbox_offset

    def check_collision(self, enemy):
        center = self.get_hitbox_center()
        closest_x = max(enemy.hitbox.left, min(center.x, enemy.hitbox.right))
        closest_y = max(enemy.hitbox.top, min(center.y, enemy.hitbox.bottom))
        closest_point = pygame.Vector2(closest_x, closest_y)
        distance = center.distance_to(closest_point)
        return distance <= self.hitbox_radius

    def check_bounds(self, world):
        if not world.walkable_area.collidepoint(self.position):
            self.state = "finished"

    def impact(self):
        self.position = self.get_hitbox_center()
        self.state = "impacting"
        self.current_animation = self.hit_animation
        self.current_frame = 0
        self.animation_timer = 0

    def animate(self, dt):
        self.animation_timer += dt
        if self.animation_timer >= self.animation_speed:
            self.current_frame += 1
            self.animation_timer -= self.animation_speed
        if self.current_frame >= len(self.current_animation):
            if self.state == "flying":
                self.current_frame = 0
            elif self.state == "impacting":
                self.state = "finished"

    def draw(self, screen, camera):
        image = self.current_animation[self.current_frame]
        screen_position = camera.world_to_screen(self.position)
        scaled_size = int(self.frame_size * camera.zoom * self.scale)
        image = pygame.transform.scale(image, (scaled_size, scaled_size))
        angle = self.direction.as_polar()[1]
        image = pygame.transform.rotate(image, -angle)
        rect = image.get_rect(center=screen_position)
        screen.blit(image, rect)

        if self.state == "flying":
            hitbox_center = camera.world_to_screen(self.get_hitbox_center())
            scaled_radius = int(self.hitbox_radius * camera.zoom)
            pygame.draw.circle(screen, "red", hitbox_center, scaled_radius, 1)

        