# How to Run KJ-QMT

## Quick Start Guide

### Option 1: Web Interface (Recommended)

#### Step 1: Start the Backend Server

Open a terminal and run:

```bash
cd "/Users/kanishkjain/New Volume/Qualitas"
python -m api_server.api_main
```

Or using uvicorn directly:

```bash
cd "/Users/kanishkjain/New Volume/Qualitas"
uvicorn api_server.api_main:app --reload --host 127.0.0.1 --port 8000
```

The backend will be available at: `http://127.0.0.1:8000`

#### Step 2: Start the Frontend Server

Open a **new terminal** and run:

```bash
cd "/Users/kanishkjain/New Volume/Qualitas/frontend"
npm install  # Only needed first time
npm run dev
```

The frontend will be available at: `http://localhost:5173`

#### Step 3: Use the Web Interface

1. Open your browser and go to `http://localhost:5173`
2. Enter your project directory path or upload files
3. Click "Run Analysis"
4. Download the generated CSV reports

---

### Option 2: Command Line Interface

Run the main analyzer script:

```bash
cd "/Users/kanishkjain/New Volume/Qualitas"
python code_analyzer.py
```

Follow the interactive prompts to:
- Enter project directory path
- Specify folders to ignore
- Set output directory for reports

---

### Option 3: Streamlit Interface

Run the Streamlit app:

```bash
cd "/Users/kanishkjain/New Volume/Qualitas"
streamlit run streamlit_app.py
```

Access at: `http://localhost:8501`

---

## Prerequisites

### Python Dependencies

Install required packages:

```bash
pip install fastapi uvicorn python-multipart python-dotenv streamlit
```

### Node.js Dependencies

For the frontend:

```bash
cd frontend
npm install
```

---

## Configuration (Optional)

### Backend Configuration

Create `api_server/.env`:

```env
PORT=8000
HOST=127.0.0.1
CORS_ALLOW_ORIGINS=http://localhost:5173,http://localhost:3000
RELOAD=True
```

### Frontend Configuration

Create `frontend/.env`:

```env
VITE_API_BASE=http://127.0.0.1:8000
```

---

## Troubleshooting

### Import Errors

If you get import errors, make sure you're running from the project root:

```bash
cd "/Users/kanishkjain/New Volume/Qualitas"
```

### Port Already in Use

If port 8000 is already in use, change it in `api_server/.env` or use:

```bash
uvicorn api_server.api_main:app --port 8001
```

### Frontend Can't Connect to Backend

1. Make sure the backend is running
2. Check `frontend/.env` has the correct `VITE_API_BASE`
3. Restart the frontend after changing `.env`

---

## API Testing

Test the API directly with curl:

```bash
curl -X POST "http://127.0.0.1:8000/api/analyze/" \
  -F "project_dir=/path/to/your/project" \
  -F "ignore_dirs=node_modules,dist" \
  -F "output_dir=reports"
```

---

## Example Workflow

1. **Start Backend** (Terminal 1):
   ```bash
   cd "/Users/kanishkjain/New Volume/Qualitas"
   uvicorn api_server.api_main:app --reload
   ```

2. **Start Frontend** (Terminal 2):
   ```bash
   cd "/Users/kanishkjain/New Volume/Qualitas/frontend"
   npm run dev
   ```

3. **Open Browser**: Go to `http://localhost:5173`

4. **Analyze Code**: Enter project path and click "Run Analysis"

5. **Download Reports**: CSV files will be generated in the specified output directory

