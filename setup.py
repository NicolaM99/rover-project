from setuptools import setup, find_packages

setup(
    name="rover-project",
    version="0.1.0",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    install_requires=[
        "flask",
        "opencv-python",
        "numpy",
        "scipy",
        "pyyaml",
        "websockets",
    ],
    entry_points={
        "console_scripts": [
            "rover-controller=core.rover_controller:main",
        ],
    },
    python_requires=">=3.9",
) 