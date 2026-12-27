# Innovix — AI Crop Disease Detection
A beginner prototype implementing upload, classification, confidence threshold and guidance. No pretrained model or dataset is included. Not validated for agricultural use. Confidence is a model score, not a guarantee. No severity estimation is implemented; it requires annotated severity data and a validated model. No automatic crop validation or expert feedback loop yet.

## Windows VS Code
Install Python 3.11 (64-bit), open this folder in VS Code, then open Terminal > New Terminal.
```
py -3.11 -m venv .venv
.venv\\Scripts\\python -m pip install -r requirements.txt
```
Get a licensed, labeled crop leaf dataset (e.g. PlantVillage), extract and arrange it like:
```
dataset/
  Tomato_Healthy/
    image1.jpg
  Tomato_Early_blight/
    image2.jpg
```
Use many images per class, not just one. Use consistent labels and separate field images for independent testing. Training may take time.
```
.venv\\Scripts\\python train.py
.venv\\Scripts\\python app.py
```
Open http://127.0.0.1:5000 in your browser. Do not use Live Server for this app. Restart the server after training. The web page will report that a model is missing until training finishes.
The model only predicts classes it was trained on; unknown crops can produce incorrect predictions. The 70% threshold is illustrative, not calibrated. Guidance is general and not a treatment prescription. Ask an agricultural expert to verify. Severity estimation and image-quality validation beyond minimum dimensions are future work.
