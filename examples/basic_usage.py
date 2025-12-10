#!/usr/bin/env python3
"""
Basic Usage Example for PDF to Markdown Parser

This example demonstrates the simplest way to use the parser.
"""

import sys
import os

# Add parent directory to path to import pdf_parser
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from pdf_parser import PDFToMarkdownParser


def main():
    """Basic usage example."""
    print("="*60)
    print("BASIC USAGE EXAMPLE")
    print("="*60)
    
    # Example 1: Simplest usage with defaults
    print("\n1. Converting PDF with all defaults...")
    parser = PDFToMarkdownParser("sample.pdf")
    success, output_path = parser.process()
    
    if success:
        print(f"✓ Success! Output saved to: {output_path}")
    else:
        print("✗ Conversion failed")
    
    # Example 2: Custom output path
    print("\n2. Converting with custom output path...")
    parser = PDFToMarkdownParser(
        pdf_path="sample.pdf",
        output_md_path="custom_output.md"
    )
    success, output_path = parser.process()
    
    # Example 3: Custom images directory
    print("\n3. Converting with custom images directory...")
    parser = PDFToMarkdownParser(
        pdf_path="sample.pdf",
        images_dir="my_images"
    )
    success, output_path = parser.process()
    
    # Example 4: Text only (no images)
    print("\n4. Converting text only (skip images)...")
    config = {
        'extract_images': False,
        'verbose': True
    }
    parser = PDFToMarkdownParser(
        pdf_path="sample.pdf",
        output_md_path="text_only.md",
        config=config
    )
    success, output_path = parser.process()
    
    print("\n" + "="*60)
    print("EXAMPLES COMPLETE")
    print("="*60)


if __name__ == "__main__":
    # Check if sample PDF exists
    if not os.path.exists("sample.pdf"):
        print("Note: sample.pdf not found. Replace 'sample.pdf' with your PDF file path.")
        print("\nUsage:")
        print("  python basic_usage.py")
        print("\nMake sure you have a PDF file to test with!")
        sys.exit(1)
    
    main()