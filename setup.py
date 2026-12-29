from setuptools import setup
import re

with open("README.md", "r", encoding='utf8') as fh:
    long_description = fh.read()

# Remove badges from README.md
long_description = re.sub(r'!\[.*?\]\(https://img.shields.io/.*?\)\n?', '', long_description)
long_description = re.sub(r'\[\]\(https?://[^\)]+\)\n?', '', long_description)

setup(
    name='semanticscholar',
    version='0.12.1',
    description='Unofficial Python client library for Semantic Scholar APIs.',
    long_description=long_description,
    long_description_content_type="text/markdown",
    url='http://danielnsilva.com/semanticscholar',
    author='Daniel Silva',
    author_email='danielnsilva@gmail.com',
    license='MIT',
    packages=['semanticscholar'],
    python_requires='>=3.10',
    install_requires=['tenacity', 'httpx'],
    test_suite='tests',
    tests_require=['vcrpy>=8.0'],
    classifiers=[
        'Development Status :: 4 - Beta',
        'Intended Audience :: Developers',
        'Intended Audience :: Science/Research',
        'License :: OSI Approved :: MIT License',
        'Programming Language :: Python',
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.10',
        'Programming Language :: Python :: 3.11',
        'Programming Language :: Python :: 3.12',
        'Programming Language :: Python :: 3.13',
        'Programming Language :: Python :: 3.14',
        'Programming Language :: Python :: 3.15',
        'Topic :: Software Development :: Libraries :: Python Modules'
    ],
    zip_safe=False
)
