#!/usr/bin/env python3
"""
Custom Configuration Example for PDF to Markdown Parser

This example demonstrates how to use custom configuration settings
to fine-tune the parsing behavior.
"""

import sys
import os

# Add parent directory to path to import pdf_parser
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from pdf_parser import PDFToMarkdownParser


def example_strict_heading_detection():
    """Example: Stricter heading detection for documents with subtle font changes."""
    print("\n" + "="*60)
    print("Example 1: Strict Heading Detection")
    print("="*60)
    
    config = {
        # Require larger font size differences for headings
        'heading_level_1_threshold': 1.5,  # More strict (default: 1.0)
        'heading_level_2_threshold': 1.0,  # More strict (default: 0.5)
        'heading_level_3_threshold': 0.5,  # More strict (default: 0.0)
        'verbose': True
    }
    
    parser = PDFToMarkdownParser(
        pdf_path="sample.pdf",
        output_md_path="strict_headings.md",
        config=config
    )
    success, output_path = parser.process()
    
    if success:
        print(f"✓ Output: {output_path}")


def example_large_images_only():
    """Example: Extract only large, high-quality images."""
    print("\n" + "="*60)
    print("Example 2: Large Images Only")
    print("="*60)
    
    config = {
        # Only extract images larger than 500x500
        'min_image_width': 500,
        'min_image_height': 500,
        'extract_images': True,
        'analyze_images': True,
        'verbose': True
    }
    
    parser = PDFToMarkdownParser(
        pdf_path="sample.pdf",
        output_md_path="large_images.md",
        images_dir="large_images",
        config=config
    )
    success, output_path = parser.process()
    
    if success:
        print(f"✓ Extracted {len(parser.extracted_images)} large images")


def example_minimal_output():
    """Example: Minimal output without frontmatter and page separators."""
    print("\n" + "="*60)
    print("Example 3: Minimal Output")
    print("="*60)
    
    config = {
        'include_frontmatter': False,
        'include_page_separators': False,
        'include_analysis_in_captions': False,
        'verbose': False
    }
    
    parser = PDFToMarkdownParser(
        pdf_path="sample.pdf",
        output_md_path="minimal.md",
        config=config
    )
    success, output_path = parser.process()
    
    if success:
        print(f"✓ Created minimal output: {output_path}")


def example_diagrams_focus():
    """Example: Optimized for technical documents with diagrams."""
    print("\n" + "="*60)
    print("Example 4: Technical Document (Diagrams Focus)")
    print("="*60)
    
    config = {
        # Standard heading detection
        'heading_level_1_threshold': 1.0,
        'heading_level_2_threshold': 0.5,
        
        # Skip very small images (likely icons)
        'min_image_width': 100,
        'min_image_height': 100,
        
        # Enable full analysis
        'extract_images': True,
        'analyze_images': True,
        
        # Tighter paragraph detection
        'paragraph_break_multiplier': 1.2,
        
        # Include all metadata
        'include_frontmatter': True,
        'include_page_separators': True,
        'include_analysis_in_captions': True,
        
        'verbose': True
    }
    
    parser = PDFToMarkdownParser(
        pdf_path="sample.pdf",
        output_md_path="technical_doc.md",
        images_dir="diagrams",
        config=config
    )
    success, output_path = parser.process()
    
    if success:
        # Filter for diagrams
        diagrams = [
            img for img in parser.extracted_images
            if img['analysis'].get('type') == 'diagram_or_chart'
        ]
        print(f"✓ Found {len(diagrams)} diagrams out of {len(parser.extracted_images)} total images")


def example_text_only_mode():
    """Example: Extract text only, no images."""
    print("\n" + "="*60)
    print("Example 5: Text-Only Mode")
    print("="*60)
    
    config = {
        'extract_images': False,  # Disable image extraction
        'analyze_images': False,
        'include_frontmatter': True,
        'include_page_separators': True,
        'verbose': True
    }
    
    parser = PDFToMarkdownParser(
        pdf_path="sample.pdf",
        output_md_path="text_only.md",
        config=config
    )
    success, output_path = parser.process()
    
    if success:
        print(f"✓ Text extracted (no images): {output_path}")


def example_relaxed_heading_detection():
    """Example: More lenient heading detection for documents with uniform fonts."""
    print("\n" + "="*60)
    print("Example 6: Relaxed Heading Detection")
    print("="*60)
    
    config = {
        # Allow more text to be classified as headings
        'heading_level_1_threshold': 0.5,  # More lenient (default: 1.0)
        'heading_level_2_threshold': 0.2,  # More lenient (default: 0.5)
        'heading_level_3_threshold': -0.2,  # More lenient (default: 0.0)
        'verbose': True
    }
    
    parser = PDFToMarkdownParser(
        pdf_path="sample.pdf",
        output_md_path="relaxed_headings.md",
        config=config
    )
    success, output_path = parser.process()
    
    if success:
        print(f"✓ Output with relaxed heading detection: {output_path}")


def example_custom_image_classification():
    """Example: Custom thresholds for image type classification."""
    print("\n" + "="*60)
    print("Example 7: Custom Image Classification")
    print("="*60)
    
    config = {
        # Adjust what counts as a "diagram" vs "photo"
        'complexity_simple_threshold': 0.10,  # Stricter for simple (default: 0.15)
        'complexity_diagram_threshold': 0.25,  # Stricter for diagram (default: 0.30)
        'extract_images': True,
        'analyze_images': True,
        'verbose': True
    }
    
    parser = PDFToMarkdownParser(
        pdf_path="sample.pdf",
        output_md_path="custom_classification.md",
        images_dir="classified_images",
        config=config
    )
    success, output_path = parser.process()
    
    if success:
        # Show classification breakdown
        types = {}
        for img in parser.extracted_images:
            img_type = img['analysis'].get('type', 'unknown')
            types[img_type] = types.get(img_type, 0) + 1
        
        print("\nImage classification breakdown:")
        for img_type, count in types.items():
            print(f"  {img_type}: {count}")


def example_all_custom_settings():
    """Example: Comprehensive custom configuration."""
    print("\n" + "="*60)
    print("Example 8: Fully Custom Configuration")
    print("="*60)
    
    config = {
        # Text analysis
        'heading_level_1_threshold': 1.2,
        'heading_level_2_threshold': 0.6,
        'heading_level_3_threshold': 0.1,
        'bold_text_max_length': 80,
        'paragraph_break_multiplier': 1.8,
        
        # Image extraction
        'extract_images': True,
        'min_image_width': 150,
        'min_image_height': 150,
        'analyze_images': True,
        
        # Image classification
        'complexity_simple_threshold': 0.12,
        'complexity_diagram_threshold': 0.28,
        
        # Output formatting
        'include_frontmatter': True,
        'include_page_separators': True,
        'include_analysis_in_captions': True,
        
        # Verbosity
        'verbose': True
    }
    
    parser = PDFToMarkdownParser(
        pdf_path="sample.pdf",
        output_md_path="fully_custom.md",
        images_dir="custom_images",
        config=config
    )
    success, output_path = parser.process()
    
    if success:
        print(f"✓ Fully customized output: {output_path}")
        print(f"  Images extracted: {len(parser.extracted_images)}")


def print_default_config():
    """Print the default configuration for reference."""
    print("\n" + "="*60)
    print("DEFAULT CONFIGURATION")
    print("="*60)
    
    # Create a parser to get default config
    parser = PDFToMarkdownParser("dummy.pdf")
    config = parser.config
    
    print("\nText Analysis:")
    print(f"  heading_level_1_threshold: {config['heading_level_1_threshold']}")
    print(f"  heading_level_2_threshold: {config['heading_level_2_threshold']}")
    print(f"  heading_level_3_threshold: {config['heading_level_3_threshold']}")
    print(f"  bold_text_max_length: {config['bold_text_max_length']}")
    print(f"  paragraph_break_multiplier: {config['paragraph_break_multiplier']}")
    
    print("\nImage Extraction:")
    print(f"  extract_images: {config['extract_images']}")
    print(f"  min_image_width: {config['min_image_width']}")
    print(f"  min_image_height: {config['min_image_height']}")
    print(f"  analyze_images: {config['analyze_images']}")
    
    print("\nImage Classification:")
    print(f"  complexity_simple_threshold: {config['complexity_simple_threshold']}")
    print(f"  complexity_diagram_threshold: {config['complexity_diagram_threshold']}")
    
    print("\nOutput:")
    print(f"  include_frontmatter: {config['include_frontmatter']}")
    print(f"  include_page_separators: {config['include_page_separators']}")
    print(f"  include_analysis_in_captions: {config['include_analysis_in_captions']}")
    print(f"  verbose: {config['verbose']}")
    
    print("\n" + "="*60)


def main():
    """Run all configuration examples."""
    print("="*60)
    print("CUSTOM CONFIGURATION EXAMPLES")
    print("="*60)
    
    # Print default configuration first
    print_default_config()
    
    # Check if sample PDF exists
    if not os.path.exists("sample.pdf"):
        print("\nNote: sample.pdf not found.")
        print("Replace 'sample.pdf' with your PDF file path in each example.")
        print("\nThe examples above show different configuration options.")
        print("Modify the config dictionary to customize parser behavior.")
        return
    
    # Run examples
    try:
        example_strict_heading_detection()
        example_large_images_only()
        example_minimal_output()
        example_diagrams_focus()
        example_text_only_mode()
        example_relaxed_heading_detection()
        example_custom_image_classification()
        example_all_custom_settings()
        
        print("\n" + "="*60)
        print("ALL EXAMPLES COMPLETE")
        print("="*60)
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()