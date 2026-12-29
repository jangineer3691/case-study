CRISP = {
    "name": "crisp-dm",
    "title": "Cross-Industry Standard Process for Data Mining",
    "kind": "data",
    "description": "CRISP-DM (Cross-Industry Standard Process for Data Mining) is a process model for data mining projects.",
    "cycle": True,
    "phases": [
        {
            "name": "Business Understanding",
            "description": "Understand the business objectives and requirements.",
            "number": 1,
            "activities": [
                {
                    "name": "Context Analysis",
                    "kind": "analysis",
                    "description": "Identify and define the business objectives and requirements for the data mining project."
                },
                {
                    "name": "Requirement Analysis",
                    "kind": "analysis",
                    "description": "Identify and define the business objectives and requirements for the data mining project."
                },
                {
                    "name": "Project Planning",
                    "kind": "plan",
                    "description": "Structure the project plan and schedule activitiesfor the data mining project."
                },
                {
                    "name": "Concept Planning",
                    "kind": "plan",
                    "description": "Define conceptual model for the data mining project realization."
                },
            ]
        },
        {
            "name": "Data Understanding",
            "description": "Collect and explore the data to understand its characteristics.",
            "number": 2,
            "activities": [
                {
                    "name": "Quality Analysis",
                    "kind": "research",
                    "description": "Collect the initial data and explore it to understand its characteristics."
                },
                {
                    "name": "Descriptive Statistics",
                    "kind": "analysis",
                    "description": "Collect the initial data and explore it to understand its characteristics."
                },
                {
                    "name": "Data Exploration",
                    "kind": "analysis",
                    "description": "Collect the initial data and explore it to understand its characteristics."
                },

            ]
        },
        {
            "name": "Data Preparation",
            "description": "Prepare the data for modeling, including cleaning and transformation.",
            "number": 3,
            "activities": [
                {
                    "name": "Preprocessing",
                    "kind": "prep",
                    "description": "Clean and transform the data to prepare it for modeling."
                },
                {
                    "name": "Feature Engineering",
                    "kind": "prep",
                    "description": "Extract and create new features from the data to improve model performance."
                }

            ]
        },
        {
            "name": "Modeling",
            "description": "Select and apply modeling techniques to the prepared data to extract insights.",
            "number": 4,
            "activities": [
                {
                    "name": "Principal Component Analysis",
                    "kind": "analysis",
                    "description": "Reduce the complexity of the data and the modeling process to improve model performance."
                },
                {
                    "name": "Cluster Analysis",
                    "kind": "analysis",
                    "description": "Reduce the complexity of the data and the modeling process to improve model performance."
                },

            ]
        },
        {
            "name": "Evaluation",
            "description": "Compare models and evaluate the model to ensure it meets business objectives.",
            "number": 5,
            "activities": [
                {
                    "name": "Performance Evaluation",
                    "kind": "analysis",
                    "description": "Evaluate the performance metrics of the model to ensure it meets the desired objectives."
                },
                {
                    "name": "Interpretation",
                    "kind": "analysis",
                    "description": "Interpret the model results to understand the insights derived from the data."
                },
                {
                    "name": "Critical Examination",
                    "kind": "analysis",
                    "description": "Critically examine the model and its results to identify potential issues and areas for improvement."
                },
            ]
        },
        {
            "name": "Deployment",
            "description": "Deploy the model into the operational environment.",
            "number": 6,
            "activities": [
                {
                    "name": "Documentation",
                    "kind": "analysis",
                    "description": "Document results and artifacts."
                },
                {
                    "name": "Facit",
                    "kind": "analysis",
                    "description": "Validate the model to ensure it generalizes well to unseen data."
                },
                {
                    "name": "Monitoring",
                    "kind": "analysis",
                    "description": "Monitor the deployed models to continuously assess their performance and detect any issues."
                }
            ]
        }
    ]
}