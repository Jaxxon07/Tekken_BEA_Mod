"""
Tekken BEA-32 Emotional AI Mod
Setup configuration
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="tekken-bea-mod",
    version="0.1.0",
    author="Jeremy F. Jackson",
    author_email="info@beatek.com",
    description="Tekken 7/8 modding framework with BEA-32 emotional AI",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/Beat-k/Tekken_BEA_Mod",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Topic :: Games/Entertainment",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
    ],
    python_requires=">=3.10",
    install_requires=[
        "pymem>=1.13.1",
        "pywin32>=306",
        "requests>=2.31.0",
        "aiohttp>=3.9.0",
        "numpy>=1.24.0",
        "pyyaml>=6.0",
        "python-dotenv>=1.0.0",
        "colorama>=0.4.6",
        "rich>=13.7.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.4.0",
            "pytest-asyncio>=0.21.0",
            "black>=23.0.0",
            "mypy>=1.0.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "tekken-bea=core.main:main",
        ],
    },
)
