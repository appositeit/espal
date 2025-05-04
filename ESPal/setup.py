from setuptools import setup, find_packages

setup(
    name="espal",
    version="0.2.0",
    description="ESP32 Development Tool with Client-Server Architecture",
    packages=find_packages(),
    install_requires=[
        "pyserial",
        "psutil",
    ],
    entry_points={
        'console_scripts': [
            'espal=espal.espal_fixed_with_logging:main',
        ],
    },
    author="Jem",
    python_requires=">=3.7",
)
