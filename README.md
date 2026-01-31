# Chemical-Equipment-Parameter-Visualizer-Hybrid-Web-Desktop-App-
# Chemical Equipment Parameter Visualizer

A Hybrid Web + Desktop Application for visualizing chemical equipment parameters.

## Prerequisites

- Python 3.8+
- Node.js & npm

## Structure

- `backend/`: Django REST API
- `web_frontend/`: React Web Application
- `desktop_app/`: PyQt5 Desktop Client

## Setup Instructions

### 1. Backend (Django)

1. Navigate to `backend/`.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run migrations:
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```
4. Start the server:
   ```bash
   python manage.py runserver
   ```
   The API will be available at `http://localhost:8000/`.

### 2. Web Frontend (React)

1. Navigate to `web_frontend/`.
2. Install dependencies:
   ```bash
   npm install
   ```
3. Start the development server:
   ```bash
   npm start
   ```
   Open `http://localhost:3000` in your browser.

### 3. Desktop App (PyQt5)

1. Navigate to `desktop_app/`.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the application:
   ```bash
   python main.py
   ```

## Usage

1. **Upload**: Use the Web or Desktop app to upload a CSV file.
   - Required Columns: `Equipment Name`, `Type`, `Flowrate`, `Pressure`, `Temperature`.
2. **Dashboard**: View summary statistics and charts.
3. **History**: Access the last 5 uploaded datasets.
4. **Report**: Download a PDF summary report.

## Sample Data

A sample CSV file `sample_data.csv` is included in the project root. You can use this file to test the upload functionality.

