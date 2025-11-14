from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="hr-connect-pro",
    version="1.0.0",
    author="Your Name",
    author_email="your.email@example.com",
    description="HR Connect Pro+ - A comprehensive HR Management System",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/hr-connect-pro",
    packages=find_packages(),
    include_package_data=True,
    package_data={
        "": ["*.html", "*.css", "*.js"],
    },
    install_requires=[
        line.strip()
        for line in open("requirements.txt", "r", encoding="utf-8").readlines()
        if line.strip() and not line.startswith("#")
    ],
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: HR Professionals",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Operating System :: OS Independent",
        "Topic :: Office/Business :: Human Resources",
    ],
    python_requires=">=3.8",
    entry_points={
        "console_scripts": [
            "hr-connect=app:main",
        ],
    },
)
