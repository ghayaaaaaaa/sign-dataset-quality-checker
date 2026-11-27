# Sign Dataset Quality Checker

A metadata-only Python CLI for checking a CSV manifest of labeled image examples. It validates required columns, missing labels, repeated relative paths, and paths assigned to more than one split. It never opens image files.

## Run

Use Python 3.11 or newer from this directory:

```bash
python -m sign_dataset_qa --demo
python -m sign_dataset_qa --input path/to/manifest.csv
```

The manifest requires `relative_path`, `label`, and `split` columns. The CLI prints aggregate counts and CSV row numbers for issues; it does not print file paths.

## Scope and limitations

This is a dataset-manifest checker, not a sign-language recognizer or classifier. It does not load pixels, train or evaluate a model, verify consent, or establish a dataset license. Review source data rights and participant consent separately before using any real images.

## Data and provenance

The demo manifest contains only fictional paths in source; no images are included. This AI-assisted portfolio demo is inspired by an Arabic sign-language API project theme in a folder supplied by Ghaya. Original code, video, image data, checkpoints, and model weights are excluded. No model-training or accuracy claim is made. No open-source license is included.
