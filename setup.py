from setuptools import setup, find_packages

setup(
    name="lashing_app",
    version="1.0.0",
    packages=find_packages(),
    install_requires=[
        "PyQt6",
        "numpy",
    ],
    entry_points={
        'console_scripts': [
            'lashing-app=main:main',
        ],
    },
    include_package_data=True,
    package_data={
        '': ['pics/*.png'],
    },
    author="Your Name",
    author_email="your.email@example.com",
    description="Lashing App for calculating various transport-related metrics",
    keywords="lashing, transport, calculator",
    python_requires=">=3.8",
) 