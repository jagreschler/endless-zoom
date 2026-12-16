import argparse
import sys

from endless_zoom.commands.render_zoom import RenderZoom
from endless_zoom.errors.zoom_error import ZoomError


def main(argv=None):
    parser = argparse.ArgumentParser(prog="endless-zoom")
    parser.add_argument("outer", help="Path of the outer image.")
    parser.add_argument("inner", help="Path of the inner image.")
    parser.add_argument("--scale", type=float, required=True)
    parser.add_argument("--center-x", type=float, required=True)
    parser.add_argument("--center-y", type=float, required=True)
    parser.add_argument("--duration", type=float, required=True)
    parser.add_argument("--fps", type=int, required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args(argv)
    render_zoom = RenderZoom()
    try:
        render_zoom.call(
            outer_path=args.outer,
            inner_path=args.inner,
            scale=args.scale,
            center_x=args.center_x,
            center_y=args.center_y,
            duration=args.duration,
            fps=args.fps,
            output_path=args.output,
        )
    except ZoomError as error:
        print(error.message, file=sys.stderr)
        raise SystemExit(1)


if __name__ == "__main__":
    sys.exit(main())
