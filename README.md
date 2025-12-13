# Data Editing & Discovery Platform

A modular data processing pipeline and visual dashboard for analyzing datasets (e.g., Iris, Letter Recognition).

## 🚀 Features

*   **Pipeline**: Python-based Data Normalization, ENN (Edited Nearest Neighbor), and IB2 (Instance-Based Learning) algorithms.
*   **Visual Board**: 
    *   **Terminal Runner**: Execute pipelines and stream output in real-time.
    *   **Data Discovery**: Interactive scatter plots with class coloring, zooming, and tooltips.
    *   **Smart Caching**: Efficient data loading.
*   **Performance**: Vectorized operations using NumPy.

## 🛠️ Installation (New Computer)

1.  **Clone the repository**:
    ```bash
    git clone <your-repo-url>
    cd DataDiscoveryTasks
    ```

2.  **Run the Setup Script**:
    This will create a virtual environment, install Python dependencies, and set up the Frontend.
    ```bash
    ./setup.sh
    ```

## ▶️ Usage

To start the **Visual App** (Backend + Frontend):

```bash
./VisualApp/run.sh
```

This will launch:
*   Backend: `http://localhost:8000`
*   Frontend: `http://localhost:5173` (opens automatically)

## 📁 Structure

*   `DataEditingPipeline/`: Core Python algorithms and CSV data.
*   `VisualApp/`: React Frontend and FastAPI Backend.
*   `venv/`: Virtual environment (created by setup).

## 📸 Screenshots


* Live terminal view
![Live terminal view](screenshots/terminal.png) 
* Data Visualization
 ![Data Visualization](screenshots/dataVis.png) |
