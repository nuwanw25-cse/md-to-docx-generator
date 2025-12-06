# MD to DOCX Generator - Project Design Document

## Project Overview
A Python CLI application to convert Markdown files to formatted Microsoft Word documents (.docx) using predefined templates.

---

## Design Decisions Summary

### 1. Image Syntax
- **Decision**: Use standard Markdown syntax `![caption text](image.png)` instead of HTML `<img>` tags
- **Location**: Images stored in `resources/images/`
- **Error Handling**: If image not found, insert caption with `({image.png} not found)` in brackets

### 2. Template Configuration
**Templates will control:**
- Fonts: Main text font family/size, heading fonts/sizes (H1-H6)
- Spacing: Line spacing, paragraph spacing (before/after)
- Margins: Page margins (top, bottom, left, right)
- Colors: Heading colors, text color
- Styles: Bold/italic for headings, text alignment
- Lists: Bullet/numbering styles, indentation
- Code blocks: Font family (monospace), background color, border
- Tables: Border styles, header formatting
- Footer: Page numbering format and position
- Page: Page size (A4, Letter, etc.)

**Template File Structure:**
- Each `.conf` file contains key=value pairs
- Required keys:
  - `id`: Unique template identifier (e.g., 1, 2, 3)
  - `description`: Description of the template style
- Initial templates: 3 different professional/academic report styles

### 3. Markdown Support
**Full support for:**
- Headings (H1-H6)
- Bold, italic, strikethrough
- Lists (ordered/unordered, nested)
- Tables
- Code blocks (with monospace font)
- Blockquotes
- Links
- Horizontal rules
- Images with captions

### 4. CLI Interface
**Arguments:**
- `-f {output_filename}`: Optional. Specify output filename (without extension)
- `-t {template_id}`: Optional. Specify template ID (default: 1)

**Examples:**
```bash
# Custom filename, specific template
python app/docx-generator.py -f my_report -t 2

# Auto filename, default template (1)
python app/docx-generator.py

# Auto filename, specific template
python app/docx-generator.py -t 3
```

### 5. Input File Logic
**Behavior:**
- Scan `resources/` folder for `.md` files
- **0 files found**: Raise error "No markdown file found in resources/"
- **1 file found**: Use it automatically
- **Multiple files found**: Raise error "Multiple markdown files found. Please keep only one .md file in resources/"

### 6. Output Filename Logic
- **If `-f` provided**: Use specified name
- **If `-f` not provided**: Auto-generate from input MD filename
  - Example: `report.md` → `report.docx`

### 7. File Overwrite Handling
- **If output file exists**: Append timestamp and save as new file
- **Format**: `{filename}_{YYYYMMDD_HHMMSS}.docx`
- **Example**: `report.docx` exists → save as `report_20251206_143052.docx`
- **Reason**: Preserve previous versions since MD file may have been modified

### 8. Dependencies
**Recommended libraries:**
- `python-docx`: Word document generation
- `markdown2` or `mistune`: Markdown parsing
- `Pillow`: Image handling and validation

---

## Project Structure

```
md-to-docx-generator/
├── app/
│   ├── docx-generator.py        # Main CLI entry point
│   ├── markdown_parser.py       # Parse MD to intermediate structure
│   ├── docx_builder.py          # Build DOCX from parsed structure
│   └── template_loader.py       # Load and parse template configs
├── resources/
│   ├── {input}.md               # Single markdown file (auto-detected)
│   └── images/                  # Referenced images
│       ├── image1.png
│       ├── image2.jpg
│       └── ...
├── config/
│   └── template/
│       ├── template_1.conf      # Template 1 configuration
│       ├── template_2.conf      # Template 2 configuration
│       └── template_3.conf      # Template 3 configuration
└── result/                      # Generated .docx files output
    ├── report.docx
    ├── report_20251206_120000.docx
    └── ...
```

---

## Template Configuration Format

### Example: template_1.conf
```conf
id=1
description=Professional Academic Report - Standard Format

# Fonts
font_family=Times New Roman
font_size=12
heading1_font=Times New Roman
heading1_size=24
heading2_font=Times New Roman
heading2_size=20
heading3_font=Times New Roman
heading3_size=16

# Spacing
line_spacing=1.5
paragraph_spacing_before=6
paragraph_spacing_after=6

# Margins (in inches)
margin_top=1.0
margin_bottom=1.0
margin_left=1.0
margin_right=1.0

# Page
page_size=A4

# Footer
footer_numbering=true
footer_position=center
```

---

## Error Handling

### Input Validation
1. **No MD file in resources/**: Display error and exit
2. **Multiple MD files in resources/**: Display error and exit
3. **Invalid template ID**: Display error "Template {id} not found" and exit
4. **Missing template file**: Display error and use default template (1)

### Image Handling
1. **Image referenced but not found**: Insert caption with `({filename} not found)`
2. **Invalid image format**: Skip image, insert caption with error message

### Output
1. **Result folder doesn't exist**: Create it automatically
2. **File exists**: Append timestamp to filename

---

## Implementation Phases

### Phase 1: Project Setup
- Create folder structure
- Create 3 template configuration files
- Set up Python environment and dependencies

### Phase 2: Core Components
1. **template_loader.py**: Parse .conf files, load template settings
2. **markdown_parser.py**: Parse MD file into structured data
3. **docx_builder.py**: Generate DOCX with formatting based on template
4. **docx-generator.py**: CLI interface and orchestration

### Phase 3: Features
- Full markdown element support
- Image insertion with captions
- Template-based formatting
- Error handling

### Phase 4: Testing & Refinement
- Test with various markdown files
- Test all 3 templates
- Test error conditions
- Refine formatting

---

## Notes
- All templates should maintain professional/academic report styling
- Templates can have slight variations in style components
- Preserve markdown formatting as closely as possible in DOCX output
- Timestamp format: YYYYMMDD_HHMMSS for consistency
