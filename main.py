import pyray as pr


WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600


def main():
    pr.init_window(WINDOW_WIDTH, WINDOW_HEIGHT, "Raycaster")
    pr.set_target_fps(60)
    while not pr.window_should_close():
        pr.clear_background((0, 0, 0))
        pr.begin_drawing()
        pr.end_drawing()

    pr.close_window()


if __name__ == "__main__":
    main()
