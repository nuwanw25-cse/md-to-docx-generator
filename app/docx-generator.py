#!/usr/bin/env python3
"""
MD to DOCX Generator
Command-line tool to convert Markdown files to formatted Word documents
"""

import os
import sys
import argparse
from datetime import datetime
from template_loader import TemplateLoader
from markdown_parser import parse_markdown_file
from docx_builder import DocxBuilder


def find_markdown_file(resources_dir: str) -> str:
    """
    Find the markdown file in the resources directory.

    Args:
        resources_dir: Path to resources directory

    Returns:
        Path to the markdown file

    Raises:
        FileNotFoundError: If no MD file or multiple MD files found
    """
    if not os.path.exists(resources_dir):
        raise FileNotFoundError(f"Resources directory not found: {resources_dir}")

    # Find all .md files
    md_files = [f for f in os.listdir(resources_dir) if f.endswith('.md')]

    if len(md_files) == 0:
        raise FileNotFoundError(f"No markdown file found in {resources_dir}/")
    elif len(md_files) > 1:
        raise FileNotFoundError(
            f"Multiple markdown files found in {resources_dir}/. "
            f"Please keep only one .md file in resources/\n"
            f"Found: {', '.join(md_files)}"
        )

    return os.path.join(resources_dir, md_files[0])


def generate_output_filename(md_file_path: str, custom_filename: str = None) -> str:
    """
    Generate output filename.

    Args:
        md_file_path: Path to input markdown file
        custom_filename: Custom filename (without extension) if provided

    Returns:
        Output filename (without extension)
    """
    if custom_filename:
        return custom_filename

    # Auto-generate from MD filename
    md_filename = os.path.basename(md_file_path)
    base_name = os.path.splitext(md_filename)[0]
    return base_name


def get_output_path(result_dir: str, base_filename: str) -> str:
    """
    Get output path, adding timestamp if file exists.

    Args:
        result_dir: Path to result directory
        base_filename: Base filename (without extension)

    Returns:
        Full path to output file
    """
    # Create result directory if it doesn't exist
    if not os.path.exists(result_dir):
        os.makedirs(result_dir)

    output_path = os.path.join(result_dir, f"{base_filename}.docx")

    # If file exists, append timestamp
    if os.path.exists(output_path):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_path = os.path.join(result_dir, f"{base_filename}_{timestamp}.docx")

    return output_path


def main():
    """Main entry point for the CLI."""
    parser = argparse.ArgumentParser(
        description='Convert Markdown files to formatted Word documents',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s                           # Use default template (1) and auto-generate filename
  %(prog)s -f my_report              # Custom filename with default template
  %(prog)s -t 2                      # Use template 2 with auto-generated filename
  %(prog)s -f my_report -t 3         # Custom filename with template 3
        """
    )

    parser.add_argument(
        '-f', '--filename',
        type=str,
        help='Output filename (without extension). Auto-generated from MD filename if not provided.'
    )

    parser.add_argument(
        '-t', '--template',
        type=str,
        default='1',
        help='Template ID to use (default: 1)'
    )

    args = parser.parse_args()

    # Get project root directory (parent of app/)
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir)

    # Define paths
    resources_dir = os.path.join(project_root, 'resources')
    result_dir = os.path.join(project_root, 'result')

    try:
        # Step 1: Find markdown file
        print("Searching for markdown file in resources/...")
        md_file_path = find_markdown_file(resources_dir)
        print(f"Found: {os.path.basename(md_file_path)}")

        # Step 2: Load template
        print(f"\nLoading template {args.template}...")
        loader = TemplateLoader()
        template_config = loader.load_template(args.template)
        template_desc = template_config.get('description', 'No description')
        print(f"Template: {template_desc}")

        # Step 3: Parse markdown
        print("\nParsing markdown file...")
        elements = parse_markdown_file(md_file_path)
        print(f"Parsed {len(elements)} elements")

        # Step 4: Generate output filename
        output_filename = generate_output_filename(md_file_path, args.filename)
        output_path = get_output_path(result_dir, output_filename)
        print(f"\nOutput file: {os.path.basename(output_path)}")

        # Step 5: Build DOCX
        print("\nBuilding DOCX document...")
        builder = DocxBuilder(template_config, resources_dir)
        builder.build(elements, output_path)

        print(f"\n[SUCCESS] Successfully generated: {output_path}")
        return 0

    except FileNotFoundError as e:
        print(f"\n[ERROR] {e}", file=sys.stderr)
        return 1
    except ValueError as e:
        print(f"\n[ERROR] {e}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"\n[ERROR] Unexpected error: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())
