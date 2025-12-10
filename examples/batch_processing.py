#!/usr/bin/env python3
"""
Batch Processing Example for PDF to Markdown Parser

This example demonstrates how to process multiple PDF files in batch.
"""

import sys
import os
from pathlib import Path
import glob

# Add parent directory to path to import pdf_parser
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from pdf_parser import PDFToMarkdownParser


def batch_process_directory(pdf_dir, output_dir="output", images_base_dir="images"):
    """
    Process all PDFs in a directory.
    
    Args:
        pdf_dir: Directory containing PDF files
        output_dir: Directory for output Markdown files
        images_base_dir: Base directory for images (subdirs per PDF)
    """
    # Create output directory
    os.makedirs(output_dir, exist_ok=True)
    
    # Find all PDFs
    pdf_files = glob.glob(os.path.join(pdf_dir, "*.pdf"))
    
    if not pdf_files:
        print(f"No PDF files found in {pdf_dir}")
        return
    
    print(f"Found {len(pdf_files)} PDF file(s) to process\n")
    
    results = []
    
    for i, pdf_path in enumerate(pdf_files, 1):
        pdf_name = Path(pdf_path).stem
        print(f"\n{'='*60}")
        print(f"Processing {i}/{len(pdf_files)}: {pdf_name}")
        print(f"{'='*60}")
        
        # Create output paths
        md_output = os.path.join(output_dir, f"{pdf_name}.md")
        images_dir = os.path.join(images_base_dir, pdf_name)
        
        # Process PDF
        try:
            parser = PDFToMarkdownParser(
                pdf_path=pdf_path,
                output_md_path=md_output,
                images_dir=images_dir
            )
            success, output_path = parser.process()
            
            results.append({
                'pdf': pdf_path,
                'success': success,
                'output': output_path,
                'images': len(parser.extracted_images)
            })
            
        except Exception as e:
            print(f"✗ Error processing {pdf_name}: {e}")
            results.append({
                'pdf': pdf_path,
                'success': False,
                'output': None,
                'images': 0
            })
    
    # Print summary
    print(f"\n{'='*60}")
    print("BATCH PROCESSING SUMMARY")
    print(f"{'='*60}")
    
    successful = sum(1 for r in results if r['success'])
    failed = len(results) - successful
    total_images = sum(r['images'] for r in results)
    
    print(f"\nTotal PDFs: {len(results)}")
    print(f"Successful: {successful}")
    print(f"Failed: {failed}")
    print(f"Total images extracted: {total_images}")
    
    print("\nDetails:")
    for r in results:
        status = "✓" if r['success'] else "✗"
        pdf_name = Path(r['pdf']).name
        print(f"  {status} {pdf_name}: {r['images']} images")
    
    print(f"\n{'='*60}")


def batch_process_with_filtering(pdf_dir, min_image_size=200):
    """
    Process PDFs with custom filtering (e.g., minimum image size).
    
    Args:
        pdf_dir: Directory containing PDF files
        min_image_size: Minimum width/height for images
    """
    pdf_files = glob.glob(os.path.join(pdf_dir, "*.pdf"))
    
    print(f"Processing {len(pdf_files)} PDFs with image filtering...")
    print(f"Minimum image size: {min_image_size}x{min_image_size}\n")
    
    for pdf_path in pdf_files:
        pdf_name = Path(pdf_path).stem
        
        config = {
            'min_image_width': min_image_size,
            'min_image_height': min_image_size,
            'verbose': False  # Less verbose for batch
        }
        
        parser = PDFToMarkdownParser(
            pdf_path=pdf_path,
            config=config
        )
        
        success, output_path = parser.process()
        
        if success:
            print(f"✓ {pdf_name}: {len(parser.extracted_images)} images")
        else:
            print(f"✗ {pdf_name}: Failed")


def batch_extract_images_only(pdf_dir, images_output_dir="extracted_images"):
    """
    Extract only images from PDFs (no Markdown generation).
    
    Args:
        pdf_dir: Directory containing PDF files
        images_output_dir: Directory to save all extracted images
    """
    os.makedirs(images_output_dir, exist_ok=True)
    
    pdf_files = glob.glob(os.path.join(pdf_dir, "*.pdf"))
    
    print(f"Extracting images from {len(pdf_files)} PDFs...\n")
    
    total_images = 0
    
    for pdf_path in pdf_files:
        pdf_name = Path(pdf_path).stem
        
        config = {
            'extract_images': True,
            'verbose': False
        }
        
        parser = PDFToMarkdownParser(
            pdf_path=pdf_path,
            images_dir=images_output_dir,
            config=config
        )
        
        parser.open_pdf()
        parser.parse_all_pages()
        
        if parser.extracted_images:
            parser.save_images(parser.extracted_images)
            total_images += len(parser.extracted_images)
            print(f"✓ {pdf_name}: {len(parser.extracted_images)} images")
        else:
            print(f"  {pdf_name}: No images")
        
        parser.close()
    
    print(f"\nTotal images extracted: {total_images}")
    print(f"Saved to: {images_output_dir}/")


def batch_analyze_images(pdf_dir):
    """
    Analyze images in PDFs without saving anything.
    
    Args:
        pdf_dir: Directory containing PDF files
    """
    pdf_files = glob.glob(os.path.join(pdf_dir, "*.pdf"))
    
    print(f"Analyzing images in {len(pdf_files)} PDFs...\n")
    
    all_stats = {
        'simple_graphic': 0,
        'diagram_or_chart': 0,
        'photo_or_complex': 0
    }
    
    for pdf_path in pdf_files:
        pdf_name = Path(pdf_path).stem
        
        parser = PDFToMarkdownParser(pdf_path=pdf_path)
        parser.open_pdf()
        parser.parse_all_pages()
        
        print(f"\n{pdf_name}:")
        print(f"  Total images: {len(parser.extracted_images)}")
        
        if parser.extracted_images:
            for img in parser.extracted_images:
                img_type = img['analysis'].get('type', 'unknown')
                if img_type in all_stats:
                    all_stats[img_type] += 1
                
                complexity = img['analysis'].get('complexity_score', 0)
                brightness = img['analysis'].get('brightness', 0)
                print(f"    - {img['filename']}: {img_type} "
                      f"(complexity: {complexity:.3f}, brightness: {brightness:.3f})")
        
        parser.close()
    
    print(f"\n{'='*60}")
    print("OVERALL STATISTICS")
    print(f"{'='*60}")
    print(f"Simple graphics: {all_stats['simple_graphic']}")
    print(f"Diagrams/charts: {all_stats['diagram_or_chart']}")
    print(f"Photos/complex: {all_stats['photo_or_complex']}")
    print(f"Total: {sum(all_stats.values())}")


def main():
    """Main function demonstrating different batch processing scenarios."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Batch process PDF files")
    parser.add_argument(
        "pdf_dir",
        help="Directory containing PDF files"
    )
    parser.add_argument(
        "--mode",
        choices=["convert", "filter", "images-only", "analyze"],
        default="convert",
        help="Processing mode (default: convert)"
    )
    parser.add_argument(
        "--output-dir",
        default="output",
        help="Output directory for Markdown files (default: output)"
    )
    parser.add_argument(
        "--min-size",
        type=int,
        default=200,
        help="Minimum image size for filtering (default: 200)"
    )
    
    args = parser.parse_args()
    
    # Check if directory exists
    if not os.path.isdir(args.pdf_dir):
        print(f"✗ Error: Directory not found: {args.pdf_dir}")
        sys.exit(1)
    
    # Run selected mode
    if args.mode == "convert":
        batch_process_directory(args.pdf_dir, args.output_dir)
    elif args.mode == "filter":
        batch_process_with_filtering(args.pdf_dir, args.min_size)
    elif args.mode == "images-only":
        batch_extract_images_only(args.pdf_dir)
    elif args.mode == "analyze":
        batch_analyze_images(args.pdf_dir)


if __name__ == "__main__":
    if len(sys.argv) == 1:
        print("Batch Processing Example for PDF to Markdown Parser")
        print("="*60)
        print("\nUsage:")
        print("  python batch_processing.py <pdf_directory> [options]")
        print("\nModes:")
        print("  --mode convert       Convert all PDFs to Markdown (default)")
        print("  --mode filter        Convert with image size filtering")
        print("  --mode images-only   Extract images only (no Markdown)")
        print("  --mode analyze       Analyze images without saving")
        print("\nExamples:")
        print("  python batch_processing.py ./pdfs")
        print("  python batch_processing.py ./pdfs --mode analyze")
        print("  python batch_processing.py ./pdfs --mode filter --min-size 300")
        print("  python batch_processing.py ./pdfs --output-dir ./markdown")
        sys.exit(0)
    
    main()