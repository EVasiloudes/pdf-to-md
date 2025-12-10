#!/usr/bin/env python3
"""
Setup script for PDF to Markdown Parser
Allows installation as a package: pip install .
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read the README file
readme_file = Path(__file__).parent / "README.md"
long_description = ""
if readme_file.exists():
    long_description = readme_file.read_text(encoding="utf-8")

setup(
    name="pdf-to-markdown-parser",
    version="1.0.0",
    author="AI Assistant",
    author_email="",
    description="Convert PDF documents to Markdown with PyTorch-powered image extraction and analysis",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/pdf-to-markdown-parser",
    py_modules=["pdf_parser"],
    python_requires=">=3.8",
    install_requires=[
        "torch>=2.0.0",
        "torchvision>=0.15.0",
        "PyMuPDF>=1.23.0",
        "Pillow>=10.0.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "black>=22.0.0",
            "flake8>=4.0.0",
        ]
    },
    entry_points={
        "console_scripts": [
            "pdf2md=pdf_parser:main",
        ],
    },
    classifiers=[
        "Development Status :: 5 - Production/Stable",
        "Intended Audience :: Developers",
        "Intended Audience :: Science/Research",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "Topic :: Text Processing :: Markup :: Markdown",
        "Topic :: Utilities",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Operating System :: OS Independent",
    ],
    keywords="pdf markdown converter pytorch image-extraction document-processing",
    project_urls={
        "Documentation": "https://github.com/yourusername/pdf-to-markdown-parser#readme",
        "Source": "https://github.com/yourusername/pdf-to-markdown-parser",
        "Bug Reports": "https://github.com/yourusername/pdf-to-markdown-parser/issues",
    },
)