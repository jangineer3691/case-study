from django.shortcuts import render
from django.views.generic import DetailView
from django.shortcuts import get_object_or_404
from django.contrib import messages


import os
from pathlib import Path
import plotly.express as px
import numpy as np
import pandas as pd

from pprint import pprint as pp

from .models import Dataset
from .services.loader import Loader
from . import utils

from utils.graphs import render_graph
 


class DatasetListView(DetailView):
    template_name = "grid.html"
    context_object_name = "datasets"
    model = Dataset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['datasets'] = Dataset.objects.all()
        return context

# Create your views here.
class DatasetDetailView(DetailView):
    template_name = "dataset.html"
    context_object_name = "dataset"
    model = Dataset


    def setup(self, request, *args, **kwargs):
        super().setup(request, *args, **kwargs)
        self.dataset = get_object_or_404(Dataset, pk=kwargs.get('pk'))
        self.object = self.dataset
        self.path = None

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Datasource'
        context['subtitle'] = self.object.name
        context['meta_data'] = self.object._meta
        
        context['datasets'] = Dataset.objects.all()
        context['pk'] = self.object.pk
        

        try:
            path = Loader.download(self.object)
            messages.success(self.request, f"Dataset loaded successfully to cache.")
            context['path'] = path
            print(path)
            #context['treemap'] = Visualizer.render(treemap)

            size = os.path.getsize(path)
            root = path
            version = utils.get_version(path)
            print(f"version: {version}")
            
           
            
            filetree = utils.build_filetree(path)
            directories = utils.get_directories_from_tree(filetree)
            files = utils.get_files_from_tree(filetree)
            file_types = files.where(files['meta'] == False).groupby('extension').size().sort_values(ascending=False)
            
            files_count, dirs_count = utils.count_files_and_directories(filetree)
            categorized_files = utils.categorize_files_by_extension(filetree)
            grouped_files = utils.group_files_by_parent(filetree)

            file_bar = render_graph(file_types.values, file_types.index)
            treemap = utils.build_treemap(path)
        
            context.update({
                'size': size,
                'root': root,
                'version': version,
                'directories': directories,
                'files': files,
                'dirs_count': dirs_count,
                'files_count': files_count,
                'files_by_extension': categorized_files,
                'grouped_files': grouped_files,
                'filetree': filetree,
                'treemap': render_graph(treemap),
                'file_bar': render_graph(file_bar),
                
            })
        except Exception as e:
            path = None
            print(f"Error loading dataset: {e}")
            messages.error(self.request, f"Error loading dataset: {e}") 
        # path = Loader.load(self.object)
        
        
        
        
        return context


class DatasetFileView(DetailView):
    template_name = 'file.html'
    context_object_name = "dataset"
    title = "File"
    model = Dataset

    def get_missing_plot(self,df):
        missing = df.isna().mean().sort_values(ascending=False)
        missing[missing > 0].head(30)
        m = missing[missing > 0].head(20).sort_values()

        fig = px.bar(
            x=m.values,
            y=m.index,
            orientation="h",
            labels={"x": "Missing Rate", "y": "Feature"},
        )
        fig.update_xaxes(tickformat=".0%")
        return fig
    
    def split_columns(self,df):
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        categorical_cols = df.select_dtypes(include=["object", "category", "bool"]).columns.tolist()
        datetime_cols = []
        for col in df.columns:
            if "date" in col.lower() or "time" in col.lower():
                datetime_cols.append(col)
        return numeric_cols, categorical_cols, datetime_cols


    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Get file path from query parameter
        file_path = self.request.GET.get('path', '')

        root_path = Path(Loader.download(self.object))
        file_full_path = root_path / file_path
        
        # Security check
        if not str(file_full_path.resolve()).startswith(str(root_path.resolve())):
            context['error'] = 'Invalid file path'
            return context
        
        if not file_full_path.exists():
            context['error'] = 'File not found'
            return context
        
        # File info
        context['file_name'] = file_full_path.name
        context['file_size'] = file_full_path.stat().st_size
        context['file_path'] = file_path
        context['root_path'] = root_path
        context['file_extension'] = file_full_path.suffix.lower()
        
        
        context['dataset_id'] = self.object.pk
        context['title'] = self.title
        # Read file content
        try:
            with open(file_full_path, 'r', encoding='utf-8') as f:
                context['content'] = f.read()
        except:
            context['content'] = '[Binary file - cannot display]'

        if context['file_extension'] == '.csv':
            try:
                df = pd.read_csv(file_full_path)
                summary = pd.DataFrame({
                    "count": df.count(),
                    "missing_count": df.isna().sum(),
                    "missing_pct": df.isna().mean().mul(100).round(2),
                    "unique": df.nunique(dropna=True),
                })
                summary = summary.join(df.describe(include="all").T[["top", "freq"]], how="left")
                context['data'] = df
                context['description'] = pd.DataFrame.describe(df, include='all').T
                context['summary'] = summary
                context['duplicates'] = int(df.duplicated().sum())
                missing = df.isna().mean().sort_values(ascending=False)
                context['missing_plot'] = render_graph(self.get_missing_plot(df))

            except Exception as e:
                context['data'] = None

        pp(context['duplicates'])
        return context



