# MD to DOCX Generator

A Python command-line tool to convert Markdown files to professionally formatted Microsoft Word documents (.docx) using customizable templates.

## Features

- Convert Markdown to DOCX with professional formatting
- Multiple template support (academic, professional, technical styles)
- Automatic image insertion with captions
- Support for tables, code blocks, lists, and more
- Customizable output filenames
- Automatic file versioning with timestamps

## Supported Markdown Elements

- Headings (H1-H6)
- Paragraphs with inline formatting (bold, italic, strikethrough)
- Ordered and unordered lists (including nested)
- Code blocks with monospace font
- Tables with headers
- Images with captions
- Blockquotes
- Links
- Horizontal rules

## Installation

1. **Clone or download this repository**

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

## Project Structure

```
md-to-docx-generator/
├── app/
│   ├── docx-generator.py        # Main CLI entry point
│   ├── markdown_parser.py       # Markdown parsing logic
│   ├── docx_builder.py          # DOCX generation logic
│   └── template_loader.py       # Template configuration loader
├── resources/
│   ├── {your-file}.md           # Place your markdown file here (one file only)
│   └── images/                  # Place referenced images here
├── config/
│   └── template/
│       ├── template_1.conf      # Traditional Academic template
│       ├── template_2.conf      # Modern Professional template
│       └── template_3.conf      # Technical Report template
├── result/                      # Generated DOCX files appear here
└── requirements.txt             # Python dependencies
```

## Usage

### Basic Usage

1. **Place your markdown file in the `resources/` folder**
   - Only one `.md` file should be in the resources folder
   - The application will automatically detect and use it

2. **Place any referenced images in `resources/images/`**
   - Use standard Markdown image syntax: `![caption](image.png)`
   - Images should be named exactly as referenced in the markdown

3. **Run the generator:**
   ```bash
   python app/docx-generator.py
   ```

### Command-Line Options

```bash
# Use default template (1) and auto-generate filename
python app/docx-generator.py

# Specify custom output filename
python app/docx-generator.py -f my_report

# Use a specific template
python app/docx-generator.py -t 2

# Custom filename with specific template
python app/docx-generator.py -f my_report -t 3
```

**Arguments:**
- `-f, --filename`: Output filename (without .docx extension)
- `-t, --template`: Template ID (1, 2, or 3) - default is 1

### Templates

**Template 1: Traditional Academic Report**
- Font: Times New Roman, 12pt
- Line spacing: 1.5
- Conservative and formal style
- Best for: Academic papers, research reports

**Template 2: Modern Professional Report**
- Font: Calibri, 11pt
- Line spacing: 1.15
- Clean and contemporary style
- Best for: Business reports, presentations

**Template 3: Technical Report**
- Font: Arial, 11pt
- Line spacing: 1.25
- Code-friendly with enhanced spacing
- Best for: Technical documentation, developer reports

## Examples

### Example 1: Simple Usage
```bash
# Place report.md in resources/
python app/docx-generator.py
# Output: result/report.docx
```

### Example 2: Custom Filename
```bash
# Place research_data.md in resources/
python app/docx-generator.py -f final_report
# Output: result/final_report.docx
```

### Example 3: Specific Template
```bash
# Generate with modern professional style
python app/docx-generator.py -f quarterly_report -t 2
# Output: result/quarterly_report.docx
```

## Image Handling

Images should be referenced in markdown using standard syntax:
```markdown
![Five number summary of dataset](figure1.png)
```

- The image file `figure1.png` should be in `resources/images/`
- The alt text becomes the caption in the DOCX
- If the image is not found, the caption will show: `Five number summary of dataset (figure1.png not found)`

## File Versioning

If an output file already exists, the generator automatically appends a timestamp:
- First generation: `report.docx`
- Second generation: `report_20251206_143052.docx`
- This preserves previous versions automatically

## Customizing Templates

Templates are configured in `.conf` files in `config/template/`. Each template supports:

- Font families and sizes for body text and headings
- Line spacing and paragraph spacing
- Page margins
- Footer positioning and page numbering
- Table and list formatting
- Code block styling

To create a new template:
1. Copy an existing `.conf` file
2. Modify the settings (key=value pairs)
3. Set a unique `id` and `description`
4. Use the new template ID with `-t` argument

## Error Handling

**No markdown file found:**
```
✗ Error: No markdown file found in resources/
```
Solution: Place exactly one `.md` file in the resources folder

**Multiple markdown files found:**
```
✗ Error: Multiple markdown files found in resources/. Please keep only one .md file in resources/
```
Solution: Keep only one `.md` file in the resources folder

**Template not found:**
```
✗ Error: Template with ID 'X' not found.
```
Solution: Use a valid template ID (1, 2, or 3)

## Sample Files

A sample markdown file (`sample_report.md`) is included in the `resources/` folder to demonstrate all supported features.

## Requirements

- Python 3.7 or higher
- python-docx 1.1.0
- Pillow 10.1.0
- markdown2 2.4.12

## License

This project is open source and available for educational and commercial use.

## Support

For issues or questions, please refer to the PROJECT_DESIGN.md file for detailed implementation information.
