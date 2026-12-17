MobileNet V2 ONNX weights and preprocessing configuration from
https://huggingface.co/onnx-community/mobilenet_v2_1.0_224-plant-disease-identification-ONNX
Install requirements-ai.txt for local inference. No photos are written to disk.
The label list in config.json covers 38 classes, including healthy examples. It cannot detect all pests or identify rice diseases. Field images can differ from the training images. The agreement and score filters are screening heuristics, not calibrated accuracy.
