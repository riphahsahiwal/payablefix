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


@pytest.mark.parametrize("scale", [1.5, 2, 2.5])
def test_faint_english_and_urdu_pages_and_conflict(scale):
    import field_review as fr

    for english in (False, True):
        page = fr.fixture(
            "3,210.50" if english else "۳٬۲۱۰٫۵۰", scale, True, english=english
        )
        faded = page.point(lambda pixel: 120 + pixel * 0.43)
        for trial in (faded, faded.transpose(Image.Transpose.ROTATE_180)):
            result = fr.read_page(trial)
            assert result["candidate"] == "3210.50" and result["manual_review"]
    other = fr.fixture("۳٬۲۱۰٫۵۰", scale, True)
    both = Image.new("L", (page.width, page.height * 2), 255)
    both.paste(page)
    both.paste(other, (0, page.height))
    assert fr.read_page(both)["candidate"] is None


@pytest.mark.parametrize("english", [False, True])
def test_accelerated_glyphs_preserve_every_pixel(english):
    import field_review as fr

    page = fr.fixture("9,801.54" if english else "۹٬۸۰۱٫۵۴", english=english)
    expected = [(g.size, g.tobytes()) for g in fr.glyphs(page, fast=False)]
    assert expected == [(g.size, g.tobytes()) for g in fr.glyphs(page, fast=True)]


def test_full_page_degradation_matrix():
    import field_review as fr
    from PIL import ImageFilter

    for english in (False, True):
        for scale in (1.5, 2, 2.5):
            for raw in ("3,210.50", "5,431.68", "9,876.42", "1,999.99", "7,834.05"):
                value = (
                    raw
                    if english
                    else raw.translate(str.maketrans("0123456789.,", fr.DIGITS))
                )
                image = fr.fixture(value, scale, True, english=english)
                for trial in (
                    image,
                    image.point(lambda x: 120 + 0.43 * x),
                    image.filter(ImageFilter.GaussianBlur(0.55)),
                    image.transpose(Image.Transpose.ROTATE_180),
                ):
                    result = fr.read_page(trial)
                    assert result["manual_review"] and result[
                        "candidate"
                    ] == raw.replace(",", "")


@pytest.mark.parametrize("english", [False, True])
@pytest.mark.parametrize("angle", [0, 90, 180, 270])
def test_trace_original_pixel_bounds_and_rotation(tmp_path, english, angle):
    from hashlib import sha256

    import field_review as fr

    image = fr.fixture("3,210.50" if english else "۳٬۲۱۰٫۵۰", 2, True, english=english)
    image = image.rotate(angle, expand=True)
    path = tmp_path / "fixture.png"
    image.save(path)
    result = fr.trace_png(path)
    assert result["source_sha256"] == sha256(path.read_bytes()).hexdigest()
    assert (
        result["manual_review"]
        and result["candidate"] == "3210.50"
        and result["page"] == 1
    )
    left, top, right, bottom = result["pixels"]
    assert 0 <= left < right <= image.width and 0 <= top < bottom <= image.height
    amount = image.crop(result["pixels"]).rotate(result["rotate_ccw"], expand=True)
    assert fr.read_field(amount, english=english)["candidate"] == "3210.50"
    assert result["rotate_ccw"] == (360 - angle) % 360
    assert result["parser"] and result["status"] == "hold"
    edit = {
        "source_sha256": result["source_sha256"],
        "pixels": result["pixels"],
        "parser": result["parser"],
        "reviewer": "R2",
        "reason": "transcription",
        "amount": "3120.50",
    }
    voted = fr.trace_png(path, edit)
    assert (
        voted["candidate"] == "3210.50"
        and voted["correction"] == edit
        and voted["status"] == "review"
    )
    assert voted["manual_review"] and voted["snapshot"] != result["snapshot"]
    for change in (
        {"source_sha256": "0" * 64},
        {"pixels": [0, 0, 1, 1]},
        {"reviewer": "me@example.com"},
        {"reason": "comment"},
        {"parser": "other"},
        {"amount": "NaN"},
        {"amount": "1.009"},
        {"pixels": [False, top, right, bottom]},
    ):
        with pytest.raises(ValueError):
            fr.trace_png(path, edit | change)


def test_no_guess_for_mixed_orientations(tmp_path):
    import field_review as fr

    page = fr.fixture("۳٬۲۱۰٫۵۰", 2, True)
    mixed = Image.new("L", (1600, 1600), 255)
    mixed.paste(page, (0, 0))
    mixed.paste(page.rotate(90, expand=True), (960, 550))
    path = tmp_path / "mixed.png"
    mixed.save(path)
    result = fr.trace_png(path)
    assert (
        result["candidate"] is None
        and result["pixels"] is None
        and result["status"] == "hold"
    )
    with pytest.raises(ValueError):
        fr.trace_png(path, {})


def test_synthetic_packets_reject_duplicate_and_nonfinite_json(tmp_path):
    from shadow_lab import load_packet

    path = tmp_path / "input.json"
    for payload in (
        '{"items":[{"qty":"2","qty":"3"}]}',
        '{"qty":NaN}',
        '{"qty":Infinity}',
        "[1]",
    ):
        path.write_text(payload)
        with pytest.raises(ValueError):
            load_packet(path)
    path.write_text('{"items":[{"qty":"3"}]}', encoding="utf-8-sig")
    assert load_packet(path) == {"items": [{"qty": "3"}]}


@pytest.mark.parametrize("family", ["sans-serif", "monospace"])
@pytest.mark.parametrize("scale", [1.5, 2, 2.5])
def test_other_printed_fonts_in_context(family, scale):
    import field_review as fr
    import pymupdf

    def scan(amount):
        with pymupdf.open() as doc:
            page = doc.new_page(width=440, height=260)
            page.insert_htmlbox(
                pymupdf.Rect(22, 74, 412, 222),
                f'<div style="font-family:{family};font-size:24pt">Total: {amount}</div>',
            )
            pix = page.get_pixmap(
                matrix=pymupdf.Matrix(scale, scale), colorspace=pymupdf.csGRAY
            )
            return Image.frombytes("L", (pix.width, pix.height), pix.samples)

    page = scan("9,807.64")
    for angle in (0, 90, 180, 270):
        result = fr.read_page(page.rotate(angle, expand=True))
        assert result["manual_review"] and result["candidate"] == "9807.64"
        assert result["rotate_ccw"] == -angle % 360
    for bad in ("-9,807.64", "9,807.64-", "9.80.64", "9,80.64", "9,807.64 DR"):
        assert fr.read_page(scan(bad))["candidate"] is None


@pytest.mark.parametrize(
    "family,scale,amount",
    [
        ("serif", 1.5, "569.02"),
        ("sans-serif", 1.5, "3,210.50"),
        ("monospace", 2.5, "569.02"),
    ],
)
def test_small_decimal_marks_and_short_label_rows(family, scale, amount):
    import field_review as fr
    from PIL import ImageFilter

    page = fr.fixture(amount, scale, True, english=True, family=family)
    for img in (page, page.filter(ImageFilter.GaussianBlur(0.45))):
        result = fr.read_page(img)
        assert (
            result["candidate"] == amount.replace(",", "") and result["manual_review"]
        )


def test_multifont_page_matrix():
    """Exercise the same blurred, faded and noisy layouts in every orientation."""
    import random
    from collections import Counter

    import field_review as fr
    from PIL import ImageChops, ImageFilter

    counts = Counter()
    rng = random.Random(412)
    for family, english in (
        ("serif", True),
        ("sans-serif", True),
        ("monospace", True),
        ("serif", False),
    ):
        for scale in (1.5, 2, 2.5):
            for value in ("3,210.50", "9,807.64", "1,234.56", "569.02", "7,418.93"):
                text = (
                    value
                    if english
                    else value.translate(str.maketrans("0123456789.,", fr.DIGITS))
                )
                page = fr.fixture(text, scale, True, english=english, family=family)
                noise = Image.frombytes(
                    "L", page.size, rng.randbytes(page.width * page.height)
                ).point(lambda p: p // 16)
                for variant in (
                    page,
                    page.filter(ImageFilter.GaussianBlur(0.45)),
                    page.point(lambda p: 120 + p * 0.43),
                    ImageChops.subtract(page, noise),
                ):
                    for angle in (0, 90, 180, 270):
                        result = fr.read_page(variant.rotate(angle, expand=True))
                        assert result["manual_review"]
                        if result["candidate"] is not None:
                            assert result["candidate"] == value.replace(",", "")
                            assert result["rotate_ccw"] == -angle % 360
                            counts[family, english] += 1
    print("Synthetic calibrated page totals", sum(counts.values()), "exact out of 960")
    assert len(counts) == 4 and min(counts.values()) >= 228


@pytest.mark.parametrize("english", [True, False])
@pytest.mark.parametrize("angle", [0, 90, 180, 270])
def test_inset_invoice_rule_preserves_original_pixels(english, angle):
    import field_review as fr
    from PIL import ImageDraw

    page = fr.fixture(
        "3,210.50" if english else "۳٬۲۱۰٫۵۰", 2, True, english=english
    ).rotate(angle, expand=True)
    clean = fr.read_page(page)
    draw = ImageDraw.Draw(page)

    def add(border):
        draw.rectangle(
            (border, border, page.width - 1 - border, page.height - 1 - border),
            outline=0,
            width=2,
        )

    add(8)
    assert clean["candidate"] == "3210.50"
    assert fr.read_page(page) == clean
    add(18)
    assert fr.read_page(page)["candidate"] is None


def test_frame_does_not_remove_sign_or_second_label():
    import field_review as fr
    from PIL import ImageDraw

    for values in [("-123.00",), ("123.00", "124.00")]:
        page = Image.new("L", (930, 1100), 255)
        for n, value in enumerate(values):
            page.paste(fr.fixture(value, 2, True, english=True), (25, 20 + 520 * n))
        ImageDraw.Draw(page).rectangle((7, 7, 922, 1092), outline=0)
        assert fr.read_page(page)["candidate"] is None


@pytest.mark.parametrize("english", [True, False])
@pytest.mark.parametrize("angle", [0, 90, 180, 270])
def test_reversed_print_keeps_source_coordinates_and_conflicts(english, angle):
    import field_review as fr
    from PIL import ImageChops

    line = fr.fixture(
        "3210.50" if english else "۳۲۱۰٫۵۰", with_label=True, english=english
    )
    page = Image.new("L", (line.width + 60, line.height * 3), 255)
    page.paste(line, (20, 15))
    original = fr.read_page(page.rotate(angle, expand=True))
    negative = ImageChops.invert(page).point(lambda p: 25 + p * 0.69)
    found = fr.read_page(negative.rotate(angle, expand=True))
    assert found["candidate"] == "3210.50"
    assert found["pixels"] == original["pixels"] and found["manual_review"]
    page.paste(line, (20, line.height * 2))
    assert (
        fr.read_page(ImageChops.invert(page).rotate(angle, expand=True))["candidate"]
        is None
    )


def test_repeated_glyphs_are_scored_once_per_field(monkeypatch):
    import field_review as fr

    fr.alphabet(True, "serif")
    calls = []
    original = fr.feature

    def count(glyph):
        calls.append((glyph.size, glyph.tobytes()))
        return original(glyph)

    monkeypatch.setattr(fr, "feature", count)
    page = fr.fixture("111111.11", english=True)
    assert fr.read_field(page, english=True)["candidate"] == "111111.11"
    assert len(calls) == len(set(calls)) and calls
    before = len(calls)
    fr.read_field(page, english=True)
    assert len(calls) == 2 * before


@pytest.mark.parametrize("scale", [1.5, 2, 2.5])
def test_urdu_monospace_sign_grouping_and_polarity(scale):
    import field_review as fr
    from PIL import ImageOps

    for amount, expected in [
        ("3,210.50", "3210.50"),
        ("123.45", "123.45"),
        ("0.00", "0.00"),
        ("111.11", "111.11"),
        ("-123.00", None),
        ("12,34.00", None),
        ("123.450", None),
        ("123.00+", None),
    ]:
        text = amount.translate(str.maketrans("0123456789.,", fr.DIGITS))
        page = fr.fixture(text, scale, True, family="monospace")
        for source in (page, ImageOps.invert(page)):
            row = fr.read_page(source)
            assert row["manual_review"] and row["candidate"] == expected, (amount, row)


def test_switching_calibrated_fonts_does_not_evict_warm_templates():
    import field_review as fr

    pages = [
        fr.fixture(
            "123.45" if english else "۱۲۳٫۴۵", 2, True, english=english, family=family
        )
        for english, family in [
            (True, "serif"),
            (True, "sans-serif"),
            (True, "monospace"),
            (False, "serif"),
            (False, "monospace"),
        ]
    ]

    def scan():
        for page in pages:
            assert fr.read_page(page)["candidate"] == "123.45"
        return tuple(f.cache_info().misses for f in (fr.label_templates, fr.alphabet))

    warm = scan()
    assert scan() == warm


@pytest.mark.parametrize("label", ["Grand Total: ", "Amount Due: "])
@pytest.mark.parametrize("family", ["serif", "sans-serif", "monospace"])
def test_alternate_print_labels_do_not_confuse_subtotals_or_competing_amounts(
    label, family
):
    import field_review as fr
    import pymupdf
    from PIL import ImageOps

    def invoice(lines):
        with pymupdf.open() as doc:
            page = doc.new_page(width=520, height=310)
            for n, line in enumerate(lines):
                page.insert_htmlbox(
                    pymupdf.Rect(25, 30 + n * 80, 505, 100 + n * 80),
                    f'<div style="font-family:{family};font-size:24pt">{line}</div>',
                )
            pix = page.get_pixmap(
                matrix=pymupdf.Matrix(2, 2), colorspace=pymupdf.csGRAY
            )
            return Image.frombytes("L", (pix.width, pix.height), pix.samples)

    page = invoice(["Invoice 12345", "Subtotal: 99.99", label + "3,210.50"])
    for angle in (0, 90, 180, 270):
        found = fr.read_page(ImageOps.invert(page).rotate(angle, expand=True))
        assert found["candidate"] == "3210.50" and found["manual_review"]
        assert found["rotate_ccw"] == (-angle) % 360
    assert fr.read_page(invoice([label + "123.00"]))["candidate"] == "123.00"
    for lines in [
        ["Subtotal: 99.99"],
        [label + "-123.00"],
        [label + "123.00", "Total: 123.00"],
        ["Grand Total: 456.00", "Amount Due: 123.00"],
    ]:
        assert fr.read_page(invoice(lines))["candidate"] is None, lines
