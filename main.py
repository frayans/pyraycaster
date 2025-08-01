import pyray as pr


WINDOW_WIDTH = 640
WINDOW_HEIGHT = 480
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

    pr.init_window(WINDOW_WIDTH, WINDOW_HEIGHT, "Raycaster")
    pr.set_target_fps(60)

    while not pr.window_should_close():
        pr.clear_background((0, 0, 0))
        pr.begin_drawing()
        pr.draw_fps(10, 10)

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

            draw_start = -line_height / 2 + WINDOW_HEIGHT / 2
            if draw_start < 0:
                draw_start = 0
            draw_end = line_height / 2 + WINDOW_HEIGHT / 2
            if draw_end >- WINDOW_HEIGHT:
                draw_end = WINDOW_HEIGHT - 1
            
            color = pr.Color(255, 255, 0)
            match world_map[xy(map_x, map_y)]:
                case 1:
                    color = pr.Color(255, 0, 0)
                case 2:
                    color = pr.Color(0, 255, 0)
                case 3:
                    color = pr.Color(0, 0, 255)
                case 4:
                    color = pr.Color(255, 255, 255)
                case _:
                    pass
            
            if side == 1:
                pass

            pr.draw_line(x, int(draw_start), x, int(draw_end), color)

        pr.end_drawing()

        frame_time = pr.get_frame_time() / 1000

        move_speed = frame_time * 5.
        rot_speed = frame_time * 3.

        if pr.is_key_pressed(pr.KeyboardKey.KEY_UP):
            if world_map[xy(player_pos_x + player_dir_x * move_speed, player_pos_y)] == 0: # type: ignore
                player_pos_x += player_dir_x * move_speed
            if world_map[xy(player_pos_x, player_pos_y + player_dir_y * move_speed)] == 0: # type: ignore
                player_pos_y += player_dir_y * move_speed
        
        if pr.is_key_pressed(pr.KeyboardKey.KEY_DOWN):
            if world_map[xy(player_pos_x - player_dir_x * move_speed, player_pos_y)] == 0: # type: ignore
                player_pos_x -= player_dir_x * move_speed
            if world_map[xy(player_pos_x, player_pos_y - player_dir_y * move_speed)] == 0: # type: ignore
                player_pos_y -= player_dir_y * move_speed

    pr.close_window()


if __name__ == "__main__":
    main()
