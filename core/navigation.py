from django.urls import reverse_lazy 

NAVIGATION = [
    {
        "name": "usecase",
        "url": reverse_lazy('usecase:index'),
        "label": "Usecase",
        "tooltip": "Case Study",
        "color": "5",
        "order": 1,
        "icon": "bullseye",
    },
    
    {
        "name": "business",
        "url": "#",
        "label": "Business",
        "tooltip": "Business",
        "color": "15",
        "order": 2,
        "icon": "briefcase",
    },
    {
        "name": "data",
        "url": reverse_lazy('data'),
        "label": "Data",
        "tooltip": "Data",
        "color": "25",
        "order": 3,
        "icon": "database",
    },
    {
        "name": "activity",
        "url": "#",
        "label": "Activity",
        "tooltip": "Activity",
        "color": "35",
        "order": 4,
        "icon": "activity",
    },
    {
        "name": "census",
        "url": "#",
        "label": "Census",
        "tooltip": "Sociography",
        "color": "45",
        "order": 5,
        "icon": "people",
    },
    {
        "name": "geo",
        "url": "#",
        "label": "Geo",
        "tooltip": "Geography",
        "color": "55",
        "order": 6,
        "icon": "geo",
    },
    {
        "name": "analytics",
        "url": "#",
        "label": "Analytics",
        "tooltip": "Clusters & Analytics",
        "color": "65",
        "order": 7,
        "icon": "speedometer",
    },
    {
        "name": "study",
        "url": "#",
        "label": "Study",
        "tooltip": "Study",
        "color": "85",
        "order": 8,
        "icon": "file-richtext",
    },
    {
        "name": "tasks",
        "url": reverse_lazy('tasks:list'),
        "label": "Tasks",
        "tooltip": "Task Management",
        "color": "95",
        "order": 9,
        "icon": "check2-square",
    },
]


    