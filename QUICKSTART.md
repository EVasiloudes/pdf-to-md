---
tags:
  - MSc_PPM
---
# Quick Start Guide

Get started with the PDF to Markdown Parser in under 2 minutes!

## 📦 Installation

### Step 1: Install Dependencies

```bash
cd pdf_to_markdown_tool
pip install -r requirements.txt
```

That's it! You're ready to go.

## 🚀 Basic Usage

### Command Line

Convert any PDF to Markdown:

```bash
python pdf_parser.py your_document.pdf
```

This will:
- ✓ Parse `your_document.pdf`
- ✓ Extract all unique images to `images/` folder (duplicates skipped)
- ✓ Create `your_document.md` in the same directory

### Custom Output

Specify output location:

```bash
python pdf_parser.py document.pdf -o output/result.md -i output/images
```

### Text Only (No Images)

Skip image extraction:

```bash
python pdf_parser.py document.pdf --no-images
```

Keep duplicate images (logos, headers):

```bash
python pdf_parser.py document.pdf --keep-duplicates
```

## 📝 Python API

```python
from pdf_parser import PDFToMarkdownParser

# Simple usage
parser = PDFToMarkdownParser("document.pdf")
success, output_path = parser.process()

if success:
    print(f"Done! Output: {output_path}")
```

## 🎯 Common Use Cases

### 1. Convert Single PDF

```bash
python pdf_parser.py report.pdf
```

**Output:**
- `report.md` (Markdown file)
- `images/` (Extracted images)

### 2. Batch Convert Multiple PDFs

```bash
# Process all PDFs in a folder
python examples/batch_processing.py ./pdfs
```

### 3. Extract Only Large Images (No Duplicates)

```python
from pdf_parser import PDFToMarkdownParser

config = {
    'min_image_width': 500,
    'min_image_height': 500,
    'skip_duplicate_images': True  # Default
}

parser = PDFToMarkdownParser("document.pdf", config=config)
parser.process()
```

### 4. Custom Configuration

```python
config = {
    'heading_level_1_threshold': 1.2,  # Stricter heading detection
    'extract_images': True,
    'analyze_images': True,
    'skip_duplicate_images': True,     # Skip logos/headers
    'duplicate_similarity_threshold': 0.95,  # Duplicate detection sensitivity
    'verbose': True
}

parser = PDFToMarkdownParser("document.pdf", config=config)
parser.process()
```

## 📊 Output Example

### Input
```
document.pdf (5 pages with images)
```

### Output Files
```
document.md           # Markdown with text and image references
images/
  ├── page_1_image_1.png
  ├── page_1_image_2.jpg
  ├── page_2_image_1.png
  └── ...
```

### Generated Markdown
```markdown
---
title: document
source: document.pdf
total_images: 5
duplicates_skipped: 12
total_pages: 5
---

# Introduction

This document provides an overview...

## Key Features

**Bold text** is preserved, along with:
- List items
- Multiple paragraphs
- Proper heading hierarchy

### Images on this page

![Image 1 from page 1 (diagram_or_chart, 800x600)](images/page_1_image_1.png)
*Image 1 from page 1 (diagram_or_chart, 800x600)*

---

# Next Section

...
```

## 🔧 Command-Line Options

```
python pdf_parser.py <pdf_file> [options]

Options:
  -o, --output PATH       Output Markdown file path
  -i, --images-dir DIR    Images directory (default: images)
  --no-images             Skip image extraction
  --no-analysis           Skip PyTorch image analysis
  --keep-duplicates       Keep duplicate images (logos, headers)
  -q, --quiet             Quiet mode
  -h, --help              Show help
```

## 💡 Tips

1. **First time?** Start with the basic command: `python pdf_parser.py file.pdf`

2. **Too many small images?** Filter them out:
   ```python
   config = {'min_image_width': 100, 'min_image_height': 100}
   ```

3. **Logo appearing everywhere?** Already handled! Duplicates are automatically skipped

4. **Need stricter headings?** Adjust thresholds:
   ```python
   config = {'heading_level_1_threshold': 1.5}
   ```

5. **Processing many files?** Use batch processing:
   ```bash
   python examples/batch_processing.py ./pdf_folder
   ```

## 🎓 Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Check [examples/](examples/) folder for more use cases:
  - `basic_usage.py` - Simple examples
  - `batch_processing.py` - Process multiple PDFs
  - `custom_config.py` - Advanced configuration
- Customize configuration for your needs

## 🐛 Troubleshooting

**Problem:** `ModuleNotFoundError: No module named 'torch'`
```bash
# Solution: Install dependencies
pip install -r requirements.txt
```

**Problem:** PDF not found
```bash
# Solution: Check path
ls your_document.pdf
# Or use absolute path
python pdf_parser.py /full/path/to/document.pdf
```

**Problem:** No images extracted
- Check if PDF has embedded images (not scanned pages)
- Lower the minimum size threshold
- Try `--keep-duplicates` if all images are being filtered

**Problem:** Too many duplicates skipped
- Adjust threshold: `config = {'duplicate_similarity_threshold': 0.90}`
- Or use `--keep-duplicates` flag to disable deduplication

**Problem:** Poor heading detection
- Adjust thresholds in config (see custom_config.py examples)

## 📚 Learn More

- **Full Documentation**: See [README.md](README.md)
- **Examples**: Browse [examples/](examples/) directory
- **Configuration**: Check [examples/custom_config.py](examples/custom_config.py)
- **API Reference**: Read docstrings in `pdf_parser.py`

## ⚡ Quick Reference

| Task | Command |
|------|---------|
| Basic conversion | `python pdf_parser.py file.pdf` |
| Custom output | `python pdf_parser.py file.pdf -o out.md` |
| No images | `python pdf_parser.py file.pdf --no-images` |
| Keep duplicates | `python pdf_parser.py file.pdf --keep-duplicates` |
| Quiet mode | `python pdf_parser.py file.pdf -q` |
| Batch process | `python examples/batch_processing.py ./pdfs` |
| Install as package | `pip install .` then use `pdf2md file.pdf` |

---

**Time to first result:** ~30 seconds  
**Difficulty:** Easy  
**Requirements:** Python 3.8+, ~500MB for dependencies