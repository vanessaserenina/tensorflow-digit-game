# ✏️ Digit Drawing Game

A fun interactive game where you draw handwritten digits and a CNN model tries to recognize them in real time — with a countdown timer, scoring system, difficulty levels, and a feedback-based retraining loop.

> Inspired by [Google's Quick, Draw!](https://quickdraw.withgoogle.com/)

---

## 🎮 How to Play

1. A random digit (0–9) is shown on screen
2. Draw the digit on the canvas using your mouse
3. Press **Enter** to submit your drawing
4. The model predicts your digit — correct guesses earn **+10 points**
5. Race against the clock to score as high as possible!

---

## ✨ Features

- 🧠 **CNN-based digit recognition** trained on the MNIST dataset
- ⏱️ **Countdown timer** with three difficulty levels
- 🏆 **Score tracking** across rounds
- 🔁 **Feedback system** — correct the model if it guesses wrong, which triggers live retraining
- 🔄 **Restart** and **Next Question** controls

---

## 📁 Project Structure

```
digit-drawing-game/
├── FINAL_digit_game.py     # Main game application (Tkinter GUI)
├── model_training.py       # CNN model training script (MNIST)
├── model_training.h5       # Saved trained model (generated after training)
├── feedback_data.npz       # User feedback data (auto-generated during gameplay)
└── README.md
```

---

## 🧠 Model Architecture

The CNN is trained on the **MNIST handwritten digits dataset** via TensorFlow/Keras.

| Layer | Details |
|---|---|
| Conv2D | 32 filters, 3×3, ReLU |
| MaxPooling2D | 2×2 |
| Conv2D | 64 filters, 3×3, ReLU |
| MaxPooling2D | 2×2 |
| Conv2D | 128 filters, 3×3, ReLU |
| MaxPooling2D | 2×2 |
| Flatten | — |
| Dense | 128 units, ReLU |
| Dropout | 0.2 |
| Dense (output) | 10 units, Softmax |

**Optimizer**: Adam  
**Loss**: Sparse Categorical Cross-Entropy  
**Epochs**: 10  
**Input**: 28×28 grayscale images

---

## 🔄 Feedback & Retraining

If the model predicts incorrectly, click the **Feedback** button to enter the correct digit. The app will:

1. Save your drawing + correct label to `feedback_data.npz`
2. Fine-tune the loaded model on all collected feedback (1 epoch)
3. Overwrite `model_training.h5` with the updated model

This allows the model to gradually improve based on your drawing style.

---

## ⏱️ Difficulty Levels

| Difficulty | Time Limit |
|---|---|
| Easy | 60 seconds |
| Medium | 40 seconds |
| Hard | 20 seconds |

A difficulty selection menu appears at the start and on every restart.

---

## 🚀 Getting Started

### Prerequisites

```bash
pip install tensorflow numpy
```

Tkinter is included with standard Python installations. If missing:

```bash
# On Linux
sudo apt-get install python3-tk
```

### 1. Train the Model

Run this first to generate `model_training.h5`:

```bash
python model_training.py
```

Training uses the MNIST dataset (auto-downloaded) and takes a few minutes. Expected test accuracy: **~99%**.

### 2. Launch the Game

```bash
python FINAL_digit_game.py
```

---

## 🕹️ Controls

| Action | Control |
|---|---|
| Draw | Click and drag (left mouse button) |
| Submit drawing | `Enter` key |
| Next digit | Click **Next Question** |
| Correct the model | Click **Feedback** |
| Restart game | Click **Restart** |

---

## 📦 Dependencies

| Package | Purpose |
|---|---|
| TensorFlow / Keras | CNN model training and inference |
| NumPy | Array and data handling |
| Tkinter | GUI and canvas drawing |

---

## 📚 References

- TensorFlow Keras Classification Tutorial: https://www.tensorflow.org/tutorials/keras/classification
- MNIST Dataset via TensorFlow Datasets: https://www.tensorflow.org/datasets/overview#mnist
- Inspiration: [Google Quick, Draw!](https://quickdraw.withgoogle.com/)
