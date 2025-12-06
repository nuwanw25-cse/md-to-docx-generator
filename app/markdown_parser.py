"""
Markdown Parser Module
Parses markdown files into a structured format for DOCX conversion
"""

import re
from typing import List, Dict, Any, Tuple


class MarkdownParser:
    """Parses markdown content into structured elements."""

    def __init__(self, markdown_content: str):
        """
        Initialize the parser with markdown content.

        Args:
            markdown_content: Raw markdown text
        """
        self.content = markdown_content
        self.lines = markdown_content.split('\n')
        self.elements = []
        self.current_line = 0

    def parse(self) -> List[Dict[str, Any]]:
        """
        Parse the markdown content into structured elements.

        Returns:
            List of element dictionaries
        """
        while self.current_line < len(self.lines):
            line = self.lines[self.current_line]

            # Skip empty lines
            if not line.strip():
                self.current_line += 1
                continue

            # Try to parse different element types
            if self._is_heading(line):
                self._parse_heading(line)
            elif self._is_code_block(line):
                self._parse_code_block()
            elif self._is_horizontal_rule(line):
                self._parse_horizontal_rule()
            elif self._is_unordered_list(line):
                self._parse_list('unordered')
            elif self._is_ordered_list(line):
                self._parse_list('ordered')
            elif self._is_blockquote(line):
                self._parse_blockquote()
            elif self._is_table(line):
                self._parse_table()
            elif self._is_image(line):
                self._parse_image(line)
            else:
                self._parse_paragraph()

        return self.elements

    def _is_heading(self, line: str) -> bool:
        """Check if line is a heading."""
        return re.match(r'^#{1,6}\s+', line) is not None

    def _parse_heading(self, line: str):
        """Parse a heading line."""
        match = re.match(r'^(#{1,6})\s+(.+)$', line)
        if match:
            level = len(match.group(1))
            text = match.group(2).strip()
            self.elements.append({
                'type': 'heading',
                'level': level,
                'text': self._parse_inline_formatting(text)
            })
        self.current_line += 1

    def _is_code_block(self, line: str) -> bool:
        """Check if line starts a code block."""
        return line.strip().startswith('```')

    def _parse_code_block(self):
        """Parse a code block."""
        # Skip the opening ```
        self.current_line += 1
        code_lines = []

        while self.current_line < len(self.lines):
            line = self.lines[self.current_line]
            if line.strip().startswith('```'):
                # End of code block
                self.current_line += 1
                break
            code_lines.append(line)
            self.current_line += 1

        self.elements.append({
            'type': 'code_block',
            'content': '\n'.join(code_lines)
        })

    def _is_horizontal_rule(self, line: str) -> bool:
        """Check if line is a horizontal rule."""
        return re.match(r'^(\*\*\*+|---+|___+)\s*$', line) is not None

    def _parse_horizontal_rule(self):
        """Parse a horizontal rule."""
        self.elements.append({'type': 'horizontal_rule'})
        self.current_line += 1

    def _is_unordered_list(self, line: str) -> bool:
        """Check if line is an unordered list item."""
        return re.match(r'^[\s]*[-*+]\s+', line) is not None

    def _is_ordered_list(self, line: str) -> bool:
        """Check if line is an ordered list item."""
        return re.match(r'^[\s]*\d+\.\s+', line) is not None

    def _parse_list(self, list_type: str):
        """Parse a list (ordered or unordered)."""
        items = []

        while self.current_line < len(self.lines):
            line = self.lines[self.current_line]

            # Check if still a list item
            if list_type == 'unordered' and self._is_unordered_list(line):
                match = re.match(r'^([\s]*)[-*+]\s+(.+)$', line)
                if match:
                    indent_level = len(match.group(1)) // 2
                    text = match.group(2).strip()
                    items.append({
                        'text': self._parse_inline_formatting(text),
                        'level': indent_level
                    })
            elif list_type == 'ordered' and self._is_ordered_list(line):
                match = re.match(r'^([\s]*)\d+\.\s+(.+)$', line)
                if match:
                    indent_level = len(match.group(1)) // 2
                    text = match.group(2).strip()
                    items.append({
                        'text': self._parse_inline_formatting(text),
                        'level': indent_level
                    })
            else:
                break

            self.current_line += 1

        self.elements.append({
            'type': f'{list_type}_list',
            'items': items
        })

    def _is_blockquote(self, line: str) -> bool:
        """Check if line is a blockquote."""
        return line.strip().startswith('>')

    def _parse_blockquote(self):
        """Parse a blockquote."""
        quote_lines = []

        while self.current_line < len(self.lines):
            line = self.lines[self.current_line]
            if line.strip().startswith('>'):
                # Remove > and leading space
                quote_text = re.sub(r'^\s*>\s?', '', line)
                quote_lines.append(quote_text)
                self.current_line += 1
            else:
                break

        self.elements.append({
            'type': 'blockquote',
            'content': self._parse_inline_formatting('\n'.join(quote_lines))
        })

    def _is_table(self, line: str) -> bool:
        """Check if line is part of a table."""
        # Simple check: line contains |
        return '|' in line

    def _parse_table(self):
        """Parse a markdown table."""
        table_lines = []

        # Collect all table lines
        while self.current_line < len(self.lines):
            line = self.lines[self.current_line]
            if '|' in line:
                table_lines.append(line)
                self.current_line += 1
            else:
                break

        if len(table_lines) < 2:
            # Not a valid table, treat as paragraph
            self._parse_paragraph()
            return

        # Parse header
        header_cells = [cell.strip() for cell in table_lines[0].split('|') if cell.strip()]

        # Skip separator line (second line)
        # Parse data rows
        data_rows = []
        for line in table_lines[2:]:
            cells = [cell.strip() for cell in line.split('|') if cell.strip()]
            if cells:
                data_rows.append([self._parse_inline_formatting(cell) for cell in cells])

        self.elements.append({
            'type': 'table',
            'headers': [self._parse_inline_formatting(h) for h in header_cells],
            'rows': data_rows
        })

    def _is_image(self, line: str) -> bool:
        """Check if line contains an image."""
        return re.match(r'!\[.*?\]\(.*?\)', line.strip()) is not None

    def _parse_image(self, line: str):
        """Parse an image reference."""
        match = re.match(r'!\[(.*?)\]\((.*?)\)', line.strip())
        if match:
            alt_text = match.group(1)
            image_path = match.group(2)

            self.elements.append({
                'type': 'image',
                'path': image_path,
                'caption': alt_text
            })
        self.current_line += 1

    def _parse_paragraph(self):
        """Parse a paragraph."""
        para_lines = []

        while self.current_line < len(self.lines):
            line = self.lines[self.current_line]

            # Stop at empty line or start of other elements
            if not line.strip():
                break
            if (self._is_heading(line) or self._is_code_block(line) or
                self._is_horizontal_rule(line) or self._is_unordered_list(line) or
                self._is_ordered_list(line) or self._is_blockquote(line) or
                self._is_image(line)):
                break

            para_lines.append(line)
            self.current_line += 1

        if para_lines:
            text = ' '.join(para_lines)
            self.elements.append({
                'type': 'paragraph',
                'content': self._parse_inline_formatting(text)
            })

    def _parse_inline_formatting(self, text: str) -> List[Dict[str, Any]]:
        """
        Parse inline formatting (bold, italic, code, links).

        Returns:
            List of text segments with formatting info
        """
        segments = []
        current_pos = 0

        # Pattern for inline elements: **bold**, *italic*, `code`, [link](url), ~~strikethrough~~
        pattern = r'(\*\*(.+?)\*\*|\*(.+?)\*|`(.+?)`|\[(.+?)\]\((.+?)\)|~~(.+?)~~)'

        for match in re.finditer(pattern, text):
            # Add plain text before the match
            if match.start() > current_pos:
                plain_text = text[current_pos:match.start()]
                if plain_text:
                    segments.append({'text': plain_text, 'formatting': []})

            # Determine the formatting type
            if match.group(2):  # **bold**
                segments.append({'text': match.group(2), 'formatting': ['bold']})
            elif match.group(3):  # *italic*
                segments.append({'text': match.group(3), 'formatting': ['italic']})
            elif match.group(4):  # `code`
                segments.append({'text': match.group(4), 'formatting': ['code']})
            elif match.group(5) and match.group(6):  # [link](url)
                segments.append({
                    'text': match.group(5),
                    'formatting': ['link'],
                    'url': match.group(6)
                })
            elif match.group(7):  # ~~strikethrough~~
                segments.append({'text': match.group(7), 'formatting': ['strikethrough']})

            current_pos = match.end()

        # Add remaining plain text
        if current_pos < len(text):
            plain_text = text[current_pos:]
            if plain_text:
                segments.append({'text': plain_text, 'formatting': []})

        # If no formatting found, return simple segment
        if not segments:
            segments = [{'text': text, 'formatting': []}]

        return segments


def parse_markdown_file(file_path: str) -> List[Dict[str, Any]]:
    """
    Parse a markdown file.

    Args:
        file_path: Path to markdown file

    Returns:
        List of parsed elements
    """
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    parser = MarkdownParser(content)
    return parser.parse()
