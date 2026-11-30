# Vision models

The model files are downloaded here by `python -m scripts.fetch_models` (run from `backend/`). They are
git-ignored; only this README is tracked. Each file is checked against the SHA-256 pinned in
`backend/scripts/fetch_models.py` before it is used.

| File | Role | Source | Licence | SHA-256 |
|---|---|---|---|---|
| `yolov8n.onnx` | Detects furniture (COCO classes), 640 px input | Ultralytics `yolov8n.pt`, exported to ONNX (Ultralytics 8.4.219, opset 12), attached to the `models-v1` release of this repository | AGPL-3.0 (Ultralytics). Accepted for this public repository | `497c1849…f4b906` |
| `mobile_sam_image_encoder.onnx` | MobileSAM ViT-T image encoder, 1024 px input | [Heliosoph/sam-onnx](https://huggingface.co/Heliosoph/sam-onnx) at a pinned commit | Apache-2.0 ([upstream LICENSE](https://github.com/ChaoningZhang/MobileSAM/blob/master/LICENSE)) | `580f5fb6…c749` |
| `sam_mask_decoder_single.onnx` | SAM mask decoder, one mask per prompt | same bundle | Apache-2.0 ([Meta SAM LICENSE](https://github.com/facebookresearch/segment-anything/blob/main/LICENSE)) | `93915fc7…8570d` |
| `sam_mask_decoder_multi.onnx` | SAM mask decoder, three masks per prompt | same bundle | Apache-2.0 | `8976b90a…2ffe` |

Input conventions, verified on a sample photo (`bus.jpg`, Ultralytics assets):

- MobileSAM encoder: `input_image` is HWC, **float32, raw 0–255 values (no ImageNet normalisation)**,
  padded to 1024×1024 with the image at the top-left. Output `image_embeddings` is `1×256×64×64`.
- Decoder point and box coordinates are in the 1024 px frame (long side scaled to 1024).
- YOLOv8n encoder input is `1×3×640×640`, output `1×84×8400`.

# Models

## yolov8n.onnx

Ultralytics YOLOv8n trained on COCO (80 classes), exported to ONNX for CPU inference with onnxruntime.
Used by `app/vision.py` for the room scan. Only COCO classes that belong in a home are kept.

- Export (run once, outside the project; PyTorch is needed only for this step):
  `uvx --python 3.12 --from "ultralytics==8.3.253" --with onnx --with onnxslim --with onnxruntime yolo export model=yolov8n.pt format=onnx imgsz=640 opset=17`
- Input `images` float32 `[1, 3, 640, 640]`, RGB, 0..1, letterboxed on grey (114).
- Output `[1, 84, 8400]`: `cx, cy, w, h` in input pixels, then 80 class scores (no objectness).
- sha256 `8c8b6affc1f9a6482414338d996cc6799983d8da05078b7c44f16e3a3c5caa5e`. `load_detector()` refuses a file that
  does not match.
- Licence: **AGPL-3.0** (Ultralytics). A closed-source hosted product needs an Ultralytics Enterprise licence
  (`wiki/open-items.md`).

## Test fixture

`tests/fixtures/room.jpg`: "Modern curvy beige sofa with a pink pillow, green coffee table and two stools", by
mujuonly, WordPress Photo Directory (https://wordpress.org/photos/photo/2316835921/), CC0. Resized to 600 x 800.
