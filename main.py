import math

import pyray as pr


WINDOW_WIDTH = 640
WINDOW_HEIGHT = 480
SCREEN_TEXTURE_WIDTH = 640
SCREEN_TEXTURE_HEIGHT = 480
MAP_WIDTH = 24
MAP_HEIGHT = 24

# fmt: off
world_map: list[int] = [
  1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,
  1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,
  1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,
  1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,
  1,0,0,0,0,0,2,2,2,2,2,0,0,0,0,3,0,3,0,3,0,0,0,1,
  1,0,0,0,0,0,2,0,0,0,2,0,0,0,0,0,0,0,0,0,0,0,0,1,
  1,0,0,0,0,0,2,0,0,0,2,0,0,0,0,3,0,0,0,3,0,0,0,1,
  1,0,0,0,0,0,2,0,0,0,2,0,0,0,0,0,0,0,0,0,0,0,0,1,
  1,0,0,0,0,0,2,2,0,2,2,0,0,0,0,3,0,3,0,3,0,0,0,1,
  1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,
  1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,
  1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,
  1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,
  1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,
  1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,
  1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,
  1,4,4,4,4,4,4,4,4,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,
  1,4,0,4,0,0,0,0,4,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,
  1,4,0,0,0,0,5,0,4,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,
  1,4,0,4,0,0,0,0,4,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,
  1,4,0,4,4,4,4,4,4,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,
  1,4,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,
  1,4,4,4,4,4,4,4,4,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,
  1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,
] # fmt: on

def xy(x: int, y: int) -> int:
    return x + y * MAP_WIDTH

def main():
    # player
    player_pos_x: float = 22.
    player_pos_y: float = 12.

    # player direction vector
    player_dir_x: float = -1.
    player_dir_y: float = 0.

    # camera plane
    camera_plane_x: float = 0.
    camera_plane_y: float = 0.66

    frame_time = 0

    pr.set_window_state(pr.ConfigFlags.FLAG_WINDOW_RESIZABLE)
    pr.init_window(WINDOW_WIDTH, WINDOW_HEIGHT, "Raycaster")
    target = pr.load_render_texture(WINDOW_WIDTH, WINDOW_HEIGHT)
    # pr.set_target_fps(60)

    while not pr.window_should_close():
        pr.begin_texture_mode(target)
        pr.clear_background(pr.BLACK)

        for x in range(WINDOW_WIDTH):
            # calculate ray position and direction
            camera_x = 2 * x / WINDOW_WIDTH - 1 # x-coordinate in camera space
            ray_dir_x = player_dir_x + camera_plane_x * camera_x
            ray_dir_y = player_dir_y + camera_plane_y * camera_x

            # which cell the player is in
            map_x: int = int(player_pos_x)
            map_y: int = int(player_pos_y)

            # length of ray from current pos to next x- or y-side
            side_dist_x: float = 0
            side_dist_y: float = 0

            # length of ray from one x- or y-side to next x- or y-side
            delta_dist_x: float = 1e30 if ray_dir_x == 0 else abs(1 / ray_dir_x)
            delta_dist_y: float = 1e30 if ray_dir_y == 0 else abs(1 / ray_dir_y)
            perp_wall_dist: float = 0

            # what direction to step in x- or y-direction (either +1 or -1)
            step_x: int = 0
            step_y: int = 0

            hit: bool = False # wall hit
            side: int = 0# NS or EW wall hit (0 for EW, 1 for NS)

            # calculate step and initial side_dist
            if ray_dir_x < 0:
                step_x = -1
                side_dist_x = (player_pos_x - map_x) * delta_dist_x
            else:
                step_x = 1
                side_dist_x = (map_x + 1. - player_pos_x) * delta_dist_x
            
            if ray_dir_y < 0:
                step_y = -1
                side_dist_y = (player_pos_y - map_y) * delta_dist_y
            else:
                step_y = 1
                side_dist_y = (map_y + 1. - player_pos_y) * delta_dist_y
            
            while not hit:
                if side_dist_x < side_dist_y:
                    side_dist_x += delta_dist_x
                    map_x += step_x
                    side = 0
                else:
                    side_dist_y += delta_dist_y
                    map_y += step_y
                    side = 1
                
                if world_map[xy(map_x, map_y)] > 0:
                    hit = True
            
            if side == 0:
                perp_wall_dist = side_dist_x - delta_dist_x
            else:
                perp_wall_dist = side_dist_y - delta_dist_y
            
            line_height = WINDOW_HEIGHT / perp_wall_dist

            draw_start = max(0, (-line_height + WINDOW_HEIGHT) / 2)
            draw_end = min(WINDOW_HEIGHT - 1, (line_height + WINDOW_HEIGHT) / 2)
            
            color = pr.YELLOW
            match world_map[xy(map_x, map_y)]:
                case 1:
                    color = pr.RED
                case 2:
                    color = pr.GREEN
                case 3:
                    color = pr.BLUE
                case 4:
                    color = pr.WHITE
                case _:
                    color = pr.YELLOW

            pr.draw_line(x, int(draw_start), x, int(draw_end), color)

        pr.end_texture_mode()

        texture_x = (pr.get_screen_width() - SCREEN_TEXTURE_WIDTH) // 2
        texture_y =  (pr.get_screen_height() - SCREEN_TEXTURE_HEIGHT) // 2

        pr.begin_drawing()
        pr.clear_background(pr.BLACK)
        pr.draw_texture(target.texture, texture_x, texture_y, pr.WHITE)
        pr.draw_fps(10, 10)


        pr.end_drawing()

        frame_time = pr.get_frame_time()

        move_speed = frame_time * 5.0
        rot_speed = frame_time * 2.5

        if pr.is_key_pressed(pr.KeyboardKey.KEY_F11):
            pr.toggle_fullscreen()

        if pr.is_key_down(pr.KeyboardKey.KEY_LEFT_SHIFT):
            move_speed *= 1.5

        if pr.is_key_down(pr.KeyboardKey.KEY_UP) or pr.is_key_down(pr.KeyboardKey.KEY_W):
            if world_map[xy(int(player_pos_x + player_dir_x * move_speed), int(player_pos_y))] == 0: # type: ignore
                player_pos_x += player_dir_x * move_speed
            if world_map[xy(int(player_pos_x), int(player_pos_y + player_dir_y * move_speed))] == 0: # type: ignore
                player_pos_y += player_dir_y * move_speed
        
        if pr.is_key_down(pr.KeyboardKey.KEY_DOWN) or pr.is_key_down(pr.KeyboardKey.KEY_S):
            if world_map[xy(int(player_pos_x - player_dir_x * move_speed), int(player_pos_y))] == 0: # type: ignore
                player_pos_x -= player_dir_x * move_speed
            if world_map[xy(int(player_pos_x), int(player_pos_y - player_dir_y * move_speed))] == 0: # type: ignore
                player_pos_y -= player_dir_y * move_speed
        
        if pr.is_key_down(pr.KeyboardKey.KEY_RIGHT) or pr.is_key_down(pr.KeyboardKey.KEY_D):
            if world_map[xy(int(player_pos_x + camera_plane_x * move_speed), int(player_pos_y))] == 0: # type: ignore
                player_pos_x += camera_plane_x * move_speed
            if world_map[xy(int(player_pos_x), int(player_pos_y + camera_plane_y * move_speed))] == 0: # type: ignore
                player_pos_y += camera_plane_y * move_speed
        
        if pr.is_key_down(pr.KeyboardKey.KEY_LEFT) or pr.is_key_down(pr.KeyboardKey.KEY_A):
            if world_map[xy(int(player_pos_x - camera_plane_x * move_speed), int(player_pos_y))] == 0: # type: ignore
                player_pos_x -= camera_plane_x * move_speed
            if world_map[xy(int(player_pos_x), int(player_pos_y - camera_plane_y * move_speed))] == 0: # type: ignore
                player_pos_y -= camera_plane_y * move_speed
        
        if pr.is_key_down(pr.KeyboardKey.KEY_K):
            old_dir_x = player_dir_x
            player_dir_x = player_dir_x * math.cos(-rot_speed) - player_dir_y * math.sin(-rot_speed)
            player_dir_y = old_dir_x * math.sin(-rot_speed) + player_dir_y * math.cos(-rot_speed)
            old_plane_x = camera_plane_x
            camera_plane_x = camera_plane_x * math.cos(-rot_speed) - camera_plane_y * math.sin(-rot_speed)
            camera_plane_y = old_plane_x * math.sin(-rot_speed) + camera_plane_y * math.cos(-rot_speed)
        
        if pr.is_key_down(pr.KeyboardKey.KEY_J):
            old_dir_x = player_dir_x
            player_dir_x = player_dir_x * math.cos(rot_speed) - player_dir_y * math.sin(rot_speed)
            player_dir_y = old_dir_x * math.sin(rot_speed) + player_dir_y * math.cos(rot_speed)
            old_plane_x = camera_plane_x
            camera_plane_x = camera_plane_x * math.cos(rot_speed) - camera_plane_y * math.sin(rot_speed)
            camera_plane_y = old_plane_x * math.sin(rot_speed) + camera_plane_y * math.cos(rot_speed)

    pr.close_window()


if __name__ == "__main__":
    main()
