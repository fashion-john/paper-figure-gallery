import argparse
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw


def load_preview(path):
    with Image.open(path) as source:
        rgba = source.convert("RGBA")
    background = Image.new("RGBA", rgba.size, "white")
    background.alpha_composite(rgba)
    return background.convert("RGB")


def compare(reference, redraw, output, crop=None):
    if output.resolve() in (reference.resolve(), redraw.resolve()):
        raise ValueError("Choose a separate output file for the comparison sheet.")
    original = load_preview(reference)
    rendered = load_preview(redraw)
    expected_height = round(rendered.width * original.height / original.width)
    if abs(rendered.height - expected_height) > 1:
        raise ValueError(
            f"The redraw is {rendered.width} × {rendered.height} px. "
            f"At that width its height should be {expected_height} px."
        )
    rendered = rendered.resize(original.size, Image.Resampling.LANCZOS)
    if crop:
        left, top, right, bottom = crop
        if not (0 <= left < right <= original.width and 0 <= top < bottom <= original.height):
            raise ValueError("The crop must be a nonempty box within the reference image.")
        original = original.crop(crop)
        rendered = rendered.crop(crop)

    difference = ImageChops.difference(original, rendered).point(lambda value: min(255, 4 * value))
    heading = 26
    row_height = original.height + heading
    sheet = Image.new("RGB", (original.width, 3 * row_height), "#e7ede9")
    draw = ImageDraw.Draw(sheet)
    labels = ("Reference", "Redraw", "RGB difference (4x)")
    for index, (panel, label) in enumerate(zip((original, rendered, difference), labels)):
        row = index * row_height
        draw.text((6, row + 6), label, fill="#182a29")
        sheet.paste(panel, (0, row + heading))
    sheet.save(output)
    return original.size


def main():
    parser = argparse.ArgumentParser(description="Compare a rendered redraw with its reference at the same pixel scale.")
    parser.add_argument("reference", type=Path)
    parser.add_argument("redraw", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--crop", nargs=4, type=int, metavar=("LEFT", "TOP", "RIGHT", "BOTTOM"),
                        help="inspect a region in the reference's pixel coordinates")
    args = parser.parse_args()
    try:
        width, height = compare(args.reference, args.redraw, args.output, args.crop)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(f"Compared {width} × {height} aligned pixels. Saved {args.output}.")


if __name__ == "__main__":
    main()
