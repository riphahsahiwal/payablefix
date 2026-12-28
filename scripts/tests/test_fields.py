import pytest
from PIL import Image, ImageDraw


@pytest.mark.parametrize(
    "value,expected",
    [("۳٬۲۱۰٫۵۰", "3210.50"), ("۱۲۳٫۴۵", "123.45"), ("۹۸۶٫۷۰", "986.70")],
)
def test_pixel_reader(value, expected):
    import field_review as fr

    image = fr.fixture(value)
    assert fr.read_field(image)["candidate"] == expected
    assert fr.read_field(image)["manual_review"] is True


def test_irregular_and_uncertain():
    import field_review as fr

    page = Image.new("L", (210, 80), 255)
    ImageDraw.Draw(page).line(
        [(7, 41), (39, 10), (32, 67), (95, 21), (88, 56), (161, 17)], fill=0, width=3
    )
    for source in (
        page,
        fr.fixture("۳٫۱٫۰۰"),
        fr.fixture("۱۲٬۳۴٫۰۰"),
        Image.new("L", (90, 45), 255),
    ):
        result = fr.read_field(source)
        assert result["candidate"] is None and result["manual_review"]
    assert fr.read_field(page)["irregular_ink"]


def test_labelled_scan_crop():
    import field_review as fr

    scan = fr.fixture("۳٬۲۱۰٫۵۰", with_label=True)
    assert fr.read_field(scan.crop((520, 140, 680, 225)))["candidate"] == "3210.50"
    assert fr.read_field(scan)["candidate"] is None


def test_seeded_images():
    import field_review as fr

    result = fr.evaluate()
    assert result["wrong"] == 0 and result["exact"] >= 108 and result["cases"] == 120


def test_file_boundary(tmp_path):
    import field_review as fr

    path = tmp_path / "field.png"
    fr.fixture("۳٬۲۱۰٫۵۰", with_label=True).crop((520, 140, 680, 225)).save(path)
    assert fr.read_png(path)["candidate"] == "3210.50"
    for image in [Image.new("RGBA", (100, 100)), Image.new("L", (1601, 50))]:
        image.save(path)
        with pytest.raises(ValueError):
            fr.read_png(path)


@pytest.mark.parametrize("scale", [1.5, 2, 2.5])
def test_full_page_locates_printed_label_and_rejects_repeated_totals(scale):
    import field_review as fr

    original = fr.fixture("۳٬۲۱۰٫۵۰", scale, True)
    page = Image.new("L", (original.width + 140, original.height * 2), 255)
    page.paste(original, (40, 10))
    ImageDraw.Draw(page).text((15, 20), "Synthetic invoice 1024", fill=0)
    assert fr.read_page(page)["candidate"] == "3210.50"
    assert (
        fr.read_page(page.transpose(Image.Transpose.ROTATE_180))["candidate"]
        == "3210.50"
    )
    page.paste(original, (0, original.height))
    assert fr.read_page(page)["candidate"] is None


def test_unlabelled_and_scribbled_totals_are_not_inferred():
    import field_review as fr

    assert fr.read_page(fr.fixture("۱۲۳٫۴۵"))["candidate"] is None
    page = fr.fixture("۳٬۲۱۰٫۵۰", with_label=True)
    ImageDraw.Draw(page).line(
        [(525, 162), (580, 195), (637, 162), (655, 200)], fill=0, width=5
    )
    result = fr.read_page(page)
    assert result["candidate"] is None and result["manual_review"]
