MobileNet V2 ONNX weights and preprocessing configuration from
https://huggingface.co/onnx-community/mobilenet_v2_1.0_224-plant-disease-identification-ONNX
Install requirements-ai.txt for local inference. No photos are written to disk.
The label list in config.json covers 38 classes, including healthy examples. It cannot detect all pests or identify rice diseases. Field images can differ from the training images. The agreement and score filters are screening heuristics, not calibrated accuracy.

The optional second classifier in field.json uses mean logits from the original
and mirrored crop. It suggests tentative matches only. It cannot confirm health.
Source: PlantDoc (Singh et al.), https://github.com/pratikkayal/PlantDoc-Dataset
revision 5467f6012d78d1c446145d5f582da6096f852ae8. In an empty directory run
python /path/to/scripts/fetch_plantdoc.py, then from the repo root run
PYTHONPATH=. python scripts/train_field.py /path/to/that/directory.
The script checks file digests, excludes test blobs and removes exact duplicates.
484 usable images across 27 labels. On a stratified 363/121 split, baseline
top-1 was 32/121 and logistic regression 47/121 before refitting on all 484.
This is classifier validation, not accuracy of the complete gated workflow.
The six example photos informed screening rules and are demonstration cases,
not an independent estimate. Further validation on local crops is needed.
