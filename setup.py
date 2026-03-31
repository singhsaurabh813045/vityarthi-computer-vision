"""Setuptools configuration for ExpenseWise."""

from setuptools import find_packages, setup


setup(
    name="ExpenseWise",
    version="1.0.0",
    description="CLI-based daily expense tracker for college students",
    author="HARSHIT CHAKRAVARTI",
    packages=find_packages(),
    python_requires=">=3.8",
    install_requires=["tabulate>=0.9.0"],
)
