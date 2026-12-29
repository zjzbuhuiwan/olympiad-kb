"""Prepare one question image locally. Only for the exact user-supplied scan."""
import argparse
import hashlib
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from olympiad_kb import titu


def check(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1024*1024), b''):
            h.update(block)
    if h.hexdigest() != titu.read('book.json')['sha256']:
        raise ValueError('扫描本指纹不符，未裁切。请按纸页与书内编号人工查找。')


def render(doc, row):
    import fitz
    from PIL import Image
    pieces = []
    for clip in titu.paper(row)['clips']:
        page = doc[clip['pdf_page'] - 1]
        rect = page.rect
        region = fitz.Rect(0, rect.height*clip['top']/10000,
                           rect.width, rect.height*clip['bottom']/10000)
        pix = page.get_pixmap(matrix=fitz.Matrix(2.6, 2.6), colorspace=fitz.csGRAY, clip=region)
        pieces.append(Image.frombytes('L', (pix.width, pix.height), pix.samples))
    strip = Image.new('L', (max(p.width for p in pieces),
                            sum(p.height+12 for p in pieces)+12), 255)
    pos = 12
    for piece in pieces:
        strip.paste(piece, (0, pos))
        pos += piece.height+12
    return strip


def main():
    p = argparse.ArgumentParser(description='从指定扫描本裁取单题题面，需 PyMuPDF 和 Pillow')
    p.add_argument('scan', type=Path)
    p.add_argument('code')
    p.add_argument('output', type=Path)
    args = p.parse_args()
    try:
        row = titu.get(args.code)
        if args.output.suffix.lower() != '.png':
            p.error('输出请用 .png')
        check(args.scan)
        import fitz
        with fitz.open(args.scan) as doc:
            strip = render(doc, row)
        with args.output.open('xb') as f:
            strip.save(f, 'PNG')
    except ImportError:
        p.error('请为取图环境安装 PyMuPDF 和 Pillow')
    except (OSError, ValueError) as e:
        p.error(str(e))


if __name__ == '__main__':
    main()
