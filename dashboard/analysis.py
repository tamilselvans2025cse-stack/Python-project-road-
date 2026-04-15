import os
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_PATH = os.path.join(BASE_DIR, 'road_data.csv')

def get_data():
    """Load data from CSV. Falls back gracefully if file missing."""
    # Try MongoDB first
    try:
        from pymongo import MongoClient
        client = MongoClient('mongodb://localhost:27017/', serverSelectionTimeoutMS=1500)
        client.server_info()  # triggers fast timeout if not running
        db = client['road_analysis_db']
        collection = db['road_data']
        data = list(collection.find({}, {'_id': 0}))
        if data:
            return pd.DataFrame(data)
    except Exception:
        pass

    # Fallback: load from CSV
    if os.path.exists(CSV_PATH):
        df = pd.read_csv(CSV_PATH)
        # Normalize column names to lowercase
        df.columns = [c.strip().lower().replace(' ', '_') for c in df.columns]
        return df

    raise FileNotFoundError("No data source available (MongoDB offline, CSV not found).")


def _ensure_columns(df):
    """Map common CSV column name variations to expected names."""
    mappings = {
        'state': ['state', 'states', 'state_name'],
        'accident_count': ['accident_count', 'accidents', 'total_accidents', 'num_accidents'],
        'condition': ['condition', 'road_condition', 'road_status'],
        'maintenance_frequency': ['maintenance_frequency', 'maintenance_freq', 'freq_maintenance', 'maintenance'],
        'severity_index': ['severity_index', 'severity', 'accident_severity'],
        'year': ['year', 'yr', 'accident_year'],
    }
    rename = {}
    for target, candidates in mappings.items():
        if target not in df.columns:
            for c in candidates:
                if c in df.columns:
                    rename[c] = target
                    break
    if rename:
        df = df.rename(columns=rename)
    return df


def generate_eda_plots():
    df = get_data()
    df = _ensure_columns(df)

    # Color palette matching dark UI theme
    COLORS = ['#4f46e5', '#ec4899', '#06b6d4', '#f59e0b', '#10b981', '#8b5cf6']

    # 1. Accidents by State
    chart_template = 'plotly_dark'
    chart_layout = {
        'plot_bgcolor': 'rgba(0,0,0,0)',
        'paper_bgcolor': 'rgba(0,0,0,0)',
        'font': {'family': 'Outfit, sans-serif', 'color': '#f8fafc'},
        'showlegend': False,
        'margin': dict(l=20, r=20, t=20, b=60),
        'coloraxis_showscale': False,
        'xaxis': dict(tickangle=-35, showgrid=False),
        'yaxis': dict(showgrid=True, gridcolor='rgba(255,255,255,0.12)'),
    }

    if 'state' in df.columns and 'accident_count' in df.columns:
        state_df = df.groupby('state')['accident_count'].sum().reset_index().sort_values('accident_count', ascending=False).head(15)
        fig1 = px.bar(
            state_df, x='state', y='accident_count',
            color='accident_count',
            color_continuous_scale=[[0, '#4f46e5'], [1, '#ec4899']],
            labels={'accident_count': 'Total Accidents', 'state': 'State'},
            template=chart_template,
        )
        fig1.update_traces(marker=dict(line=dict(color='rgba(255,255,255,0.12)', width=1)))
    else:
        fig1 = go.Figure()
        fig1.add_annotation(text="Data not available", showarrow=False, font=dict(size=16))

    fig1.update_layout(**chart_layout)

    # 2. Road Condition Distribution
    if 'condition' in df.columns:
        cond_df = df['condition'].value_counts().reset_index()
        cond_df.columns = ['condition', 'count']
        fig2 = px.pie(
            cond_df, names='condition', values='count',
            hole=0.45, color_discrete_sequence=COLORS, template=chart_template,
        )
        fig2.update_traces(textposition='outside', textinfo='label+percent', pull=[0.03]*len(cond_df))
    else:
        fig2 = go.Figure()
        fig2.add_annotation(text="Data not available", showarrow=False, font=dict(size=16))

    fig2.update_layout(
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(family='Outfit, sans-serif', color='#f8fafc'),
        showlegend=True,
        margin=dict(l=20, r=20, t=20, b=20),
        coloraxis_showscale=False,
        legend=dict(orientation='h', yanchor='bottom', y=-0.25, xanchor='center', x=0.5, font=dict(color='#cbd5e1')),
        xaxis=dict(showgrid=False),
        yaxis=dict(showgrid=False),
    )

    # 3. Maintenance vs Accidents Correlation
    if 'maintenance_frequency' in df.columns and 'accident_count' in df.columns and 'condition' in df.columns:
        corr_df = df.groupby('condition').agg(
            accident_count=('accident_count', 'mean'),
            maintenance_frequency=('maintenance_frequency', 'mean')
        ).reset_index()
        fig3 = px.scatter(
            corr_df, x='maintenance_frequency', y='accident_count',
            text='condition', color='condition', size='accident_count',
            color_discrete_sequence=COLORS, trendline='ols',
            labels={'maintenance_frequency': 'Maintenance Frequency (per yr)', 'accident_count': 'Avg Accidents'},
            template=chart_template,
        )
        fig3.update_traces(textposition='top center', marker=dict(opacity=0.85, line=dict(color='#ffffff', width=1)))
    else:
        fig3 = go.Figure()
        fig3.add_annotation(text="Data not available", showarrow=False, font=dict(size=16))

    fig3.update_layout(
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(family='Outfit, sans-serif', color='#f8fafc'),
        showlegend=False,
        margin=dict(l=20, r=20, t=20, b=40),
        coloraxis_showscale=False,
        xaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.12)'),
        yaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.12)'),
    )

    # 4. Yearly Trends
    if 'year' in df.columns and 'accident_count' in df.columns:
        yearly = df.groupby('year')['accident_count'].sum().reset_index()
        fig4 = px.line(
            yearly, x='year', y='accident_count', markers=True,
            labels={'accident_count': 'Total Accidents', 'year': 'Year'},
            color_discrete_sequence=['#4f46e5'],
            template=chart_template,
        )
        fig4.update_traces(line=dict(width=3), marker=dict(size=8, color='#ec4899'))
        fig4.add_scatter(
            x=yearly['year'], y=yearly['accident_count'],
            fill='tozeroy', fillcolor='rgba(79,70,229,0.1)',
            line=dict(width=0), showlegend=False,
        )
    else:
        fig4 = go.Figure()
        fig4.add_annotation(text="Data not available", showarrow=False, font=dict(size=16))

    fig4.update_layout(
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(family='Outfit, sans-serif', color='#f8fafc'),
        showlegend=False,
        margin=dict(l=20, r=20, t=20, b=40),
        coloraxis_showscale=False,
        xaxis=dict(showgrid=False, dtick=1),
        yaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.12)'),
    )

    return {
        'state_bar': fig1.to_html(full_html=False, include_plotlyjs='cdn'),
        'condition_pie': fig2.to_html(full_html=False, include_plotlyjs=False),
        'corr_scatter': fig3.to_html(full_html=False, include_plotlyjs=False),
        'yearly_line': fig4.to_html(full_html=False, include_plotlyjs=False),
    }


def get_summary_stats():
    df = get_data()
    df = _ensure_columns(df)

    stats = {
        'total_accidents': 'N/A',
        'avg_severity': 'N/A',
        'most_affected_state': 'N/A',
        'critical_condition': 'Very Poor',
        'total_records': 'N/A',
        'safety_score': 'N/A',
    }

    if 'accident_count' in df.columns:
        stats['total_accidents'] = f"{int(df['accident_count'].sum()):,}"
    if 'severity_index' in df.columns:
        avg_sev = df['severity_index'].mean()
        stats['avg_severity'] = round(avg_sev, 2)
        # Safety score: 10 - avg_severity (inverse of danger)
        stats['safety_score'] = round(10 - avg_sev, 2)
    if 'maintenance_frequency' in df.columns:
        stats['avg_maintenance'] = round(df['maintenance_frequency'].mean(), 2)
    if 'state' in df.columns and 'accident_count' in df.columns:
        stats['most_affected_state'] = df.groupby('state')['accident_count'].sum().idxmax()
    
    stats['total_records'] = len(df)

    return stats


def generate_advanced_analytics():
    """Generate advanced analytical visualizations."""
    df = get_data()
    df = _ensure_columns(df)
    
    COLORS = ['#4f46e5', '#ec4899', '#06b6d4', '#f59e0b', '#10b981', '#8b5cf6']
    chart_template = 'plotly_dark'
    
    base_layout = {
        'plot_bgcolor': 'rgba(0,0,0,0)',
        'paper_bgcolor': 'rgba(0,0,0,0)',
        'font': {'family': 'Outfit, sans-serif', 'color': '#f8fafc'},
    }
    
    charts = {}
    
    # 1. Severity Distribution (Histogram)
    if 'severity_index' in df.columns:
        fig_severity = px.histogram(
            df, x='severity_index', nbins=20,
            title='Accident Severity Distribution',
            labels={'severity_index': 'Severity Index (0-10)'},
            color_discrete_sequence=['#ec4899'], template=chart_template
        )
        fig_severity.update_layout(**base_layout, margin=dict(l=20, r=20, t=20, b=40))
        charts['severity_dist'] = fig_severity.to_html(full_html=False, include_plotlyjs=False)
    
    # 2. Maintenance Impact (Box Plot)
    if 'maintenance_frequency' in df.columns and 'accident_count' in df.columns:
        fig_maint = px.box(
            df, x='maintenance_frequency', y='accident_count',
            title='Accident Reduction vs Maintenance Frequency',
            labels={'maintenance_frequency': 'Maintenance Times/Year', 'accident_count': 'Accidents'},
            color_discrete_sequence=['#06b6d4'], template=chart_template
        )
        fig_maint.update_layout(**base_layout, margin=dict(l=20, r=20, t=20, b=40))
        charts['maint_impact'] = fig_maint.to_html(full_html=False, include_plotlyjs=False)
    
    # 3. Condition Analysis (Violin Plot)
    if 'condition' in df.columns and 'severity_index' in df.columns:
        fig_cond = px.violin(
            df, x='condition', y='severity_index',
            title='Severity by Road Condition',
            color='condition', color_discrete_sequence=COLORS,
            template=chart_template
        )
        fig_cond.update_layout(**base_layout, margin=dict(l=20, r=20, t=20, b=40), showlegend=False)
        charts['condition_violin'] = fig_cond.to_html(full_html=False, include_plotlyjs=False)
    
    # 4. Top 10 Worst Affected States
    if 'state' in df.columns and 'severity_index' in df.columns:
        state_severity = df.groupby('state')['severity_index'].mean().sort_values(ascending=False).head(10)
        fig_worst = px.bar(
            x=state_severity.values, y=state_severity.index,
            orientation='h', title='Top 10 States with Highest Avg Severity',
            labels={'x': 'Avg Severity Index'},
            color=state_severity.values,
            color_continuous_scale='Reds', template=chart_template
        )
        fig_worst.update_layout(**base_layout, margin=dict(l=120, r=20, t=20, b=40))
        charts['worst_states'] = fig_worst.to_html(full_html=False, include_plotlyjs=False)
    
    # 5. Best Performing States (Lowest Severity)
    if 'state' in df.columns and 'severity_index' in df.columns:
        state_safety = df.groupby('state')['severity_index'].mean().sort_values(ascending=True).head(10)
        fig_best = px.bar(
            x=state_safety.values, y=state_safety.index,
            orientation='h', title='Top 10 Safest States (Lowest Severity)',
            labels={'x': 'Avg Severity Index'},
            color=state_safety.values,
            color_continuous_scale='Greens', template=chart_template
        )
        fig_best.update_layout(**base_layout, margin=dict(l=120, r=20, t=20, b=40))
        charts['best_states'] = fig_best.to_html(full_html=False, include_plotlyjs=False)
    
    # 6. 2D Density: Maintenance vs Severity
    if 'maintenance_frequency' in df.columns and 'severity_index' in df.columns:
        fig_2d = px.density_contour(
            df, x='maintenance_frequency', y='severity_index',
            title='Maintenance Frequency vs Severity Density',
            labels={'maintenance_frequency': 'Maintenance/Year', 'severity_index': 'Severity'},
            color_discrete_sequence=['#4f46e5'], template=chart_template
        )
        fig_2d.update_traces(contours_coloring='heatmap')
        fig_2d.update_layout(**base_layout, margin=dict(l=20, r=20, t=20, b=40))
        charts['density_2d'] = fig_2d.to_html(full_html=False, include_plotlyjs=False)
    
    return charts


def get_advanced_stats():
    """Calculate advanced statistical metrics."""
    df = get_data()
    df = _ensure_columns(df)
    
    advanced = {}
    
    try:
        if 'severity_index' in df.columns:
            advanced['severity_std'] = round(df['severity_index'].std(), 2)
            advanced['severity_median'] = round(df['severity_index'].median(), 2)
            advanced['severity_q1'] = round(df['severity_index'].quantile(0.25), 2)
            advanced['severity_q3'] = round(df['severity_index'].quantile(0.75), 2)
        
        if 'accident_count' in df.columns:
            advanced['accidents_std'] = round(df['accident_count'].std(), 2)
            advanced['accidents_median'] = round(df['accident_count'].median(), 2)
        
        if 'maintenance_frequency' in df.columns and 'accident_count' in df.columns:
            corr = df['maintenance_frequency'].corr(df['accident_count'])
            advanced['maintenance_accident_corr'] = round(corr, 3)
        
        if 'condition' in df.columns and 'accident_count' in df.columns:
            condition_accidents = df.groupby('condition')['accident_count'].mean()
            advanced['best_condition'] = condition_accidents.idxmin()
            advanced['worst_condition'] = condition_accidents.idxmax()
        
        return advanced
    except Exception as e:
        return {'error': str(e)}



def import_csv_to_db(csv_path):
    """Import CSV file data into MongoDB."""
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"CSV file not found: {csv_path}")
    
    # Read CSV
    df = pd.read_csv(csv_path)
    df.columns = [c.strip().lower().replace(' ', '_') for c in df.columns]
    
    # Connect to MongoDB
    try:
        from pymongo import MongoClient
        client = MongoClient('mongodb://localhost:27017/', serverSelectionTimeoutMS=2000)
        client.server_info()  # Test connection
        db = client['road_analysis_db']
        collection = db['road_data']
        
        # Convert DataFrame to records and insert
        records = df.to_dict('records')
        result = collection.insert_many(records)
        
        return len(result.inserted_ids)
    except Exception as e:
        raise Exception(f"MongoDB connection failed: {str(e)}")
