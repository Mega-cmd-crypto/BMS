"""
Setup configuration for Barcode Management System.
Used for building a standalone executable with PyInstaller.
"""

from setuptools import setup, find_packages

setup(
    name="BarcodeManagementSystem",
    version="1.1.0",
    description="Professional Barcode Management System for e-commerce",
    author="BMS Corp",
    python_requires=">=3.10",
    packages=find_packages(),
    install_requires=[
        "PyQt6>=6.4.0",
        "openpyxl>=3.1.0",
        "python-barcode[images]>=0.15.1",
        "Pillow>=10.0.0",
        "pandas>=2.0.0",
    ],
    entry_points={
        "console_scripts": [
            "bms=main:main",
        ],
    },
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
)
