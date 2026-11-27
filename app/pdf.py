from pypdf import PdfReader
from pypdf.generic import IndirectObject


def _deduplicate_font_files(page):
    """Normalize duplicate references in memory; never rewrite the uploaded PDF."""
    resources = page.get('/Resources')
    if resources is None:
        return
    fonts = resources.get_object().get('/Font')
    if fonts is None:
        return
    for ref in fonts.get_object().values():
        font = ref.get_object()
        for item in [font, *(f.get_object() for f in font.get('/DescendantFonts', []))]:
            descriptor = item.get('/FontDescriptor')
            if descriptor is None:
                continue
            descriptor = descriptor.get_object()
            keys = [k for k in ('/FontFile', '/FontFile2', '/FontFile3') if k in descriptor]
            if len(keys) < 2:
                continue
            first = descriptor.raw_get(keys[0])
            if not isinstance(first, IndirectObject) or any(
                descriptor.raw_get(k) != first for k in keys[1:]
            ):
                continue
            preferred = {'/Type1': '/FontFile', '/TrueType': '/FontFile2',
                         '/CIDFontType2': '/FontFile2', '/CIDFontType0': '/FontFile3'}
            keep = preferred.get(item.get('/Subtype'))
            if keep not in keys:
                continue
            for key in keys:
                if key != keep:
                    del descriptor[key]


def parse_pdf(path):
    reader = PdfReader(path)
    if reader.is_encrypted:
        raise ValueError('请上传无需密码的文本PDF')
    if len(reader.pages) > 20:
        raise ValueError('每份PDF最多20页')
    for page in reader.pages:
        _deduplicate_font_files(page)
    pages = [{'page': i + 1, 'text': page.extract_text() or ''} for i, page in enumerate(reader.pages)]
    text = ''.join(p['text'] for p in pages)
    if not text.strip():
        raise ValueError('仅支持可提取文字的PDF，暂不支持扫描件')
    if len(text) > 40000:
        raise ValueError('PDF正文超过40000字符')
    return pages
