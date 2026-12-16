import argparse
import sys

from endless_zoom.commands.render_chain import RenderChain
from endless_zoom.commands.render_zoom import RenderZoom
from endless_zoom.errors.zoom_error import ZoomError


def main(argv=None):
    parser = argparse.ArgumentParser(prog="endless-zoom")
    parser.add_argument("outer", nargs="?", help="Path of the outer image.")
    parser.add_argument("inner", nargs="?", help="Path of the inner image.")
    parser.add_argument("--project")
    parser.add_argument("--scale", type=float)
    parser.add_argument("--center-x", type=float)
    parser.add_argument("--center-y", type=float)
    parser.add_argument("--duration", type=float, required=True)
    parser.add_argument("--fps", type=int, required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args(argv)
    try:
        if args.project is not None:
            render_chain = RenderChain()
            render_chain.call(
                project_path=args.project,
                duration=args.duration,
                fps=args.fps,
                output_path=args.output,
            )
            return
        missing = (
            args.outer is None
            or args.inner is None
            or args.scale is None
            or args.center_x is None
            or args.center_y is None
        )
        if missing is True:
            parser.error("the two-image zoom needs OUTER, INNER, --scale, --center-x, and --center-y")
        render_zoom = RenderZoom()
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
