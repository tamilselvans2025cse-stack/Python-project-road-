# Road Infrastructure Quality and Maintenance Analysis System

This is a Python-based web application developed using **Django** and **MongoDB** to analyze road infrastructure quality and its correlation with accident rates. The system provides data-driven insights to prioritize maintenance efforts, aligning with **SDG 9** (Industry, Innovation, and Infrastructure) and **SDG 11** (Sustainable Cities and Communities).

## Features
- **Interactive Dashboard**: Powered by **Plotly** for dynamic visualizations.
- **Exploratory Data Analysis (EDA)**: Regional disparities, road condition distributions, and yearly trends.
- **Correlation Studies**: Descriptive analysis of the relationship between maintenance frequency and accident rates.
- **NoSQL Integration**: Uses **MongoDB** for flexible and scalable data storage.
- **SDG Alignment**: Focuses on infrastructure resilience and road safety.

## Tech Stack
- **Backend**: Django 5.x
- **Database**: MongoDB 6.x
- **Data Analysis**: Pandas, NumPy, Statsmodels
- **Visualization**: Plotly, Matplotlib
- **Frontend**: Bootstrap 5, FontAwesome

## Setup Instructions
1. **Install Dependencies**:
   ```bash
   pip install django pymongo pandas plotly matplotlib seaborn statsmodels
   ```
2. **Start MongoDB**:
   Ensure MongoDB is running on `localhost:27017`.
3. **Generate & Seed Data**:
   ```bash
   python generate_data.py
   python seed_mongodb.py
   ```
4. **Run the Application**:
   ```bash
   python manage.py migrate
   python manage.py runserver
   ```

## Project Structure
- `dashboard/`: Main application logic, including views and analysis modules.
- `templates/`: HTML templates for the dashboard.
- `generate_data.py`: Script to generate synthetic road and accident data.
- `seed_mongodb.py`: Script to populate MongoDB with the generated data.
- `road_data.csv`: The generated dataset used for analysis.
