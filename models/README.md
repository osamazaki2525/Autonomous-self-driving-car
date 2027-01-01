# Models (not tracked by git)

Default file names expected in this folder. All paths can be overridden on the command line.

| File | Used by | Source |
|---|---|---|
| `steering_model.h5` | lane centering | `selfdrive-train` |
| `yolov12_traffic_110.pt` | depth stop | custom trained (traffic) |
| `yolo12s.pt` | depth stop | Ultralytics pretrained |
| `depth_anything_v2_vits.pth` | depth stop | Depth Anything V2 repository |
| `yolov12n_traffic2.pt` | sign distance | custom trained |
| `yolo11n.pt` | sign distance | Ultralytics pretrained |
| `yolo12n_combined.pt` | `detect_image` | custom trained |
| `vosk-model-ar-mgb2-0.4/` | voice (Arabic) | https://alphacephei.com/vosk/models |
| `vosk-model-small-en-us-0.15/` | voice (English) | https://alphacephei.com/vosk/models |

To share custom weights, attach them to a GitHub Release.
