---
tags:
  - MSc_PPM
---
# PDF to Markdown Parser with Image Extraction

A powerful, generalized Python tool that uses **PyTorch** and **PyMuPDF** to parse PDF documents, extract all embedded images, and convert everything to clean Markdown format.

## 🌟 Features

### Text Processing
- **Smart Heading Detection**: Uses PyTorch tensor operations to analyze font sizes and automatically classify text hierarchy (H1, H2, H3)
- **Statistical Analysis**: Applies normalization and softmax functions to determine text importance
- **Format Preservation**: Maintains bold text, lists, and paragraph structure
- **Clean Output**: Removes artifacts and formats text properly

### Image Extraction
- **Automatic Extraction**: Pulls all embedded images from PDF
- **Duplicate Detection**: Automatically skips repeated images (logos, headers, footers)
- **Perceptual Hashing**: Uses advanced image comparison to detect near-identical images
- **PyTorch Analysis**: Analyzes each image for:
  - Brightness and intensity statistics
  - Visual complexity scoring
  - Automatic type classification (simple graphic, diagram/chart, photo)
- **Smart Storage**: Saves with descriptive filenames (`page_X_image_Y.ext`)
- **Quality Preservation**: Maintains original image quality
- **Configurable Filtering**: Skip small images, filter by type, duplicate threshold, etc.

### Output
- **Markdown File**: Clean, properly formatted `.md` file
- **YAML Frontmatter**: Optional metadata including title, source, image count
- **Image References**: Embedded with descriptive captions including analysis data
- **Structured Layout**: Headings, lists, paragraphs, and images in logical order

## 📦 Installation

### Requirements
- Python 3.8 or higher
- pip package manager

### Install Dependencies

```bash
cd pdf_to_markdown_tool
pip install -r requirements.txt
```

Or install manually:

```bash
pip install torch>=2.0.0
pip install torchvision>=0.15.0
pip install PyMuPDF>=1.23.0
pip install Pillow>=10.0.0
```

## 🚀 Quick Start

### Command Line Usage

Basic usage:
```bash
python pdf_parser.py your_document.pdf
```

With custom output path:
```bash
python pdf_parser.py input.pdf -o output.md
```

Custom images directory:
```bash
python pdf_parser.py input.pdf -i my_images
```

Skip image extraction (text only):
```bash
python pdf_parser.py input.pdf --no-images
```

Keep duplicate images (disable deduplication):
```bash
python pdf_parser.py input.pdf --keep-duplicates
```

Quiet mode:
```bash
python pdf_parser.py input.pdf -q
```

### Python API Usage

```python
from pdf_parser import PDFToMarkdownParser

# Basic usage
parser = PDFToMarkdownParser("document.pdf")
success, output_path = parser.process()

# With custom configuration
config = {
    'extract_images': True,
    'analyze_images': True,
    'min_image_width': 100,
    'min_image_height': 100,
    'heading_level_1_threshold': 1.0,
    'verbose': True
}

parser = PDFToMarkdownParser(
    pdf_path="document.pdf",
    output_md_path="output.md",
    images_dir="images",
    config=config
)
success, output_path = parser.process()
```

## 📖 Detailed Usage

### Command-Line Arguments

```
positional arguments:
  pdf_path              Path to the input PDF file

optional arguments:
  -h, --help            Show help message and exit
  -o OUTPUT, --output OUTPUT
                        Path for output Markdown file (default: same name as PDF)
  -i IMAGES_DIR, --images-dir IMAGES_DIR
                        Directory to save extracted images (default: images)
  --no-images           Skip image extraction
  --no-analysis         Skip PyTorch image analysis
  -q, --quiet           Quiet mode (minimal output)
```

### Configuration Options

The `config` dictionary supports the following options:

#### Text Analysis
- `heading_level_1_threshold` (float, default: 1.0): Multiplier for H1 detection
- `heading_level_2_threshold` (float, default: 0.5): Multiplier for H2 detection
- `heading_level_3_threshold` (float, default: 0.0): Multiplier for H3 detection
- `bold_text_max_length` (int, default: 100): Max length for bold formatting
- `paragraph_break_multiplier` (float, default: 1.5): Line spacing for paragraph breaks

#### Image Extraction
- `extract_images` (bool, default: True): Enable/disable image extraction
- `min_image_width` (int, default: 50): Minimum image width in pixels
- `min_image_height` (int, default: 50): Minimum image height in pixels
- `analyze_images` (bool, default: True): Enable PyTorch image analysis
- `skip_duplicate_images` (bool, default: True): Skip repeated images (logos, headers)
- `duplicate_similarity_threshold` (float, default: 0.95): Threshold for duplicate detection (0-1)

#### Image Classification
- `complexity_simple_threshold` (float, default: 0.15): Threshold for simple graphics
- `complexity_diagram_threshold` (float, default: 0.30): Threshold for diagrams/charts

#### Output
- `include_frontmatter` (bool, default: True): Include YAML frontmatter
- `include_page_separators` (bool, default: True): Add `---` between pages
- `include_analysis_in_captions` (bool, default: True): Show image analysis in captions
- `verbose` (bool, default: True): Enable detailed output

## 🧠 How It Works

### Text Processing Pipeline

1. **Extract Text Blocks**: PyMuPDF extracts text with font information
2. **Convert to Tensors**: Font sizes → PyTorch tensors
3. **Normalize**: Apply statistical normalization `(x - mean) / std`
4. **Score**: Apply softmax for importance scores
5. **Classify**: Determine heading levels based on thresholds
6. **Format**: Convert to Markdown with proper hierarchy

### Image Processing Pipeline

1. **Extract Images**: PyMuPDF extracts embedded images
2. **Convert to Tensors**: PIL Image → PyTorch tensors
3. **Analyze Statistics**:
   - Mean/std intensity
   - Brightness (RGB to grayscale)
   - Complexity score (standard deviation)
4. **Classify Type**:
   - `< 0.15`: Simple graphic
   - `< 0.30`: Diagram or chart
   - `≥ 0.30`: Photo or complex image
5. **Duplicate Detection**: Check perceptual hash against seen images
6. **Save**: Write to disk with descriptive filename (unique images only)
7. **Reference**: Add Markdown image reference with caption

## 📊 Output Structure

```
your-directory/
├── document.pdf           (input)
├── document.md            (output)
└── images/
    ├── page_1_image_1.png
    ├── page_2_image_1.jpg
    └── ...
    (only unique images - duplicates automatically skipped)
```

### Example Markdown Output

```markdown
---
title: document
source: document.pdf
total_images: 3
duplicates_skipped: 12
total_pages: 5
---

# Main Heading

This is the introduction paragraph...

## Section Title

More content here with **bold text**.

### Images on this page

![Image 1 from page 1 (diagram_or_chart, 800x600)](images/page_1_image_1.png)
*Image 1 from page 1 (diagram_or_chart, 800x600)*

---

# Next Page

...
```

## 🔧 Advanced Usage

### Custom Processing

```python
from pdf_parser import PDFToMarkdownParser

# Initialize
parser = PDFToMarkdownParser("document.pdf")
parser.open_pdf()

# Process manually
for page_num in range(len(parser.doc)):
    page = parser.doc[page_num]
    
    # Extract text
    text_blocks = parser.extract_text_blocks(page)
    levels = parser.analyze_text_hierarchy(text_blocks)
    
    # Extract images
    images = parser.extract_images_from_page(page, page_num)
    
    # Custom filtering
    large_images = [img for img in images if img['width'] > 500]
    
    # Your custom logic here
    print(f"Page {page_num + 1}: {len(text_blocks)} blocks, {len(images)} images")

parser.close()
```

### Filter Images by Type

```python
parser = PDFToMarkdownParser("document.pdf")
parser.open_pdf()
parser.parse_all_pages()

# Filter for diagrams only
diagrams = [
    img for img in parser.extracted_images
    if img['analysis'].get('type') == 'diagram_or_chart'
]

# Save only diagrams
parser.save_images(diagrams)
parser.close()
```

### Analyze Without Saving

```python
parser = PDFToMarkdownParser("document.pdf")
parser.open_pdf()
parser.parse_all_pages()

# Print analysis for all images
for img in parser.extracted_images:
    analysis = img['analysis']
    print(f"{img['filename']}:")
    print(f"  Type: {analysis['type']}")
    print(f"  Brightness: {analysis['brightness']:.4f}")
    print(f"  Complexity: {analysis['complexity_score']:.4f}")

parser.close()
```

## 🎯 Use Cases

1. **Documentation Conversion**: Convert technical documentation to Markdown
2. **Content Migration**: Move PDF content to wikis or knowledge bases
3. **Image Extraction**: Pull all diagrams and charts from PDFs
4. **Text Analysis**: Analyze document structure and hierarchy
5. **Batch Processing**: Convert multiple PDFs with consistent formatting
6. **Research**: Extract text and images for analysis
7. **Archival**: Convert legacy PDFs to modern formats

## ⚙️ Performance

- **Speed**: ~1-2 seconds per page with images
- **Memory**: Efficient tensor operations, minimal overhead
- **Scalability**: Handles PDFs with hundreds of pages
- **Quality**: Preserves original image quality and text formatting

## 🐛 Troubleshooting

### PDF Not Found
```
✗ Error: PDF file not found at document.pdf
```
**Solution**: Check the file path and ensure the PDF exists

### Import Errors
```
ModuleNotFoundError: No module named 'torch'
```
**Solution**: Install dependencies: `pip install -r requirements.txt`

### No Images Extracted
**Issue**: No images extracted
**Possible causes**:
- PDF contains scanned images (not extractable)
- Images are too small (below minimum threshold)
- Image extraction disabled with `--no-images`
- All images detected as duplicates

**Solution**: Check PDF has embedded images, adjust `min_image_width`/`min_image_height`, or use `--keep-duplicates` flag

**Issue**: Too many duplicates skipped
**Solution**: Lower the `duplicate_similarity_threshold` in config (e.g., 0.90 for stricter matching)

### Poor Heading Detection
**Solution**: Adjust thresholds in config:
```python
config = {
    'heading_level_1_threshold': 1.2,  # Stricter
    'heading_level_2_threshold': 0.7,
}
```

### Out of Memory
**Solution**: Process large PDFs in batches or reduce image analysis

## 📝 Examples

See `examples/` directory for:
- Basic conversion
- Custom filtering
- Batch processing
- Integration examples

## 🤝 Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Submit a pull request

## 📄 License

MIT License - free to use for any purpose

## 🙏 Credits

Built with:
- **PyTorch**: Tensor operations and analysis
- **PyMuPDF**: PDF parsing and extraction
- **Pillow**: Image handling
- **Python**: Modern Python 3.8+ features

## 📚 Documentation

For more detailed information:
- See inline code documentation (docstrings)
- Check `examples/` directory
- Read the source code (well-commented)

## 🔗 Related Projects

- PyMuPDF: https://pymupdf.readthedocs.io/
- PyTorch: https://pytorch.org/
- Pillow: https://pillow.readthedocs.io/

---

**Version**: 1.0.0  
**Status**: Production Ready  
**Python**: 3.8+  
**PyTorch**: 2.0.0+