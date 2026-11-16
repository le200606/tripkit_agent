from pypdf import PdfReader


def parse_pdf(path):
    reader = PdfReader(path)
    if reader.is_encrypted:
        raise ValueError('请上传无需密码的文本PDF')
    if len(reader.pages) > 20:
        raise ValueError('每份PDF最多20页')
    pages = [{'page': i + 1, 'text': page.extract_text() or ''} for i, page in enumerate(reader.pages)]
    text = ''.join(p['text'] for p in pages)
    if not text.strip():
        raise ValueError('仅支持可提取文字的PDF，暂不支持扫描件')
    if len(text) > 40000:
        raise ValueError('PDF正文超过40000字符')
    return pages
