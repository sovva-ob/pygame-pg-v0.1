# === imports === #
from pathlib import Path
import pygame
from player import Player
from enemy import Enemy
from spawn import Spawner
from camera import Camera
from world import World

# === pygame initialization === #
pygame.init()
screen = pygame.display.set_mode((1280, 720))
clock = pygame.time.Clock()
running = True
game_state = "playing"
dt = 0
survival_time = 0.0
kill_count = 0

font = pygame.font.Font(None, 72)
game_over_text = font.render("GAME OVER", False, "black")
game_over_rect = game_over_text.get_rect(center=screen.get_rect().center)

hud_font = pygame.font.Font(None, 25)

score_font = pygame.font.Font(None, 48)


# === asset paths === #
assets = Path(__file__).resolve().parent / "assets"

# === entity initialization === #
player = Player(screen, assets)
player_pos = pygame.Vector2(screen.get_width() / 2, screen.get_height() / 2)

camera = Camera(screen)

world = World(assets)

spawner = Spawner()

active_projectiles = []

active_enemies = []
active_enemies.append(Enemy((800, 400)))

def reset_game():
    player = Player(screen, assets)
    camera = Camera(screen)
    spawner = Spawner()
    active_projectiles = []
    active_enemies = []
    active_enemies.append(Enemy((800, 400)))
    return player, camera, spawner, active_projectiles, active_enemies


# === game loop === #
while running:

    # pygame.QUIT event means the user clicked x to close window
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if game_state == "playing":
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                player.start_attack(camera)

            player.handle_event(event)

        elif game_state == "game_over":
            if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                player, camera, spawner, active_projectiles, active_enemies = reset_game()
                survival_time = 0.0
                kill_count = 0
                game_state = "playing"

    if game_state == "playing":
        survival_time += dt

        # === player movement and camera === #
        player.move(dt, world)
        player.update_damage_timer(dt)
        camera.follow(player.player_pos, world)

        # === player aiming and animation === #
        player.aim(camera)
        player.select_animation()
        player.animate(dt)

        # === projectile spawning === #
        if player.ready_to_shoot():
            projectile = player.shoot(assets)
            if projectile is not None:
                active_projectiles.append(projectile)
                player.projectile_released = True

        # === enemy spawning === #
        new_enemy = spawner.update(dt, world, player)

        if new_enemy is not None:
            active_enemies.append(new_enemy)

        # === enemy movement === #
        for enemy in active_enemies:
            enemy.move(dt, player, active_enemies)
            if player.check_collision(enemy):
                player.take_damage(enemy.damage)

        # === projectile updates and collisions === #
        for projectile in active_projectiles:
            projectile.move(dt)
            if projectile.state == "flying":
                for enemy in active_enemies:
                    if enemy.is_dead():
                        continue
                    if projectile.check_collision(enemy):
                        enemy.take_damage(projectile.damage)
                        projectile.impact()
                        break
            projectile.animate(dt)
            projectile.check_bounds(world)

        # === projectile cleanup === #
        remaining_projectiles = []

        for projectile in active_projectiles:
            if projectile.state != "finished":
                remaining_projectiles.append(projectile)

        active_projectiles = remaining_projectiles

        # === enemy cleanup === #
        remaining_enemies = []

        for enemy in active_enemies:
            if not enemy.is_dead():
                remaining_enemies.append(enemy)
            else:
                kill_count += 1

        active_enemies = remaining_enemies

        if player.is_dead():
            game_state = "game_over"
            final_score = int(survival_time) + (kill_count * 10)

    # === rendering logic === #
    screen.fill("black")    # fill screen with color, wipe away anything from last frame
    world.draw(screen, camera)

    for enemy in active_enemies:
        enemy.draw(screen, camera)

    player.draw(screen, camera)
    player.draw_health_bar(screen, camera)
    for projectile in active_projectiles:
        projectile.draw(screen, camera)

    timer_text = hud_font.render(f"|Time: {survival_time:.2f}", False, "black")
    screen.blit(timer_text, (10, 10))
    kill_count_text = hud_font.render(f"|Kills: {kill_count}",False, "black")
    screen.blit(kill_count_text, (10, 33))

    if game_state == "game_over":
        screen.blit(game_over_text, game_over_rect)

        final_score_text = score_font.render(f"Final Score: {final_score}", False, "black")
        final_score_rect = final_score_text.get_rect(midtop=game_over_rect.midbottom)
        screen.blit(final_score_text, final_score_rect)

        restart_text = hud_font.render("Press R to restart", False, "black")
        restart_text_rect = restart_text.get_rect(midtop=final_score_rect.midbottom)
        screen.blit(restart_text, restart_text_rect)

    # flip() the display to put your work on screen
    pygame.display.flip()

    # limits FPS to 60
    # dt is delta time in seconds since Last frame, used for framerate-
    # independant physics
    dt = clock.tick(60) / 1000

pygame.quit()