from setuptools import find_packages, setup

setup(
    name="rover-project",
    version="0.2.0",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    install_requires=[
        "flask>=3.0,<4.0",
        "numpy>=1.26,<3.0",
        "pyyaml>=6.0,<7.0",
    ],
    extras_require={
        "vision": ["opencv-python-headless>=4.9"],
        "dev": ["pytest>=8.0,<9.0", "ruff>=0.6,<1.0"],
    },
    python_requires=">=3.10",
)
