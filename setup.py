#!/usr/bin/env python3
"""
setup.py for unity-package-downloader
"""

from setuptools import setup
import os

# Read the long description from README.md
here = os.path.abspath(os.path.dirname(__file__))
with open(os.path.join(here, "README.md"), "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="unity-package-downloader",
    version="1.0.0",
    author="Ahmadreza Hadidi",
    author_email="ahmadreza.hadidi@gmail.com",
    description="Download .tgz packages from any UPM registry (Unity, OpenUPM, custom) with proxy support",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/ahmadreza-hadidi/unity-package-downloader",
    py_modules=["unity_package_downloader"],   # single-file module
    classifiers=[
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.6",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Environment :: Console",
        "Topic :: Software Development :: Build Tools",
        "Topic :: System :: Archiving :: Packaging",
    ],
    python_requires=">=3.6",
    entry_points={
        "console_scripts": [
            "unity-pkg-dl = unity_package_downloader:main",
        ],
    },
    project_urls={
        "Bug Reports": "https://github.com/ahmadreza.hadidi/unity-package-downloader/issues",
        "Source": "https://github.com/ahmadreza.hadidi/unity-package-downloader",
    },
    keywords="unity upm package downloader openupm registry proxy",
    license="MIT",
)