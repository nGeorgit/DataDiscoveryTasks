from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
import os
import pandas as pd
import subprocess
import asyncio
from typing import List, Dict, Any

app = FastAPI()

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify the frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../"))

@app.get("/api/tasks")
def list_tasks() -> List[str]:
    """Lists all directories in the root that serve as task folders."""
    tasks = []
    for item in os.listdir(ROOT_DIR):
        full_path = os.path.join(ROOT_DIR, item)
        if os.path.isdir(full_path):
            if item.startswith(".") or item in ["venv", "VisualApp", "__pycache__"]:
                continue
            tasks.append(item)
    return sorted(tasks)

@app.get("/api/tasks/{task_name}/files")
def list_task_files(task_name: str) -> List[str]:
    """Lists CSV files in a specific task directory."""
    task_path = os.path.join(ROOT_DIR, task_name)
    if not os.path.exists(task_path):
        raise HTTPException(status_code=404, detail="Task not found")
    
    files = []
    for item in os.listdir(task_path):
        if item.endswith(".csv"):
            files.append(item)
    return sorted(files)

@app.get("/api/tasks/{task_name}/files/{filename}/metadata")
def get_file_metadata(task_name: str, filename: str) -> Dict[str, Any]:
    """Returns metadata for a file to support caching."""
    file_path = os.path.join(ROOT_DIR, task_name, filename)
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File not found")
    
    return {
        "last_modified": os.path.getmtime(file_path)
    }

@app.get("/api/tasks/{task_name}/data/{filename}")
def get_csv_data(task_name: str, filename: str) -> Dict[str, Any]:
    """Returns parsed CSV data for visualization."""
    file_path = os.path.join(ROOT_DIR, task_name, filename)
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File not found")
    
    try:
        last_modified = os.path.getmtime(file_path)
        df = pd.read_csv(file_path)
        # Handle nan values for JSON serialization
        df = df.where(pd.notnull(df), None)
        
        # Heuristic: Identify feature columns and class column
        # Assuming last column is class, rest are features (numerical)
        columns = df.columns.tolist()
        data = df.to_dict(orient="records")
        
        return {
            "columns": columns,
            "data": data,
            "rowCount": len(df),
            "last_modified": last_modified
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

async def run_pipeline_stream(task_name: str):
    """Generator that runs the pipeline and yields output."""
    task_path = os.path.join(ROOT_DIR, task_name)
    script_path = os.path.join(task_path, "main_pipeline.py")
    
    if not os.path.exists(script_path):
        yield "Error: main_pipeline.py not found in task folder.\n"
        return

    # Use the same python executable that is running this script (assuming venv)
    # Actually, we should use the venv python explicitly if we can locate it, 
    # but since we run uvicorn from venv, sys.executable is correct.
    import sys
    python_exe = sys.executable

    process = await asyncio.create_subprocess_exec(
        python_exe, "-u", "main_pipeline.py",
        cwd=task_path,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.STDOUT
    )

    if process.stdout:
        while True:
            line = await process.stdout.readline()
            if not line:
                break
            # Yield formatted for easy frontend parsing if needed, or just raw text
            yield line.decode()
    
    await process.wait()
    yield f"\nProcess exited with code {process.returncode}\n"

@app.get("/api/tasks/{task_name}/run")
async def run_task(task_name: str):
    """Runs the main_pipeline.py for the task and streams output."""
    return StreamingResponse(run_pipeline_stream(task_name), media_type="text/plain")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
