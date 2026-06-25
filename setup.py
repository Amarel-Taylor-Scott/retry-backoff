from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="retry-backoff",
    version="1.0.0",
    author="Open Source Developer",
    author_email="oss@example.com",
    description="A lightweight retry decorator with exponential backoff and jitter",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/example/retry-backoff",
    py_modules=["retry_backoff"],
    classifiers=[
        "Development Status :: 5 - Production/Stable",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    python_requires=">=3.7",
    extras_require={
        "dev": [
            "pytest>=6.0",
        ],
    },
)