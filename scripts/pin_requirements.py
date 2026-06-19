"""Pin requirements.txt to the package versions installed in THIS environment.
Run from the repo root, in your venv:  python scripts/pin_requirements.py
"""
import importlib.metadata as md
pkgs = ['pandas', 'numpy', 'statsmodels', 'scipy', 'scikit-learn',
        'matplotlib', 'nbformat', 'openpyxl', 'pyarrow', 'jupyter']
lines = []
for p in pkgs:
    try:
        lines.append(f"{p}=={md.version(p)}")
    except md.PackageNotFoundError:
        pass
with open('requirements.txt', 'w', encoding='utf-8') as f:
    f.write('\n'.join(lines) + '\n')
print("wrote requirements.txt:\n  " + "\n  ".join(lines))
