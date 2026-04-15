from django.shortcuts import render, redirect
from django.contrib import messages
from .analysis import generate_eda_plots, get_summary_stats, import_csv_to_db, generate_advanced_analytics, get_advanced_stats
import os
import tempfile

def dashboard_home(request):
    plots = generate_eda_plots()
    advanced_charts = generate_advanced_analytics()
    stats = get_summary_stats()
    advanced_stats = get_advanced_stats()
    
    context = {
        'plots': plots,
        'advanced_charts': advanced_charts,
        'stats': stats,
        'advanced_stats': advanced_stats,
    }
    return render(request, 'dashboard/index.html', context)

def upload_csv(request):
    """Handle CSV file upload and import to MongoDB."""
    if request.method == 'POST' and request.FILES.get('csv_file'):
        csv_file = request.FILES['csv_file']
        
        # Validate file extension
        if not csv_file.name.endswith('.csv'):
            messages.error(request, 'Please upload a valid CSV file.')
            return redirect('upload_csv')
        
        try:
            # Save to temp directory (cross-platform)
            temp_dir = tempfile.gettempdir()
            temp_path = os.path.join(temp_dir, csv_file.name)
            
            with open(temp_path, 'wb+') as destination:
                for chunk in csv_file.chunks():
                    destination.write(chunk)
            
            # Import to MongoDB
            record_count = import_csv_to_db(temp_path)
            messages.success(request, f'✓ Successfully imported {record_count} records from {csv_file.name}')
            
            # Clean up temp file
            if os.path.exists(temp_path):
                os.remove(temp_path)
            return redirect('dashboard_home')
            
        except Exception as e:
            messages.error(request, f'Error processing CSV: {str(e)}')
            return redirect('upload_csv')
    
    return render(request, 'dashboard/upload.html')
