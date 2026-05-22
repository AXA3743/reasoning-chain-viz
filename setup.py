#!/usr/bin/env python3
"""Setup script for reasoning-chain-viz."""

from setuptools import setup, find_packages

setup(
    name="reasoning-chain-viz",
    version="1.0.0",
    description="Visualize and analyze chain-of-thought reasoning from AI models like MiMo, DeepSeek-R1, and QwQ.",
    long_description=open("README.md", encoding="utf-8").read(),
    long_description_content_type="text/markdown",
    author="axa",
    author_email="AXA3743@users.noreply.github.com",
    url="https://github.com/AXA3743/reasoning-chain-viz",
    license="MIT",
    packages=find_packages(),
    python_requires=">=3.8",
    install_requires=[
        "colorama>=0.4.6",
        "jinja2>=3.1.0",
    ],
    entry_points={
        "console_scripts": [
            "reasonviz=src.cli:main",
        ],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Intended Audience :: Science/Research",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "Topic :: Scientific/Engineering :: Visualization",
    ],
    keywords="ai visualization chain-of-thought reasoning llm mimo deepseek analysis",
)
