# """
# Markdown 转 PDF 工具
#
# 负责把 Markdown 文本解析成 ReportLab 文档元素，再生成 PDF
# 该方案不依赖 Microsoft Word、浏览器或系统级 PDF 工具，可在 macOS、Windows 和 Linux 上运行
# """
#
# import html
# import logging
# import re
# from pathlib import Path
#
# try:
#     from reportlab.lib import colors
#     from reportlab.lib.enums import TA_CENTER, TA_LEFT
#     from reportlab.lib.pagesizes import A4
#     from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
#     from reportlab.lib.units import cm
#     from reportlab.pdfbase import pdfmetrics
#     from reportlab.pdfbase.cidfonts import UnicodeCIDFont
#     from reportlab.platypus import (
#         Paragraph,
#         Preformatted,
#         SimpleDocTemplate,
#         Spacer,
#         Table,
#         TableStyle,
#     )
# except ImportError:
#     colors = None
#     SimpleDocTemplate = None
#     A4 = None
#     ParagraphStyle = None
#     cm = None
#     pdfmetrics = None
#     UnicodeCIDFont = None
#     Paragraph = None
#     Preformatted = None
#     Spacer = None
#     TableStyle = None
#     Table = None
#
# logger = logging.getLogger(__name__)
#
#
# def convert_md_to_pdf(md_abs_path: Path, pdf_abs_path: Path) -> str:
#     """
#     将 Markdown 文件转换为 PDF
#     """
#     if SimpleDocTemplate is None:
#         return "缺少依赖库，请安装 reportlab"
#
#
#     try:
#         with open(md_abs_path, "r", encoding="utf-8") as f:
#             md_content = f.read()
#
#         pdf_abs_path.parent.mkdir(parents=True, exist_ok=True)
#
#         _register_fonts()
#
#         doc = SimpleDocTemplate(
#             str(pdf_abs_path),
#             pagesize=A4,
#             rightMargin=2 * cm,
#             leftMargin=2 * cm,
#             topMargin=2 * cm,
#             bottomMargin=2 * cm,
#             title=md_abs_path.stem
#         )
#         # 1. 获取样式
#         styles = _build_styles()
#         # 2. 解析 Markdown 生成 Story
#         story = _markdown_to_story(md_content, styles)
#         # 3. 生成 PDF
#         doc.build(story)
#
#         if pdf_abs_path.exists():
#             return f"成功将 Markdown 转换为 PDF: {pdf_abs_path}"
#         return f"转换完成，但未生成文件：{pdf_abs_path}"
#     except Exception as e:
#         logger.exception("Markdown 转 PDF 失败")
#         return f"Markdown 转 PDF 失败: {str(e)}"
#
#
# def _register_fonts() -> None:
#     """注册中文 CID 字体，优先保证中文内容能正常显示"""
#     pdfmetrics.registerFont(UnicodeCIDFont("STSong-Light"))
#
#
# def _build_styles() -> dict[str, ParagraphStyle]:
#     """
#     【新增】构建 PDF 文档的全局样式字典
#     """
#     styles = getSampleStyleSheet()
#     font_name = "STSong-Light"
#
#     # 1. 正文样式 (支持中文换行)
#     styles['Normal'].fontName = font_name
#     styles['Normal'].fontSize = 10.5
#     styles['Normal'].leading = 16  # 行距
#     styles['Normal'].wordWrap = 'CJK'  # 开启中文换行模式
#
#     # 2. 标题样式微调
#     for i in range(1, 7):
#         heading_name = f'Heading{i}'
#         if heading_name in styles:
#             styles[heading_name].fontName = font_name
#             styles[heading_name].alignment = TA_LEFT
#             styles[heading_name].spaceBefore = 12
#             styles[heading_name].spaceAfter = 6
#
#     # 3. 代码块样式
#     styles.add(ParagraphStyle(
#         name='CodeBlock',
#         fontName='Courier',  # 代码使用等宽字体
#         fontSize=9,
#         leading=12,
#         leftIndent=10,
#         rightIndent=10,
#         spaceBefore=10,
#         spaceAfter=10,
#         backColor=colors.whitesmoke  # 浅灰背景
#     ))
#
#     return styles
#
#
# def _markdown_to_story(md_content: str, styles: dict[str, ParagraphStyle]) -> list:
#     """
#     把 Markdown 文本解析成 ReportLab story 元素
#     """
#     story = []
#     lines = md_content.splitlines()
#
#     # 解析状态机变量
#     in_code_block = False
#     code_buffer = []
#     table_buffer = []
#
#     # 辅助函数：刷新代码块缓冲
#     def flush_code():
#         if code_buffer:
#             code_text = "\n".join(code_buffer)
#             story.append(Preformatted(code_text, styles['CodeBlock']))
#             code_buffer.clear()
#
#     # 辅助函数：刷新表格缓冲
#     def flush_table():
#         if not table_buffer:
#             return
#
#         rows = []
#         for line in table_buffer:
#             # 去除首尾的 '|' 并按 '|' 分割单元格
#             cells = [c.strip() for c in line.strip().strip('|').split('|')]
#
#             # 忽略 Markdown 表格的对齐控制行 (如 |---|---|)
#             if all(set(c) <= set('-: ') for c in cells):
#                 continue
#
#             # 单元格内容需要用 Paragraph 包裹，才能自动换行
#             row_data = [Paragraph(_format_inline(c), styles['Normal']) for c in cells]
#             rows.append(row_data)
#
#         if rows:
#             t = Table(rows)
#             # 设置表格边框、背景色等样式
#             t.setStyle(TableStyle([
#                 ('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),  # 表头背景
#                 ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
#                 ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
#                 ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
#                 ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),  # 边框线
#                 ('TOPPADDING', (0, 0), (-1, -1), 6),
#                 ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
#             ]))
#             story.append(t)
#             story.append(Spacer(1, 10))
#         table_buffer.clear()
#
#     # 逐行解析
#     for line in lines:
#         # 1. 处理代码块
#         if line.strip().startswith("```"):
#             if in_code_block:
#                 flush_code()
#                 in_code_block = False
#             else:
#                 in_code_block = True
#             continue
#
#         if in_code_block:
#             code_buffer.append(line)
#             continue
#
#         # 2. 处理表格
#         if line.strip().startswith("|") and line.strip().endswith("|"):
#             table_buffer.append(line)
#             continue
#         else:
#             flush_table()  # 遇到非表格行，触发表格渲染
#
#         # 3. 处理标题
#         heading_match = re.match(r'^(#{1,6})\s+(.*)', line)
#         if heading_match:
#             level = len(heading_match.group(1))
#             title_text = heading_match.group(2)
#             style = styles[f'Heading{level}']
#             story.append(Paragraph(_format_inline(title_text), style))
#             continue
#
#         # 4. 处理空行
#         if not line.strip():
#             story.append(Spacer(1, 5))
#             continue
#
#         # 5. 处理无序列表
#         if line.strip().startswith(("- ", "* ")):
#             line = "• " + line.strip()[2:]
#
#         # 6. 处理普通段落
#         story.append(Paragraph(_format_inline(line), styles['Normal']))
#         story.append(Spacer(1, 4))
#
#     # 循环结束，清理残留缓冲
#     flush_code()
#     flush_table()
#
#     return story
#
#
# def _format_inline(text: str) -> str:
#     """
#     处理行内加粗、代码等简单 Markdown 样式，并做 HTML 转义
#     """
#     # 1. 必须先进行 HTML 转义，防止用户输入的 < > 破坏 ReportLab 的 XML 解析
#     text = html.escape(text)
#
#     # 2. 处理行内代码 `code` -> 变更为 Courier 字体并标红
#     text = re.sub(r'`([^`]+)`', r'<font name="Courier" color="#c0392b">\1</font>', text)
#
#     # 3. 处理加粗 **text**
#     text = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', text)
#
#     # 4. 处理斜体 *text* (可选)
#     text = re.sub(r'\*(.*?)\*', r'<i>\1</i>', text)
#
#     return text


"""
Markdown 转 PDF 工具

负责把 Markdown 文本解析成 ReportLab 文档元素，再生成 PDF
该方案不依赖 Microsoft Word、浏览器或系统级 PDF 工具，可在 macOS、Windows 和 Linux 上运行
"""

import html
import logging
import re
from pathlib import Path

try:
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import cm
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.cidfonts import UnicodeCIDFont
    from reportlab.platypus import (
        Paragraph,
        Preformatted,
        SimpleDocTemplate,
        Spacer,
        Table,
        TableStyle,
    )
except ImportError:
    colors = None
    A4 = None
    ParagraphStyle = None
    cm = None
    pdfmetrics = None
    UnicodeCIDFont = None
    Paragraph = None
    Preformatted = None
    SimpleDocTemplate = None
    Spacer = None
    Table = None
    TableStyle = None


def convert_md_to_pdf(md_abs_path: Path, pdf_abs_path: Path) -> str:
    """
    将 Markdown 文件转换为 PDF

    :param md_abs_path: Markdown 文件绝对路径
    :param pdf_abs_path: 输出 PDF 文件绝对路径
    :return: 转换结果说明
    """
    if SimpleDocTemplate is None:
        return "缺少依赖库，请安装 reportlab"

    try:
        with open(md_abs_path, "r", encoding="utf-8") as f:
            md_content = f.read()

        pdf_abs_path.parent.mkdir(parents=True, exist_ok=True)
        _register_fonts()

        doc = SimpleDocTemplate(
            str(pdf_abs_path),
            pagesize=A4,
            leftMargin=2 * cm,
            rightMargin=2 * cm,
            topMargin=2 * cm,
            bottomMargin=2 * cm,
            title=md_abs_path.stem,
        )
        styles = _build_styles()
        story = _markdown_to_story(md_content, styles)
        doc.build(story)

        if pdf_abs_path.exists():
            return f"成功转换: {pdf_abs_path}"
        return f"转换完成但未生成文件: {pdf_abs_path}"

    except Exception as e:
        logging.error(f"Markdown 转 PDF 失败: {e}", exc_info=True)
        return f"转换失败: {str(e)}"


def _register_fonts() -> None:
    """
    注册内置中文 CID 字体，保证中文内容在 PDF 中可见
    """
    try:
        pdfmetrics.registerFont(UnicodeCIDFont("STSong-Light"))
    except Exception:
        pass


def _build_styles() -> dict[str, ParagraphStyle]:
    """
    构建 PDF 文档样式
    """
    base_font = "STSong-Light"
    code_font = "Courier"

    return {
        "body": ParagraphStyle(
            "Body",
            fontName=base_font,
            fontSize=11,
            leading=17,
            spaceAfter=8,
        ),
        "h1": ParagraphStyle(
            "Heading1",
            fontName=base_font,
            fontSize=22,
            leading=28,
            spaceAfter=14,
        ),
        "h2": ParagraphStyle(
            "Heading2",
            fontName=base_font,
            fontSize=17,
            leading=23,
            spaceBefore=8,
            spaceAfter=10,
        ),
        "h3": ParagraphStyle(
            "Heading3",
            fontName=base_font,
            fontSize=14,
            leading=20,
            spaceBefore=6,
            spaceAfter=8,
        ),
        "code": ParagraphStyle(
            "Code",
            fontName=code_font,
            fontSize=9,
            leading=12,
            leftIndent=8,
            rightIndent=8,
            spaceBefore=6,
            spaceAfter=8,
        ),
    }


def _markdown_to_story(
    md_content: str,
    styles: dict[str, ParagraphStyle],
) -> list:
    """
    将常见 Markdown 结构转换为 ReportLab story
    """
    story = []
    lines = md_content.splitlines()
    index = 0
    paragraph_lines: list[str] = []

    def flush_paragraph() -> None:
        if paragraph_lines:
            text = " ".join(line.strip() for line in paragraph_lines)
            story.append(Paragraph(_format_inline(text), styles["body"]))
            paragraph_lines.clear()

    while index < len(lines):
        line = lines[index]
        stripped = line.strip()

        if not stripped:
            flush_paragraph()
            story.append(Spacer(1, 6))
            index += 1
            continue

        if stripped.startswith("```"):
            flush_paragraph()
            code_lines = []
            index += 1
            while index < len(lines) and not lines[index].strip().startswith("```"):
                code_lines.append(lines[index])
                index += 1
            story.append(Preformatted("\n".join(code_lines), styles["code"]))
            index += 1
            continue

        if _is_table_start(lines, index):
            flush_paragraph()
            table_rows, index = _collect_table(lines, index)
            story.append(_build_table(table_rows, styles))
            story.append(Spacer(1, 8))
            continue

        heading = _parse_heading(stripped)
        if heading:
            flush_paragraph()
            level, text = heading
            style_name = "h1" if level == 1 else "h2" if level == 2 else "h3"
            story.append(Paragraph(_format_inline(text), styles[style_name]))
            index += 1
            continue

        bullet = _parse_bullet(stripped)
        if bullet:
            flush_paragraph()
            story.append(Paragraph(f"• {_format_inline(bullet)}", styles["body"]))
            index += 1
            continue

        paragraph_lines.append(line)
        index += 1

    flush_paragraph()
    return story


def _parse_heading(line: str) -> tuple[int, str] | None:
    """
    解析 Markdown 标题
    """
    match = re.match(r"^(#{1,6})\s+(.+)$", line)
    if not match:
        return None
    return len(match.group(1)), match.group(2)


def _parse_bullet(line: str) -> str | None:
    """
    解析无序列表项
    """
    match = re.match(r"^[-*]\s+(.+)$", line)
    if not match:
        return None
    return match.group(1)


def _is_table_start(lines: list[str], index: int) -> bool:
    """
    判断当前位置是否是 Markdown 表格起点
    """
    if index + 1 >= len(lines):
        return False
    current = lines[index].strip()
    separator = lines[index + 1].strip()
    return "|" in current and bool(
        re.match(r"^\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)+\|?$", separator)
    )


def _collect_table(lines: list[str], index: int) -> tuple[list[list[str]], int]:
    """
    收集连续 Markdown 表格行
    """
    rows = [_split_table_row(lines[index])]
    index += 2
    while index < len(lines) and "|" in lines[index]:
        rows.append(_split_table_row(lines[index]))
        index += 1
    return rows, index


def _split_table_row(line: str) -> list[str]:
    """
    拆分 Markdown 表格行
    """
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def _build_table(rows: list[list[str]], styles: dict[str, ParagraphStyle]):
    """
    构建 PDF 表格
    """
    column_count = max(len(row) for row in rows)
    normalized_rows = [row + [""] * (column_count - len(row)) for row in rows]
    data = [
        [Paragraph(_format_inline(cell), styles["body"]) for cell in row]
        for row in normalized_rows
    ]
    table = Table(data, repeatRows=1)
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    return table


def _format_inline(text: str) -> str:
    """
    处理基础行内 Markdown 标记
    """
    escaped = html.escape(text)
    escaped = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", escaped)
    escaped = re.sub(r"`(.+?)`", r'<font name="Courier">\1</font>', escaped)
    return escaped