#!/usr/bin/env python3
"""
PDF to Markdown Parser with Image Extraction
A generalized tool that uses PyTorch and PyMuPDF to parse PDFs and extract images.

Author: AI Assistant
License: MIT
"""

import fitz  # PyMuPDF
import torch
import torch.nn.functional as F
import torchvision.transforms as transforms
from PIL import Image
import io
import re
import os
import sys
import hashlib
from pathlib import Path
from typing import List, Dict, Optional, Tuple, Set


class PDFToMarkdownParser:
    """
    Parser class that uses PyTorch for text and image analysis.
    Extracts text and images from PDFs and converts to Markdown format.
    """
    
    def __init__(
        self,
        pdf_path: str,
        output_md_path: Optional[str] = None,
        images_dir: str = "images",
        config: Optional[Dict] = None
    ):
        """
        Initialize the PDF parser.
        
        Args:
            pdf_path: Path to the input PDF file
            output_md_path: Path for output Markdown file (auto-generated if None)
            images_dir: Directory to save extracted images
            config: Optional configuration dictionary
        """
        self.pdf_path = pdf_path
        self.output_md_path = output_md_path or self._generate_output_path()
        self.images_dir = images_dir
        
        # Merge user config with defaults
        self.config = self._default_config()
        if config:
            self.config.update(config)
        
        self.doc = None
        self.content = []
        self.extracted_images = []
        self.image_counter = 0
        self.seen_image_hashes: Set[str] = set()  # Track duplicate images
        self.duplicate_count = 0
        
    def _default_config(self) -> Dict:
        """Return default configuration settings."""
        return {
            # Text analysis
            'heading_level_1_threshold': 1.0,
            'heading_level_2_threshold': 0.5,
            'heading_level_3_threshold': 0.0,
            'bold_text_max_length': 100,
            'paragraph_break_multiplier': 1.5,
            
            # Image extraction
            'extract_images': True,
            'min_image_width': 50,
            'min_image_height': 50,
            'analyze_images': True,
            'skip_duplicate_images': True,  # Skip repeated images (logos, etc.)
            'duplicate_similarity_threshold': 0.95,  # Threshold for considering images duplicates
            
            # Image classification
            'complexity_simple_threshold': 0.15,
            'complexity_diagram_threshold': 0.30,
            
            # Output
            'include_frontmatter': True,
            'include_page_separators': True,
            'include_analysis_in_captions': True,
            'verbose': True,
        }
    
    def _generate_output_path(self) -> str:
        """Generate output markdown path from input PDF path."""
        base = Path(self.pdf_path).stem
        directory = Path(self.pdf_path).parent
        return str(directory / f"{base}.md")
        
    def open_pdf(self) -> bool:
        """Open the PDF document."""
        try:
            self.doc = fitz.open(self.pdf_path)
            if self.config['verbose']:
                print(f"✓ Opened PDF: {self.pdf_path}")
                print(f"  Total pages: {len(self.doc)}")
            return True
        except Exception as e:
            print(f"✗ Error opening PDF: {e}")
            return False
    
    def extract_text_blocks(self, page) -> List[Dict]:
        """
        Extract text blocks from a page with formatting information.
        
        Args:
            page: PyMuPDF page object
            
        Returns:
            List of text block dictionaries with formatting data
        """
        blocks = page.get_text("dict")["blocks"]
        text_blocks = []
        
        for block in blocks:
            if "lines" in block:
                for line in block["lines"]:
                    for span in line["spans"]:
                        text_blocks.append({
                            "text": span["text"],
                            "size": span["size"],
                            "flags": span["flags"],
                            "font": span["font"],
                            "bbox": span["bbox"]
                        })
        
        return text_blocks
    
    def compute_image_hash(self, pil_image: Image.Image) -> str:
        """
        Compute a perceptual hash of an image to detect duplicates.
        
        Args:
            pil_image: PIL Image object
            
        Returns:
            Hash string
        """
        # Resize to small standard size for comparison
        img_resized = pil_image.resize((8, 8), Image.Resampling.LANCZOS)
        # Convert to grayscale
        img_gray = img_resized.convert('L')
        # Get pixel data
        pixels = list(img_gray.getdata())
        # Calculate average
        avg = sum(pixels) / len(pixels)
        # Create hash based on whether pixels are above/below average
        hash_str = ''.join('1' if p > avg else '0' for p in pixels)
        return hash_str
    
    def is_duplicate_image(self, pil_image: Image.Image, image_hash: str) -> bool:
        """
        Check if an image is a duplicate based on perceptual hash.
        
        Args:
            pil_image: PIL Image object
            image_hash: Hash of the image
            
        Returns:
            True if duplicate, False otherwise
        """
        if not self.config['skip_duplicate_images']:
            return False
        
        # Check if we've seen this exact hash before
        if image_hash in self.seen_image_hashes:
            return True
        
        # Check for similar hashes (Hamming distance)
        threshold = self.config['duplicate_similarity_threshold']
        for seen_hash in self.seen_image_hashes:
            # Calculate Hamming distance (number of different bits)
            distance = sum(c1 != c2 for c1, c2 in zip(image_hash, seen_hash))
            similarity = 1 - (distance / len(image_hash))
            
            if similarity >= threshold:
                return True
        
        return False
    
    def extract_images_from_page(self, page, page_num: int) -> List[Dict]:
        """
        Extract images from a PDF page.
        
        Args:
            page: PyMuPDF page object
            page_num: Page number (0-indexed)
            
        Returns:
            List of image data dictionaries
        """
        if not self.config['extract_images']:
            return []
            
        image_list = page.get_images(full=True)
        page_images = []
        
        for img_index, img in enumerate(image_list):
            xref = img[0]
            
            try:
                # Extract image data
                base_image = self.doc.extract_image(xref)
                image_bytes = base_image["image"]
                image_ext = base_image["ext"]
                
                # Convert to PIL Image
                pil_image = Image.open(io.BytesIO(image_bytes))
                
                # Check minimum dimensions
                if (pil_image.width < self.config['min_image_width'] or 
                    pil_image.height < self.config['min_image_height']):
                    continue
                
                # Compute image hash for duplicate detection
                image_hash = self.compute_image_hash(pil_image)
                
                # Check if this is a duplicate image (logo, repeated element)
                if self.is_duplicate_image(pil_image, image_hash):
                    self.duplicate_count += 1
                    if self.config['verbose']:
                        print(f"  Skipped duplicate image {img_index} on page {page_num + 1}")
                    continue
                
                # Mark this image hash as seen
                self.seen_image_hashes.add(image_hash)
                
                # Analyze image with PyTorch
                image_info = {}
                if self.config['analyze_images']:
                    image_info = self.analyze_image_with_pytorch(pil_image)
                
                # Generate filename
                self.image_counter += 1
                image_filename = f"page_{page_num + 1}_image_{self.image_counter}.{image_ext}"
                image_path = os.path.join(self.images_dir, image_filename)
                
                # Store image info
                page_images.append({
                    "filename": image_filename,
                    "path": image_path,
                    "page": page_num + 1,
                    "index": img_index,
                    "image": pil_image,
                    "extension": image_ext,
                    "width": pil_image.width,
                    "height": pil_image.height,
                    "analysis": image_info,
                    "hash": image_hash
                })
                
            except Exception as e:
                if self.config['verbose']:
                    print(f"  Warning: Could not extract image {img_index} from page {page_num + 1}: {e}")
        
        return page_images
    
    def analyze_image_with_pytorch(self, pil_image: Image.Image) -> Dict:
        """
        Use PyTorch to analyze image properties.
        
        Args:
            pil_image: PIL Image object
            
        Returns:
            Dictionary with analysis results
        """
        try:
            # Convert image to tensor
            transform = transforms.Compose([
                transforms.ToTensor(),
            ])
            img_tensor = transform(pil_image)
            
            # Analyze image properties using PyTorch
            analysis = {
                "channels": img_tensor.shape[0],
                "height": img_tensor.shape[1],
                "width": img_tensor.shape[2],
                "mean_intensity": img_tensor.mean().item(),
                "std_intensity": img_tensor.std().item(),
                "min_value": img_tensor.min().item(),
                "max_value": img_tensor.max().item(),
            }
            
            # Calculate brightness score
            if img_tensor.shape[0] == 3:  # RGB
                # Convert to grayscale for brightness
                grayscale = 0.299 * img_tensor[0] + 0.587 * img_tensor[1] + 0.114 * img_tensor[2]
                analysis["brightness"] = grayscale.mean().item()
            else:
                analysis["brightness"] = analysis["mean_intensity"]
            
            # Calculate complexity score (standard deviation of pixel values)
            analysis["complexity_score"] = img_tensor.std().item()
            
            # Determine if image is likely a diagram, photo, or chart
            complexity = analysis["complexity_score"]
            if complexity < self.config['complexity_simple_threshold']:
                analysis["type"] = "simple_graphic"
            elif complexity < self.config['complexity_diagram_threshold']:
                analysis["type"] = "diagram_or_chart"
            else:
                analysis["type"] = "photo_or_complex"
            
            return analysis
            
        except Exception as e:
            if self.config['verbose']:
                print(f"  Warning: Could not analyze image with PyTorch: {e}")
            return {}
    
    def analyze_text_hierarchy(self, text_blocks: List[Dict]) -> List[int]:
        """
        Use PyTorch to analyze text hierarchy based on font sizes.
        
        Args:
            text_blocks: List of text block dictionaries
            
        Returns:
            List of hierarchy levels (0=body, 1=H1, 2=H2, 3=H3)
        """
        if not text_blocks:
            return []
        
        # Extract font sizes and convert to tensor
        sizes = [block["size"] for block in text_blocks]
        size_tensor = torch.tensor(sizes, dtype=torch.float32)
        
        # Normalize sizes
        normalized_sizes = (size_tensor - size_tensor.mean()) / (size_tensor.std() + 1e-6)
        
        # Apply softmax to get importance scores
        importance_scores = F.softmax(normalized_sizes, dim=0)
        
        # Classify text levels based on normalized sizes
        levels = []
        cfg = self.config
        for i, (size, score) in enumerate(zip(sizes, importance_scores)):
            if size > size_tensor.mean() + cfg['heading_level_1_threshold'] * size_tensor.std():
                levels.append(1)  # Main heading
            elif size > size_tensor.mean() + cfg['heading_level_2_threshold'] * size_tensor.std():
                levels.append(2)  # Sub-heading
            elif size > size_tensor.mean() + cfg['heading_level_3_threshold'] * size_tensor.std():
                levels.append(3)  # Minor heading
            else:
                levels.append(0)  # Body text
        
        return levels
    
    def is_bold(self, flags: int) -> bool:
        """Check if text is bold based on flags."""
        return flags & 2 ** 4  # Bold flag in PyMuPDF
    
    def clean_text(self, text: str) -> str:
        """Clean and normalize text."""
        text = re.sub(r'\s+', ' ', text).strip()
        return text
    
    def convert_to_markdown(self, text_blocks: List[Dict], levels: List[int]) -> str:
        """
        Convert text blocks to Markdown format.
        
        Args:
            text_blocks: List of text block dictionaries
            levels: List of hierarchy levels
            
        Returns:
            Markdown-formatted string
        """
        markdown_lines = []
        current_line = ""
        
        for i, (block, level) in enumerate(zip(text_blocks, levels)):
            text = self.clean_text(block["text"])
            
            if not text:
                continue
            
            is_bold = self.is_bold(block["flags"])
            
            # Handle headings
            if level == 1:
                if current_line:
                    markdown_lines.append(current_line)
                    current_line = ""
                markdown_lines.append(f"\n# {text}\n")
            elif level == 2:
                if current_line:
                    markdown_lines.append(current_line)
                    current_line = ""
                markdown_lines.append(f"\n## {text}\n")
            elif level == 3:
                if current_line:
                    markdown_lines.append(current_line)
                    current_line = ""
                markdown_lines.append(f"\n### {text}\n")
            else:
                # Body text
                if is_bold and len(text) < self.config['bold_text_max_length']:
                    text = f"**{text}**"
                
                # Check if this is a list item
                if re.match(r'^[\d•\-\*]\s', text):
                    if current_line:
                        markdown_lines.append(current_line)
                        current_line = ""
                    markdown_lines.append(f"{text}")
                else:
                    current_line += " " + text if current_line else text
                    
                    # Add line break for natural paragraph breaks
                    if i < len(text_blocks) - 1:
                        next_block = text_blocks[i + 1]
                        y_diff = abs(next_block["bbox"][1] - block["bbox"][3])
                        if y_diff > block["size"] * self.config['paragraph_break_multiplier']:
                            markdown_lines.append(current_line)
                            markdown_lines.append("")
                            current_line = ""
        
        if current_line:
            markdown_lines.append(current_line)
        
        return "\n".join(markdown_lines)
    
    def create_image_markdown(self, images: List[Dict]) -> str:
        """
        Create Markdown references for images.
        
        Args:
            images: List of image data dictionaries
            
        Returns:
            Markdown-formatted image references
        """
        if not images:
            return ""
        
        markdown_lines = ["\n### Images on this page\n"]
        
        for img_data in images:
            # Create relative path for Markdown
            rel_path = os.path.join(self.images_dir, img_data["filename"])
            
            # Add image with caption
            caption = f"Image {img_data['index'] + 1} from page {img_data['page']}"
            analysis = img_data['analysis']
            
            # Add analysis info to caption if available and configured
            if analysis and self.config['include_analysis_in_captions']:
                img_type = analysis.get('type', 'unknown')
                caption += f" ({img_type}, {img_data['width']}x{img_data['height']})"
            
            markdown_lines.append(f"![{caption}]({rel_path})\n")
            markdown_lines.append(f"*{caption}*\n")
        
        return "\n".join(markdown_lines)
    
    def save_images(self, images: List[Dict]) -> int:
        """
        Save extracted images to disk.
        
        Args:
            images: List of image data dictionaries
            
        Returns:
            Number of images successfully saved
        """
        if not images:
            return 0
        
        # Create images directory if it doesn't exist
        os.makedirs(self.images_dir, exist_ok=True)
        
        saved_count = 0
        for img_data in images:
            try:
                img_data["image"].save(img_data["path"])
                if self.config['verbose']:
                    analysis_type = img_data['analysis'].get('type', 'unknown') if img_data['analysis'] else 'unknown'
                    print(f"  Saved: {img_data['filename']} ({img_data['width']}x{img_data['height']}, {analysis_type})")
                saved_count += 1
            except Exception as e:
                print(f"  ✗ Error saving {img_data['filename']}: {e}")
        
        return saved_count
    
    def parse_all_pages(self) -> str:
        """
        Parse all pages in the PDF.
        
        Returns:
            Complete Markdown content
        """
        if not self.doc:
            print("✗ PDF not opened. Call open_pdf() first.")
            return ""
        
        all_markdown = []
        
        for page_num in range(len(self.doc)):
            page = self.doc[page_num]
            if self.config['verbose']:
                print(f"\nProcessing page {page_num + 1}/{len(self.doc)}...")
            
            # Extract text blocks
            text_blocks = self.extract_text_blocks(page)
            
            if text_blocks:
                # Analyze hierarchy using PyTorch
                levels = self.analyze_text_hierarchy(text_blocks)
                
                # Convert to Markdown
                markdown = self.convert_to_markdown(text_blocks, levels)
                all_markdown.append(markdown)
            
            # Extract images from page
            page_images = self.extract_images_from_page(page, page_num)
            
            if page_images:
                if self.config['verbose']:
                    print(f"  Found {len(page_images)} image(s)")
                self.extracted_images.extend(page_images)
                
                # Add image references to markdown
                image_markdown = self.create_image_markdown(page_images)
                all_markdown.append(image_markdown)
            
            # Add page separator
            if self.config['include_page_separators'] and page_num < len(self.doc) - 1:
                all_markdown.append("\n---\n")
        
        return "\n".join(all_markdown)
    
    def save_markdown(self, output_path: str, content: str) -> bool:
        """
        Save Markdown content to file.
        
        Args:
            output_path: Path to save the markdown file
            content: Markdown content string
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Create output directory if needed
            output_dir = Path(output_path).parent
            if output_dir and not output_dir.exists():
                output_dir.mkdir(parents=True, exist_ok=True)
            
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(content)
            if self.config['verbose']:
                print(f"\n✓ Saved Markdown to: {output_path}")
            return True
        except Exception as e:
            print(f"✗ Error saving Markdown: {e}")
            return False
    
    def close(self):
        """Close the PDF document."""
        if self.doc:
            self.doc.close()
    
    def process(self) -> Tuple[bool, str]:
        """
        Complete processing pipeline: open, parse, save.
        
        Returns:
            Tuple of (success: bool, output_path: str)
        """
        # Open PDF
        if not self.open_pdf():
            return False, ""
        
        # Parse content
        if self.config['verbose']:
            print("\nParsing PDF content and extracting images...")
        markdown_content = self.parse_all_pages()
        
        # Save images
        if self.extracted_images:
            if self.config['verbose']:
                print(f"\nSaving {len(self.extracted_images)} unique image(s)...")
                if self.duplicate_count > 0:
                    print(f"  (Skipped {self.duplicate_count} duplicate image(s))")
            saved_count = self.save_images(self.extracted_images)
            if self.config['verbose']:
                print(f"✓ Successfully saved {saved_count} image(s) to {self.images_dir}/")
        else:
            if self.config['verbose']:
                print("\nNo images found in PDF.")
        
        # Add frontmatter if configured
        if self.config['include_frontmatter']:
            header = f"""---
title: {Path(self.pdf_path).stem}
source: {self.pdf_path}
total_images: {len(self.extracted_images)}
duplicates_skipped: {self.duplicate_count}
total_pages: {len(self.doc) if self.doc else 0}
---

"""
            markdown_content = header + markdown_content
        
        # Save markdown
        self.save_markdown(self.output_md_path, markdown_content)
        
        # Close PDF
        self.close()
        
        # Print summary
        if self.config['verbose']:
            print("\n" + "="*60)
            print("✓ Conversion complete!")
            print("="*60)
            print(f"  Input:  {self.pdf_path}")
            print(f"  Output: {self.output_md_path}")
            if self.extracted_images:
                print(f"  Images: {self.images_dir}/ ({len(self.extracted_images)} unique files)")
                if self.duplicate_count > 0:
                    print(f"  Duplicates skipped: {self.duplicate_count}")
            print("="*60)
        
        return True, self.output_md_path


def main():
    """Main function for command-line usage."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Convert PDF to Markdown with image extraction using PyTorch"
    )
    parser.add_argument(
        "pdf_path",
        help="Path to the input PDF file"
    )
    parser.add_argument(
        "-o", "--output",
        help="Path for output Markdown file (default: same name as PDF)"
    )
    parser.add_argument(
        "-i", "--images-dir",
        default="images",
        help="Directory to save extracted images (default: images)"
    )
    parser.add_argument(
        "--no-images",
        action="store_true",
        help="Skip image extraction"
    )
    parser.add_argument(
        "--no-analysis",
        action="store_true",
        help="Skip PyTorch image analysis"
    )
    parser.add_argument(
        "--keep-duplicates",
        action="store_true",
        help="Keep duplicate images (logos, repeated elements)"
    )
    parser.add_argument(
        "-q", "--quiet",
        action="store_true",
        help="Quiet mode (minimal output)"
    )
    
    args = parser.parse_args()
    
    # Check if PDF exists
    if not os.path.exists(args.pdf_path):
        print(f"✗ Error: PDF file not found at {args.pdf_path}")
        sys.exit(1)
    
    # Build configuration
    config = {
        'extract_images': not args.no_images,
        'analyze_images': not args.no_analysis,
        'skip_duplicate_images': not args.keep_duplicates,
        'verbose': not args.quiet,
    }
    
    # Initialize and run parser
    pdf_parser = PDFToMarkdownParser(
        pdf_path=args.pdf_path,
        output_md_path=args.output,
        images_dir=args.images_dir,
        config=config
    )
    
    success, output_path = pdf_parser.process()
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()