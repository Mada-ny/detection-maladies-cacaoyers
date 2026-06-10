# Cocoa Tree Disease Detection Project

This project is a Python-based image processing tool designed to detect and diagnose diseases in cocoa tree leaves. It uses computer vision techniques to segment healthy and infected areas (brown rot and chlorosis) and provides an automated diagnostic report.

## Project Overview

- **Purpose**: Automate the identification of cocoa tree diseases (e.g., Phytophthora brown rot and chlorosis) using leaf images.
- **Main Technologies**: 
  - **Python**: Core programming language.
  - **OpenCV (cv2)**: Used for image loading, filtering (mean filter), color space conversion (HSV), and segmentation (thresholding).
  - **NumPy**: Used for matrix operations and image data handling.
- **Architecture**:
  - **Image Acquisition**: Supports loading real images or generating synthetic test images.
  - **Preprocessing**: Applies a mean filter (5x5 kernel) to reduce noise.
  - **Color Analysis**: Converts images to HSV space for more robust color-based segmentation.
  - **Segmentation**: Uses `cv2.inRange` for multi-thresholding (brown, yellow, green zones).
  - **Quantification**: Calculates the percentage of the leaf surface affected by each condition.
  - **Diagnosis**: Provides a text-based diagnostic and a visual overlay of detected zones.

## Getting Started

### Prerequisites

Ensure you have Python installed and the following libraries:
- `opencv-python`
- `numpy`

You can install them via pip:
```bash
pip install opencv-python numpy
```

### Running the Project

To execute the detection script:
```bash
python detection_maladie_cacaoyer.py
```
*Note: The script currently defaults to a synthetic test image. To use a real photo, uncomment the `image_originale = cv2.imread(...)` line in the script.*

## Development Conventions

- **Language**: The code and comments are primarily in French, often referencing educational concepts (e.g., "COURS Ch.5").
- **Style**: Procedural script structure with clear, step-by-step execution stages.
- **Testing**: Includes a `creer_image_test()` function to generate dummy data, ensuring the script can be tested without external dependencies.
- **Visualization**: Uses OpenCV GUI windows (`cv2.imshow`) to display intermediate results and the final diagnosis.
