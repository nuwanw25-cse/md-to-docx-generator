"""
DOCX Builder Module
Builds DOCX files from parsed markdown elements with template formatting
"""

import os
from typing import List, Dict, Any
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from PIL import Image as PILImage


class DocxBuilder:
    """Builds DOCX documents from parsed markdown with template formatting."""

    def __init__(self, template_config: Dict[str, str], resources_dir: str = None):
        """
        Initialize the DOCX builder.

        Args:
            template_config: Template configuration dictionary
            resources_dir: Path to resources directory for images
        """
        self.template = template_config
        self.document = Document()

        if resources_dir is None:
            # Default to ../resources from app directory
            script_dir = os.path.dirname(os.path.abspath(__file__))
            resources_dir = os.path.join(os.path.dirname(script_dir), 'resources')

        self.resources_dir = resources_dir
        self.images_dir = os.path.join(resources_dir, 'images')

        # Apply document-level settings
        self._apply_document_settings()

    def _apply_document_settings(self):
        """Apply document-level settings from template."""
        sections = self.document.sections
        for section in sections:
            # Set margins
            margin_top = self._get_float('margin_top', 1.0)
            margin_bottom = self._get_float('margin_bottom', 1.0)
            margin_left = self._get_float('margin_left', 1.0)
            margin_right = self._get_float('margin_right', 1.0)

            section.top_margin = Inches(margin_top)
            section.bottom_margin = Inches(margin_bottom)
            section.left_margin = Inches(margin_left)
            section.right_margin = Inches(margin_right)

            # Add page numbering in footer if enabled
            if self._get_bool('footer_numbering', True):
                self._add_page_number(section)

    def _add_page_number(self, section):
        """Add page numbering to footer."""
        footer = section.footer
        footer_para = footer.paragraphs[0] if footer.paragraphs else footer.add_paragraph()

        # Set alignment based on template
        footer_position = self.template.get('footer_position', 'center')
        if footer_position == 'center':
            footer_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        elif footer_position == 'right':
            footer_para.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        else:
            footer_para.alignment = WD_ALIGN_PARAGRAPH.LEFT

        # Add page number field
        run = footer_para.add_run()
        font_size = self._get_int('footer_font_size', 10)
        run.font.size = Pt(font_size)

        # Add page number field code
        fldChar1 = OxmlElement('w:fldChar')
        fldChar1.set(qn('w:fldCharType'), 'begin')

        instrText = OxmlElement('w:instrText')
        instrText.set(qn('xml:space'), 'preserve')
        instrText.text = 'PAGE'

        fldChar2 = OxmlElement('w:fldChar')
        fldChar2.set(qn('w:fldCharType'), 'end')

        run._r.append(fldChar1)
        run._r.append(instrText)
        run._r.append(fldChar2)

    def build(self, elements: List[Dict[str, Any]], output_path: str):
        """
        Build the DOCX document from parsed elements.

        Args:
            elements: List of parsed markdown elements
            output_path: Path to save the DOCX file
        """
        for element in elements:
            element_type = element.get('type')

            if element_type == 'heading':
                self._add_heading(element)
            elif element_type == 'paragraph':
                self._add_paragraph(element)
            elif element_type == 'code_block':
                self._add_code_block(element)
            elif element_type == 'unordered_list':
                self._add_list(element, ordered=False)
            elif element_type == 'ordered_list':
                self._add_list(element, ordered=True)
            elif element_type == 'table':
                self._add_table(element)
            elif element_type == 'blockquote':
                self._add_blockquote(element)
            elif element_type == 'image':
                self._add_image(element)
            elif element_type == 'horizontal_rule':
                self._add_horizontal_rule()

        # Save the document
        self.document.save(output_path)

    def _add_heading(self, element: Dict[str, Any]):
        """Add a heading to the document."""
        level = element['level']
        text_segments = element['text']

        # Add heading paragraph
        heading = self.document.add_heading(level=level)

        # Apply heading formatting from template
        heading_font_family = self.template.get(f'heading{level}_font', 'Arial')
        heading_size = self._get_int(f'heading{level}_size', 16)
        heading_bold = self._get_bool(f'heading{level}_bold', True)

        # Add text with formatting
        for segment in text_segments:
            run = heading.add_run(segment['text'])
            run.font.name = heading_font_family
            run.font.size = Pt(heading_size)
            run.font.bold = heading_bold

        # Apply spacing
        heading_spacing_before = self._get_int('heading_spacing_before', 12)
        heading_spacing_after = self._get_int('heading_spacing_after', 6)
        heading.paragraph_format.space_before = Pt(heading_spacing_before)
        heading.paragraph_format.space_after = Pt(heading_spacing_after)

    def _add_paragraph(self, element: Dict[str, Any]):
        """Add a paragraph to the document."""
        para = self.document.add_paragraph()

        # Apply paragraph formatting
        font_family = self.template.get('font_family', 'Calibri')
        font_size = self._get_int('font_size', 11)
        line_spacing = self._get_float('line_spacing', 1.15)
        para_spacing_before = self._get_int('paragraph_spacing_before', 0)
        para_spacing_after = self._get_int('paragraph_spacing_after', 8)

        # Set line spacing
        para.paragraph_format.line_spacing = line_spacing
        para.paragraph_format.space_before = Pt(para_spacing_before)
        para.paragraph_format.space_after = Pt(para_spacing_after)

        # Add text segments with inline formatting
        content_segments = element['content']
        for segment in content_segments:
            run = para.add_run(segment['text'])
            run.font.name = font_family
            run.font.size = Pt(font_size)

            # Apply inline formatting
            formatting = segment.get('formatting', [])
            if 'bold' in formatting:
                run.font.bold = True
            if 'italic' in formatting:
                run.font.italic = True
            if 'code' in formatting:
                run.font.name = self.template.get('code_font', 'Courier New')
                run.font.size = Pt(self._get_int('code_size', 10))
            if 'strikethrough' in formatting:
                run.font.strike = True
            if 'link' in formatting:
                # For links, add underline and color
                run.font.underline = True
                run.font.color.rgb = RGBColor(0, 0, 255)

    def _add_code_block(self, element: Dict[str, Any]):
        """Add a code block to the document."""
        code_content = element['content']

        para = self.document.add_paragraph()
        run = para.add_run(code_content)

        # Apply code formatting
        code_font = self.template.get('code_font', 'Courier New')
        code_size = self._get_int('code_size', 10)

        run.font.name = code_font
        run.font.size = Pt(code_size)

        # Add background shading
        shading_elm = OxmlElement('w:shd')
        shading_elm.set(qn('w:fill'), 'F0F0F0')
        run._element.get_or_add_rPr().append(shading_elm)

        # Add spacing
        para.paragraph_format.space_before = Pt(6)
        para.paragraph_format.space_after = Pt(6)
        para.paragraph_format.left_indent = Inches(0.5)

    def _add_list(self, element: Dict[str, Any], ordered: bool = False):
        """Add a list (ordered or unordered) to the document."""
        items = element['items']
        list_indent = self._get_float('list_indent', 0.5)

        for idx, item in enumerate(items):
            para = self.document.add_paragraph()

            # Set indentation based on level
            level = item.get('level', 0)
            para.paragraph_format.left_indent = Inches(list_indent * (level + 1))

            # Add bullet or number
            if ordered:
                para.style = 'List Number'
            else:
                para.style = 'List Bullet'

            # Add text with formatting
            text_segments = item['text']
            font_family = self.template.get('font_family', 'Calibri')
            font_size = self._get_int('font_size', 11)

            for segment in text_segments:
                run = para.add_run(segment['text'])
                run.font.name = font_family
                run.font.size = Pt(font_size)

                # Apply inline formatting
                formatting = segment.get('formatting', [])
                if 'bold' in formatting:
                    run.font.bold = True
                if 'italic' in formatting:
                    run.font.italic = True

    def _add_table(self, element: Dict[str, Any]):
        """Add a table to the document."""
        headers = element['headers']
        rows = element['rows']

        # Create table
        table = self.document.add_table(rows=len(rows) + 1, cols=len(headers))

        # Apply table style
        if self._get_bool('table_border', True):
            table.style = 'Table Grid'

        # Add headers
        header_cells = table.rows[0].cells
        header_bold = self._get_bool('table_header_bold', True)

        for idx, header_segments in enumerate(headers):
            cell = header_cells[idx]
            para = cell.paragraphs[0]

            for segment in header_segments:
                run = para.add_run(segment['text'])
                if header_bold:
                    run.font.bold = True

        # Add data rows
        for row_idx, row_data in enumerate(rows):
            cells = table.rows[row_idx + 1].cells
            for col_idx, cell_segments in enumerate(row_data):
                if col_idx < len(cells):
                    cell = cells[col_idx]
                    para = cell.paragraphs[0]

                    for segment in cell_segments:
                        run = para.add_run(segment['text'])

                        # Apply inline formatting
                        formatting = segment.get('formatting', [])
                        if 'bold' in formatting:
                            run.font.bold = True
                        if 'italic' in formatting:
                            run.font.italic = True

    def _add_blockquote(self, element: Dict[str, Any]):
        """Add a blockquote to the document."""
        para = self.document.add_paragraph()

        # Add italic style and indentation for blockquote
        para.paragraph_format.left_indent = Inches(0.5)
        para.paragraph_format.right_indent = Inches(0.5)

        content_segments = element['content']
        font_family = self.template.get('font_family', 'Calibri')
        font_size = self._get_int('font_size', 11)

        for segment in content_segments:
            run = para.add_run(segment['text'])
            run.font.name = font_family
            run.font.size = Pt(font_size)
            run.font.italic = True

    def _add_image(self, element: Dict[str, Any]):
        """Add an image to the document."""
        image_path = element['path']
        caption = element['caption']

        # Full path to image
        full_image_path = os.path.join(self.images_dir, image_path)

        # Try to add the image
        try:
            if os.path.exists(full_image_path):
                # Add image
                para = self.document.add_paragraph()
                para.alignment = WD_ALIGN_PARAGRAPH.CENTER
                run = para.add_run()

                # Add image with max width of 6 inches
                run.add_picture(full_image_path, width=Inches(6.0))

                # Add caption
                if caption:
                    caption_para = self.document.add_paragraph()
                    caption_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    caption_run = caption_para.add_run(caption)
                    caption_run.font.italic = True
                    caption_run.font.size = Pt(10)
            else:
                # Image not found - add caption with error message
                para = self.document.add_paragraph()
                para.alignment = WD_ALIGN_PARAGRAPH.CENTER
                run = para.add_run(f"{caption} ({image_path} not found)")
                run.font.italic = True
                run.font.size = Pt(10)

        except Exception as e:
            # Error loading image - add caption with error message
            para = self.document.add_paragraph()
            para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = para.add_run(f"{caption} ({image_path} not found)")
            run.font.italic = True
            run.font.size = Pt(10)

    def _add_horizontal_rule(self):
        """Add a horizontal rule to the document."""
        para = self.document.add_paragraph()
        para.paragraph_format.space_before = Pt(6)
        para.paragraph_format.space_after = Pt(6)

        # Add bottom border to create horizontal line
        pPr = para._element.get_or_add_pPr()
        pBdr = OxmlElement('w:pBdr')
        bottom = OxmlElement('w:bottom')
        bottom.set(qn('w:val'), 'single')
        bottom.set(qn('w:sz'), '6')
        bottom.set(qn('w:space'), '1')
        bottom.set(qn('w:color'), 'auto')
        pBdr.append(bottom)
        pPr.append(pBdr)

    def _get_int(self, key: str, default: int) -> int:
        """Get integer value from template."""
        value = self.template.get(key)
        if value is None:
            return default
        try:
            return int(value)
        except ValueError:
            return default

    def _get_float(self, key: str, default: float) -> float:
        """Get float value from template."""
        value = self.template.get(key)
        if value is None:
            return default
        try:
            return float(value)
        except ValueError:
            return default

    def _get_bool(self, key: str, default: bool) -> bool:
        """Get boolean value from template."""
        value = self.template.get(key)
        if value is None:
            return default
        return str(value).lower() in ('true', 'yes', '1')
