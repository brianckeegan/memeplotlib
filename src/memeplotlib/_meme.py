"""Object-oriented Meme API."""

from __future__ import annotations

import io
from collections.abc import Sequence
from pathlib import Path
from typing import TYPE_CHECKING, Any

import matplotlib.pyplot as plt
import numpy as np
from matplotlib._pylab_helpers import Gcf

from memeplotlib._alt import default_meme_alt_text, get_alt_text, set_alt_text
from memeplotlib._cache import default_cache
from memeplotlib._config import config
from memeplotlib._rendering import render_meme
from memeplotlib._save import SaveTarget, check_not_a_source, save_figure
from memeplotlib._template import Template, TextPosition, _picture_array, _resolve_template
from memeplotlib._url import OverlaySpec

if TYPE_CHECKING:
    from matplotlib.axes import Axes
    from matplotlib.figure import Figure

    from memeplotlib._template import ImageSource


class Meme:
    """A meme builder with a fluent (chainable) API.

    Parameters
    ----------
    template : str, Path, picture, or Template
        Template identifier (memegen ID, file path, URL), a picture (Pillow
        image, NumPy array or matplotlib figure) or a :class:`Template`
        instance.
    *lines : str
        Initial text lines.
    font : str or None, optional
        Font family name.
    color : str or None, optional
        Text fill color.
    outline_color : str or None, optional
        Text outline color. Forces the Pillow backend under
        ``backend="auto"``, since memegen renders a hard-coded black stroke.
    outline_width : float or None, optional
        Outline stroke width; under Pillow it scales with the fitted font
        size (each unit adds 1/24 of it). Forces the Pillow backend under
        ``backend="auto"``.
    fontsize : float or None, optional
        Font size: points under the matplotlib backend, pixels at the
        template's native resolution (used as a maximum) under Pillow.
        Forces the Pillow backend under ``backend="auto"`` (memegen always
        auto-fits).
    style : str or None, optional
        Text transform -- ``"upper"``, ``"lower"``, or ``"none"``.
    backend : str or None, optional
        Override the rendering backend (``"auto"``, ``"memegen"``,
        ``"pillow"``, ``"matplotlib"``). ``None`` uses ``config["backend"]``.
    extension : str or None, optional
        Output format requested from memegen (``"png"``, ``"jpg"``,
        ``"gif"``, ``"webp"``). memegen backend only. GIF and WebP memes are
        animated; :meth:`save` keeps the animation in a file with the same
        ending, such as ``"meme.gif"``.
    width, height : int or None, optional
        Size in pixels of the picture to request from memegen; use the
        ``figsize`` and ``dpi`` of :meth:`render` to set the size of a saved
        file. memegen backend only.
    layout : str or None, optional
        ``"top"`` writes the captions in a white bar above the picture; see
        :func:`meme`.
    background : str or None, optional
        Custom background image URL. memegen backend only.
    overlays : sequence of OverlaySpec or None, optional
        Ad-hoc overlay image placements. memegen backend only.
    template_style : str or None, optional
        Template-specific memegen style (e.g. ``"padding"`` for ``"drake"``). memegen backend
        only.
    alt_text : str or None, optional
        Text alternative for screen-reader users. ``None`` generates one
        from the template name and captions; see :attr:`alt_text`.

    Examples
    --------
    >>> from memeplotlib import Meme
    >>> Meme("xy").top("label").bottom("all the axes").show()

    >>> m = Meme("ackbar").top("a 3D pie chart").bottom("it's a trap")
    >>> fig, ax = m.render()
    >>> m.save("output.png")

    >>> # Per-line override forces the Pillow backend.
    >>> Meme("keanu").top("what if").line(1, "y is x", fontsize=48).save("out.png")
    """

    def __init__(
        self,
        template: ImageSource | Template,
        *lines: str,
        font: str | None = None,
        color: str | None = None,
        outline_color: str | None = None,
        outline_width: float | None = None,
        fontsize: float | None = None,
        style: str | None = None,
        backend: str | None = None,
        extension: str | None = None,
        width: int | None = None,
        height: int | None = None,
        layout: str | None = None,
        background: str | None = None,
        overlays: Sequence[OverlaySpec] | None = None,
        template_style: str | None = None,
        alt_text: str | None = None,
    ):
        self._template_ref: str | Path | None = None
        self._template: Template | None = None

        if isinstance(template, str | Path):
            self._template_ref = template
        else:
            self._template = _resolve_template(template)

        self._lines: list[str] = list(lines)
        self._font = font
        self._color = color
        self._outline_color = outline_color
        self._outline_width = outline_width
        self._fontsize = fontsize
        self._style = style
        self._backend = backend
        self._extension = extension
        self._width = width
        self._height = height
        self._layout = layout
        self._background = background
        self._overlays = list(overlays) if overlays else None
        self._template_style = template_style
        self._alt_text = alt_text
        self._per_line_overrides: dict[int, dict[str, object]] = {}
        self._fig: Figure | None = None
        self._ax: Axes | None = None
        self._render_dpi: int | None = None

    def __getstate__(self) -> dict[str, Any]:
        """Leave out the drawn figure, so that a copy or a pickle draws its own."""
        return {
            **self.__dict__,
            "_lines": list(self._lines),
            "_per_line_overrides": {i: dict(o) for i, o in self._per_line_overrides.items()},
            "_fig": None,
            "_ax": None,
            "_render_dpi": None,
        }

    def __repr__(self) -> str:
        template = self._template_ref if self._template is None else self._template.id
        return f"Meme({', '.join(repr(str(part or '')) for part in (template, *self._lines))})"

    def _repr_png_(self) -> tuple[bytes, dict[str, str]]:
        """Show the meme when it is the last line of a notebook cell."""
        is_new = self._fig is None
        fig, _ = self.render() if self._fig is None or self._ax is None else (self._fig, self._ax)
        buffer = io.BytesIO()
        fig.savefig(buffer, format="png", bbox_inches="tight", pad_inches=0)
        if is_new:
            plt.close(fig)  # or the notebook would show it a second time
        return buffer.getvalue(), {"alt": self.alt_text}

    def _picture(self) -> np.ndarray:
        """Return the finished meme as an image, without touching an earlier render."""
        earlier = self._fig, self._ax, self._render_dpi
        fig, ax = self.render()
        self._fig, self._ax, self._render_dpi = earlier
        # Text means the matplotlib backend. The others draw captions in the image.
        picture = _picture_array(fig) if ax.texts else np.asarray(ax.images[0].get_array())
        plt.close(fig)
        return picture

    def _get_template(self) -> Template:
        if self._template is None:
            assert self._template_ref is not None  # set by __init__ when _template is None
            self._template = _resolve_template(self._template_ref)
        return self._template._with_room_for(self._lines, self._per_line_overrides)

    def _invalidate(self) -> None:
        """Drop the cached render so the next show()/save() reflects edits."""
        self._fig = None
        self._ax = None

    def top(self, text: str) -> Meme:
        """Set the top text line (index 0).

        Parameters
        ----------
        text : str
            The text to place at the top of the meme.

        Returns
        -------
        Meme
            Self, for method chaining.
        """
        if len(self._lines) == 0:
            self._lines.append(text)
        else:
            self._lines[0] = text
        self._invalidate()
        return self

    def bottom(self, text: str) -> Meme:
        """Set the bottom text line (index 1).

        Parameters
        ----------
        text : str
            The text to place at the bottom of the meme.

        Returns
        -------
        Meme
            Self, for method chaining.
        """
        while len(self._lines) < 2:
            self._lines.append("")
        self._lines[1] = text
        self._invalidate()
        return self

    def text(self, index: int, text: str) -> Meme:
        """Set text at a specific line index.

        Parameters
        ----------
        index : int
            Zero-based line index.
        text : str
            The text to place at the given position.

        Returns
        -------
        Meme
            Self, for method chaining.

        Raises
        ------
        ValueError
            If *index* is negative.
        """
        if index < 0:
            raise ValueError(f"index must be >= 0, got {index}")
        while len(self._lines) <= index:
            self._lines.append("")
        self._lines[index] = text
        self._invalidate()
        return self

    def line(
        self,
        index: int,
        text: str,
        *,
        fontsize: float | None = None,
        color: str | None = None,
        font: str | None = None,
        position: TextPosition | None = None,
        outline_color: str | None = None,
        outline_width: float | None = None,
        style: str | None = None,
    ) -> Meme:
        """Set text and per-line styling overrides for a single slot.

        Passing any styling override forces the Pillow backend on render
        (memegen has no per-line equivalent).

        Parameters
        ----------
        index : int
            Zero-based line index.
        text : str
            The text to place at the given slot.
        fontsize : float, optional
            Override font size for this slot.
        color : str, optional
            Override fill color for this slot.
        font : str, optional
            Override font family for this slot.
        position : TextPosition, optional
            Override the text-box position metadata for this slot.
        outline_color : str, optional
            Override the outline color for this slot (e.g. a white outline
            for a caption over a dark region).
        outline_width : float, optional
            Override the outline width for this slot.
        style : str, optional
            Override the text transform for this slot -- ``"upper"``,
            ``"lower"``, or ``"none"``.

        Returns
        -------
        Meme
            Self, for method chaining.

        Raises
        ------
        ValueError
            If *index* is negative.
        """
        self.text(index, text)
        override: dict[str, object] = {}
        if fontsize is not None:
            override["fontsize"] = fontsize
        if color is not None:
            override["color"] = color
        if font is not None:
            override["font"] = font
        if position is not None:
            override["position"] = position
        if outline_color is not None:
            override["outline_color"] = outline_color
        if outline_width is not None:
            override["outline_width"] = outline_width
        if style is not None:
            override["style"] = style
        if override:
            self._per_line_overrides[index] = override
        else:
            self._per_line_overrides.pop(index, None)
        self._invalidate()
        return self

    def with_backend(self, backend: str) -> Meme:
        """Set the rendering backend.

        Parameters
        ----------
        backend : str
            One of ``"auto"``, ``"memegen"``, ``"pillow"``, ``"matplotlib"``.

        Returns
        -------
        Meme
            Self, for method chaining.
        """
        self._backend = backend
        self._invalidate()
        return self

    def with_alt_text(self, text: str | None) -> Meme:
        """Set (or, with ``None``, reset to the generated default) the alt text.

        Parameters
        ----------
        text : str or None
            Description of the meme for screen-reader users.

        Returns
        -------
        Meme
            Self, for method chaining.
        """
        self._alt_text = text
        if self._ax is not None:
            set_alt_text(self._ax, self.alt_text)
        return self

    @property
    def alt_text(self) -> str:
        """The alt text for this meme: explicit, or generated from its captions.

        Generating the default resolves the template (which may require a
        network request for memegen IDs).

        Returns
        -------
        str
            The description that :meth:`render` attaches and :meth:`save`
            embeds.
        """
        if self._alt_text is not None:
            return self._alt_text
        layout = self._layout if self._layout is not None else config["layout"]
        return default_meme_alt_text(self._get_template(), self._lines, layout)

    def render(
        self,
        ax: Axes | None = None,
        figsize: tuple[float, float] | None = None,
        dpi: int | None = None,
    ) -> tuple[Figure, Axes]:
        """Render the meme and return the Figure and Axes.

        Parameters
        ----------
        ax : Axes or None, optional
            Existing axes to render onto.
        figsize : tuple of (float, float) or None, optional
            Figure size in inches ``(width, height)``.
        dpi : int or None, optional
            Dots per inch.

        Returns
        -------
        tuple of (Figure, Axes)
            The rendered matplotlib Figure and Axes.
        """
        template = self._get_template()
        # Mirror meme(): memegen can't honor an explicit fontsize or a
        # custom outline, so any of them forces Pillow under "auto".
        force_pillow = bool(
            self._per_line_overrides
            or self._fontsize is not None
            or self._outline_color is not None
            or self._outline_width is not None
        )
        backend_val = self._backend if self._backend is not None else config["backend"]
        fig, ax_out = render_meme(
            template,
            self._lines,
            ax=ax,
            figsize=figsize,
            dpi=dpi,
            font=self._font,
            color=self._color,
            outline_color=self._outline_color,
            outline_width=self._outline_width,
            fontsize=self._fontsize,
            style=self._style,
            cache=default_cache(),
            backend=backend_val,
            extension=self._extension,
            width=self._width,
            height=self._height,
            layout=self._layout,
            background=self._background,
            overlays=self._overlays,
            template_style=self._template_style,
            force_pillow=force_pillow,
            per_line_overrides=self._per_line_overrides or None,
        )
        set_alt_text(ax_out, self.alt_text)
        self._fig = fig
        self._ax = ax_out
        self._render_dpi = dpi
        return fig, ax_out

    def show(self) -> None:
        """Render and display the meme.

        Calls :meth:`render` if the meme has not been rendered yet, or if
        its figure has been closed, then displays the figure with
        ``matplotlib.pyplot.show()``.
        """
        if not any(m.canvas.figure is self._fig for m in Gcf.get_all_fig_managers()):
            self.render(dpi=self._render_dpi)
        plt.show()

    def save(self, path: SaveTarget, dpi: int | None = None, **kwargs: Any) -> None:
        """Render and save the meme to a file.

        Parameters
        ----------
        path : str, Path, or file object
            Output file path (e.g., ``"meme.png"``), or an open file such as
            ``io.BytesIO()``, which gets a PNG unless you pass ``format=``.
        dpi : int or None, optional
            Dots per inch for the saved image. Defaults to the ``dpi`` given
            to :meth:`render`, then to ``config["dpi"]``.
        **kwargs
            Additional keyword arguments passed to
            :meth:`matplotlib.figure.Figure.savefig`, overriding our
            defaults (``bbox_inches="tight", pad_inches=0``). The alt text is
            embedded as PNG/SVG ``Description`` (PDF ``Subject``) metadata;
            entries in a ``metadata`` kwarg take precedence.
        """
        check_not_a_source(path, self._get_template())
        if self._fig is None:
            self.render(dpi=dpi)
            self._render_dpi = None  # this dpi is for one file only
        assert self._fig is not None  # render() always assigns self._fig
        if dpi is None:
            dpi = self._render_dpi if self._render_dpi is not None else config["dpi"]
        # The file shows the whole figure, which may hold other memes.
        save_figure(self._fig, path, get_alt_text(self._fig), dpi=dpi, **kwargs)
