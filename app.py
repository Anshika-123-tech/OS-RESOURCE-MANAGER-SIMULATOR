
import sys


def main():
    if "--gui" in sys.argv:
        from os_simulator.gui import launch_gui
        launch_gui()
    else:
        from os_simulator.cli import main as launch_cli
        launch_cli()


if __name__ == "__main__":
    main()
