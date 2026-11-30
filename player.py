import pygame
from projectile import Projectile

class Player:
    def __init__(self, screen, assets):
        # === player attributes === #
        self.is_moving = False
        self.is_attacking = False
        self.projectile_release = False
        self.attack_direction = pygame.Vector2(0, 0)
        self.player_pos = pygame.Vector2(screen.get_width() / 2, screen.get_height() / 2)
        self.speed = 100
        self.facing = "down"
        self.max_health = 100
        self.health = self.max_health
        self.damage_cooldown = 0.5
        self.damage_timer = 0

        # === input state === #
        self.held_keys = []

        # === sprite sheets === #
        self.idle_sheet = pygame.image.load(assets / "char_idle.png").convert_alpha()
        self.run_sheet = pygame.image.load(assets / "char_run.png").convert_alpha()
        self.attack_sheet = pygame.image.load(assets / "char_attack.png").convert_alpha()

        # === sprite configuration === #
        self.frame_size = 48
        self.idle_frame_count = 4
        self.run_frame_count = 6
        self.attack_frame_count = 6
        self.sprite_scale = 1

        # === collision configuration === #
        self.hitbox = pygame.Rect(0, 0, 12, 14)
        self.collision_offset = pygame.Vector2(0, 17)

        # === idle animations === #
        # downward idle #
        self.idle_down = self.get_animation(self.idle_sheet, 0, self.idle_frame_count)
        # right downward idle #
        self.idle_down_right = self.get_animation(self.idle_sheet, 1, self.idle_frame_count)
        # right idle #
        self.idle_right = self.get_animation(self.idle_sheet, 2, self.idle_frame_count)
        # right upward idle #
        self.idle_up_right = self.get_animation(self.idle_sheet, 3, self.idle_frame_count)
        # upward idle #
        self.idle_up = self.get_animation(self.idle_sheet, 4, self.idle_frame_count)
        # left upward idle #
        self.idle_up_left = []
        for image in self.idle_up_right:
            self.idle_up_left.append(pygame.transform.flip(image, True, False))
        # left idle #
        self.idle_left = []
        for image in self.idle_right:
            self.idle_left.append(pygame.transform.flip(image, True, False))
        # left downward idle #
        self.idle_down_left = []
        for image in self.idle_down_right:
            self.idle_down_left.append(pygame.transform.flip(image, True, False))

        # === running animations === #
        # downward run #
        self.run_down = self.get_animation(self.run_sheet, 0, self.run_frame_count)
        # right downward run #
        self.run_down_right = self.get_animation(self.run_sheet, 1, self.run_frame_count)
        # right run #
        self.run_right = self.get_animation(self.run_sheet, 2, self.run_frame_count)
        # right upward run #
        self.run_up_right = self.get_animation(self.run_sheet, 3, self.run_frame_count)
        # upward run #
        self.run_up = self.get_animation(self.run_sheet, 4, self.run_frame_count)
        # left upward run #
        self.run_up_left = []
        for image in self.run_up_right:
            self.run_up_left.append(pygame.transform.flip(image, True, False))
        # left run #
        self.run_left = []
        for image in self.run_right:
            self.run_left.append(pygame.transform.flip(image, True, False))
        # left downward run #
        self.run_down_left = []
        for image in self.run_down_right:
            self.run_down_left.append(pygame.transform.flip(image, True, False))

        # === attack animations === #
        # downward attack #
        self.attack_down = self.get_animation(self.attack_sheet, 0, self.attack_frame_count)
        # right downward attack #
        self.attack_down_right = self.get_animation(self.attack_sheet, 1, self.attack_frame_count)
        # right attack #
        self.attack_right = self.get_animation(self.attack_sheet, 2, self.attack_frame_count)
        # right upward attack #
        self.attack_up_right = self.get_animation(self.attack_sheet, 3, self.attack_frame_count)
        # upward attack #
        self.attack_up = self.get_animation(self.attack_sheet, 4, self.attack_frame_count)
        # left upward attack #
        self.attack_up_left = []
        for image in self.attack_up_right:
            self.attack_up_left.append(pygame.transform.flip(image, True, False))
        # left attack #
        self.attack_left = []
        for image in self.attack_right:
            self.attack_left.append(pygame.transform.flip(image, True, False))
        # left downward attack #
        self.attack_down_left = []
        for image in self.attack_down_right:
            self.attack_down_left.append(pygame.transform.flip(image, True, False))


        self.current_animation = self.idle_down
        self.current_frame = 0

        self.animation_timer = 0
        self.animation_speed = 0.15
        self.attack_animation_speed = 0.05
        self.attack_release_frame = 3

    def get_animation(self, sheet, row, frame_count):
        # animation extraction logic #

        frames = []
        y = row * self.frame_size
        for frame in range(frame_count):
            x = frame * self.frame_size
            image = sheet.subsurface((x, y, self.frame_size, self.frame_size))
            frames.append(image)

        return frames

    def draw(self, screen, camera):
        image = self.current_animation[self.current_frame]

        scaled_width = int(image.get_width() * camera.zoom)
        scaled_height = int(image.get_height() * camera.zoom)

        image = pygame.transform.scale(image, (scaled_width, scaled_height))

        screen_pos = camera.world_to_screen(self.player_pos)
        
        rect = image.get_rect(center=screen_pos)
        screen.blit(image, rect)

        collision_center = camera.world_to_screen(self.player_pos + self.collision_offset)
        debug_rect = pygame.Rect(0, 0, self.hitbox.width * camera.zoom, self.hitbox.height * camera.zoom)
        debug_rect.center = collision_center
        pygame.draw.rect(screen, "red", debug_rect, 1)

    def draw_health_bar(self, screen, camera):
        health_ratio = self.health / self.max_health
        bar_width = 20
        bar_height = 3
        screen_pos = camera.world_to_screen(self.player_pos)
        filled_width = health_ratio * bar_width
        bar_x = screen_pos.x - (bar_width * camera.zoom) / 2
        bar_y = screen_pos.y - (7 * camera.zoom)
        pygame.draw.rect(screen, "darkred", (bar_x, bar_y, bar_width * camera.zoom, bar_height * camera.zoom))
        pygame.draw.rect(screen, "green", (bar_x, bar_y, filled_width * camera.zoom, bar_height * camera.zoom))

    def animate(self, dt):
        if self.is_attacking:
            animation_speed = self.attack_animation_speed
        else:
            animation_speed = self.animation_speed

        self.animation_timer += dt

        if self.animation_timer >= animation_speed:
            self.current_frame += 1
            self.animation_timer -= animation_speed

        if self.current_frame >= len(self.current_animation):
            self.current_frame = 0
            if self.is_attacking:
                self.is_attacking = False

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_w, pygame.K_s, pygame.K_a, pygame.K_d) and event.key not in self.held_keys:
                self.held_keys.append(event.key)
        elif event.type == pygame.KEYUP:
            if event.key in self.held_keys:
                self.held_keys.remove(event.key)

    def move(self, dt, world):
        direction = pygame.Vector2(0, 0)
        self.is_moving = False
        for key in self.held_keys:
            if key == pygame.K_w:
                direction.y = -1
            if key == pygame.K_s:
                direction.y = +1
            if key == pygame.K_a:
                direction.x = -1
            if key == pygame.K_d:
                direction.x = +1
        if direction.length() > 0:
            self.is_moving = True
            direction = direction.normalize()
            self.player_pos += direction * self.speed * dt

        self.hitbox.center = self.player_pos + self.collision_offset
        if not world.walkable_area.contains(self.hitbox):
            self.hitbox.clamp_ip(world.walkable_area)
            self.player_pos = pygame.Vector2(self.hitbox.center) - self.collision_offset

    def update_damage_timer(self, dt):
            if self.damage_timer > 0:
                self.damage_timer -= dt
                if self.damage_timer < 0:
                    self.damage_timer = 0

    def select_animation(self):
        previous_animation = self.current_animation

        if self.facing == "down":
            if self.is_attacking:
                self.current_animation = self.attack_down
            elif self.is_moving:
                self.current_animation = self.run_down
            else:
                self.current_animation = self.idle_down
        elif self.facing == "down_right":
            if self.is_attacking:
                self.current_animation = self.attack_down_right
            elif self.is_moving:
                self.current_animation = self.run_down_right
            else:
                self.current_animation = self.idle_down_right
        elif self.facing == "right":
            if self.is_attacking:
                self.current_animation = self.attack_right
            elif self.is_moving:
                self.current_animation = self.run_right
            else:
                self.current_animation = self.idle_right
        elif self.facing == "up_right":
            if self.is_attacking:
                self.current_animation = self.attack_up_right
            elif self.is_moving:
                self.current_animation = self.run_up_right
            else:
                self.current_animation = self.idle_up_right
        elif self.facing == "up":
            if self.is_attacking:
                self.current_animation = self.attack_up
            elif self.is_moving:
                self.current_animation = self.run_up
            else:
                self.current_animation = self.idle_up
        elif self.facing == "up_left":
            if self.is_attacking:
                self.current_animation = self.attack_up_left
            elif self.is_moving:
                self.current_animation = self.run_up_left
            else:
                self.current_animation = self.idle_up_left
        elif self.facing == "left":
            if self.is_attacking:
                self.current_animation = self.attack_left
            elif self.is_moving:
                self.current_animation = self.run_left
            else:
                self.current_animation = self.idle_left
        elif self.facing == "down_left":
            if self.is_attacking:
                self.current_animation = self.attack_down_left
            elif self.is_moving:
                self.current_animation = self.run_down_left
            else:
                self.current_animation = self.idle_down_left

        if previous_animation is not self.current_animation:
            self.current_frame = 0
            self.animation_timer = 0

    def aim(self, camera):
        if self.is_attacking:
            return
        mouse_pos = pygame.Vector2(pygame.mouse.get_pos())
        mouse_pos = camera.screen_to_world(mouse_pos)
        direction = mouse_pos - self.player_pos
        angle = direction.as_polar()[1]
        angle = angle % 360
        if 67.5 <= angle < 112.5:
            self.facing = "down"
        elif 22.5 <= angle < 67.5:
            self.facing = "down_right"
        elif angle >= 337.5 or angle < 22.5:
            self.facing = "right"
        elif 292.5 <= angle < 337.5:
            self.facing = "up_right"
        elif 247.5 <= angle < 292.5:
            self.facing = "up"
        elif 202.5 <= angle < 247.5:
            self.facing = "up_left"
        elif 157.5 <= angle < 202.5:
            self.facing = "left"
        elif 112.5 <= angle < 157.5:
            self.facing = "down_left"

    def start_attack(self, camera):
        if not self.is_attacking:
            self.is_attacking = True
            self.projectile_released = False
            mouse_position = pygame.Vector2(pygame.mouse.get_pos())
            mouse_position = camera.screen_to_world(mouse_position)
            self.attack_direction = mouse_position - pygame.Vector2(self.hitbox.center)

    def ready_to_shoot(self):
        return self.is_attacking and self.current_frame == self.attack_release_frame and not self.projectile_released

    def shoot(self, assets):
        spawn_position = pygame.Vector2(self.hitbox.center)
        direction = self.attack_direction
        if direction.length() > 0:
            return Projectile(spawn_position, direction, assets)

    def check_collision(self, enemy):
        return self.hitbox.colliderect(enemy.hitbox)        

    def take_damage(self, amount):
        if self.damage_timer == 0:  
            self.health -= amount
            if self.health < 0:
                self.health = 0
            self.damage_timer = self.damage_cooldown

    def is_dead(self):
        return self.health <= 0

