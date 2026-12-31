"""CLI interface for memeplotlib: ``python -m memeplotlib``."""

from __future__ import annotations

import argparse
import sys
from typing import TYPE_CHECKING, Any

from memeplotlib import __version__
from memeplotlib._template import EXPECTED_ERRORS

if TYPE_CHECKING:
    from collections.abc import Callable

    from matplotlib.figure import Figure


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="memeplotlib",
        description="Create memes from the command line using matplotlib.",
    )
    parser.add_argument("--version", action="version", version=f"memeplotlib {__version__}")
    sub = parser.add_subparsers(dest="command")

    sub.add_parser("list", help="List all available meme templates.")

    sp_search = sub.add_parser("search", help="Search templates by keyword.")
    sp_search.add_argument("query", help="Search term.")

    sp_info = sub.add_parser("info", help="Show details for a template.")
    sp_info.add_argument("template_id", help="Template ID (e.g. 'drake', 'doge').")

    sp_gallery = sub.add_parser("gallery", help="Save a picture that shows several templates.")
    sp_gallery.add_argument(
        "query", nargs="?", default="", help="Search term (default: start of the full list)."
    )
    sp_gallery.add_argument(
        "--limit", type=int, default=None, help="The most templates to show (default: 12)."
    )
    sp_gallery.add_argument(
        "--columns", type=int, default=None, help="Pictures per row (default: 4)."
    )

    sp_preview = sub.add_parser(
        "preview", help="Save a picture that shows where a template's captions go."
    )
    sp_preview.add_argument("template_id", help="Template ID (e.g. 'drake', 'doge').")

    for sp, name in ((sp_gallery, "gallery.png"), (sp_preview, "preview.png")):
        sp.add_argument(
            "-o",
            "--out",
            "--output",
            dest="out",
            default=name,
            help=f"Output file path (default: {name}).",
        )

    # 'meme' (canonical) and 'create' (alias for backward compatibility)
    for name, help_text in (
        ("meme", "Render a meme and save it to a file."),
        ("create", "Alias for 'meme'."),
    ):
        sp = sub.add_parser(name, help=help_text)
        sp.add_argument("template", help="Template ID, image path, or URL.")
        sp.add_argument("lines", nargs="*", help="Caption text lines (top, bottom, ...).")
        sp.add_argument(
            "-o",
            "--out",
            "--output",
            dest="out",
            default="meme.png",
            help="Output file path (default: meme.png).",
        )
        sp.add_argument("--font", default=None, help="Font family name.")
        sp.add_argument(
            "--color", default=None, help="Caption text color (any matplotlib color spec)."
        )
        sp.add_argument(
            "--style",
            default=None,
            choices=["upper", "lower", "none"],
            help="Caption text transform.",
        )
        sp.add_argument(
            "--outline-color",
            dest="outline_color",
            default=None,
            help="Caption outline color (forces the Pillow backend under 'auto').",
        )
        sp.add_argument(
            "--outline-width",
            dest="outline_width",
            type=float,
            default=None,
            help="Caption outline width (forces the Pillow backend under 'auto').",
        )
        sp.add_argument(
            "--fontsize",
            type=float,
            default=None,
            help="Largest font size, in pixels of the template image "
            "(in points with --backend matplotlib).",
        )
        sp.add_argument("--dpi", type=int, default=None, help="DPI for the rendered output.")
        sp.add_argument(
            "--backend",
            default=None,
            choices=["auto", "memegen", "pillow", "matplotlib"],
            help="Rendering backend (default: 'auto').",
        )
        sp.add_argument(
            "--ext",
            dest="extension",
            default=None,
            choices=["png", "jpg", "jpeg", "gif", "webp"],
            help="Output format requested from memegen (default: png).",
        )
        sp.add_argument(
            "--width", type=int, default=None, help="Width in pixels to request from memegen."
        )
        sp.add_argument(
            "--height", type=int, default=None, help="Height in pixels to request from memegen."
        )
        sp.add_argument(
            "--layout", default=None, help="'top' puts the text in a bar above the picture."
        )
        sp.add_argument(
            "--background",
            default=None,
            help="Image URL that replaces the template image (memegen 'custom' template).",
        )
        sp.add_argument(
            "--alt-text",
            dest="alt_text",
            default=None,
            help=(
                "Description of the meme for screen-reader users, embedded in "
                "the saved file (default: generated from the template and captions)."
            ),
        )
        sp.add_argument(
            "--template-style",
            dest="template_style",
            default=None,
            help="Memegen template-specific style (e.g. 'padding' for drake).",
        )

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    if args.command is None:
        parser.print_help()
        return 0

    try:
        if args.command == "list":
            return _cmd_list()
        if args.command == "search":
            return _cmd_search(args.query)
        if args.command == "info":
            return _cmd_info(args.template_id)
        if args.command == "gallery":
            return _cmd_gallery(args)
        if args.command == "preview":
            return _cmd_preview(args)
        if args.command in ("meme", "create"):
            return _cmd_meme(args)
    except EXPECTED_ERRORS as exc:
        # One readable line on stderr, not a traceback.
        print(f"memeplotlib: error: {exc}", file=sys.stderr)
        return 1

    return 0


def _cmd_list() -> int:
    from memeplotlib._template import TemplateRegistry

    registry = TemplateRegistry()
    catalog = registry.list_all()
    print(f"{'ID':<20} {'Name':<40}")
    print("-" * 60)
    for item in catalog:
        tid = item.get("id", "")
        name = item.get("name", "")
        print(f"{tid:<20} {name:<40}")
    print(f"\n{len(catalog)} templates available")
    return 0


def _cmd_search(query: str) -> int:
    from memeplotlib._template import TemplateRegistry

    registry = TemplateRegistry()
    results = registry.search(query)
    if not results:
        print(f"No templates found matching '{query}'")
        return 0
    print(f"{'ID':<20} {'Name':<40}")
    print("-" * 60)
    for item in results:
        tid = item.get("id", "")
        name = item.get("name", "")
        print(f"{tid:<20} {name:<40}")
    print(f"\n{len(results)} results")
    return 0


def _cmd_info(template_id: str) -> int:
    from memeplotlib._template import TemplateRegistry

    # Resolve through the registry so the cached catalog is used before
    # falling back to a direct API lookup.
    tmpl = TemplateRegistry().get(template_id)

    print(f"ID:       {tmpl.id}")
    print(f"Name:     {tmpl.name}")
    print(f"URL:      {tmpl.image_url}")
    print(f"Lines:    {tmpl.lines_count}")
    print(f"Overlays: {tmpl.overlays_count}")
    print(f"Styles:   {', '.join(tmpl.styles) or '(default)'}")
    print(f"Keywords: {', '.join(tmpl.keywords) or '(none)'}")
    if tmpl.example:
        print(f"Example:  {' / '.join(tmpl.example)}")
    return 0


def _draw_and_save(
    args: argparse.Namespace,
    function: Callable[..., tuple[Figure, object]],
    *inputs: str,
    **options: Any,
) -> int:
    """Run *function*, save its figure, and say where the file is and what it shows."""
    import matplotlib

    matplotlib.use("Agg")

    from memeplotlib._alt import get_alt_text
    from memeplotlib._save import output_path

    out = output_path(args.out)
    fig, _ = function(*inputs, savefig=out, **options)
    print(f"Saved to {out}")
    alt = get_alt_text(fig)
    if alt:
        print(f"Alt text: {alt}")
    return 0


def _cmd_gallery(args: argparse.Namespace) -> int:
    from memeplotlib._gallery import gallery

    sizes = {"limit": args.limit, "columns": args.columns}
    given = {name: value for name, value in sizes.items() if value is not None}
    return _draw_and_save(args, gallery, args.query, **given)


def _cmd_preview(args: argparse.Namespace) -> int:
    from memeplotlib._gallery import preview

    return _draw_and_save(args, preview, args.template_id)


def _cmd_meme(args: argparse.Namespace) -> int:
    from memeplotlib._api import meme

    kwargs: dict[str, Any] = {}
    for key in (
        "font",
        "color",
        "outline_color",
        "outline_width",
        "style",
        "fontsize",
        "dpi",
        "backend",
        "extension",
        "width",
        "height",
        "layout",
        "background",
        "template_style",
        "alt_text",
    ):
        value = getattr(args, key, None)
        if value is not None:
            kwargs[key] = value

    return _draw_and_save(args, meme, args.template, *args.lines, **kwargs)


if __name__ == "__main__":
    sys.exit(main())
