# Front end: land cover with or without optical imagery

A small Gradio app for the project (ResNet-50, Kaggle v21). Pick a test patch and an input
(optical, radar or fused) and see the predicted classes. Switch from optical to radar to see
which classes drop. A Grad-CAM map shows where the model looks for the top class.

## Run

```bash
pip install -r frontend/requirements.txt
python frontend/app.py          # open the printed local URL
```

The first run downloads the three weight files (about 95 MB each, seed 42) from Hugging Face
(madhab452/land-cover-resnet50) into `frontend/weights/`. `frontend/samples/` holds 10 test patches and
`frontend/band_stats.json` the normalisation. The preprocessing and the model are the same as
in `land_cover.ipynb`.

## Make new samples (needs the 20% data)

```bash
python frontend/make_samples.py --data data_20pct --n 10
```
