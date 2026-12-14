# Fabricator Estimator

A fabrication project estimating, cost tracking, and performance analysis application built with Python and Django.

## About

Fabricator Estimator is designed for small fabrication businesses that manage custom projects involving a variety of materials and production processes.

Drawing on my professional experience in both software engineering and custom fabrication, I developed this application to address challenges I encountered in estimating project costs, establishing consistent pricing, tracking actual production costs, and evaluating estimating accuracy.

The goal is to provide a continuous feedback loop between project estimation, production, and performance analysis, allowing historical project data to inform future estimation methodologies. While some overall financial performance metrics are provided, the primary focus is on estimate accuracy - whether you are on target, above, or below estimated material and labor.

## Live Demo

[Launch Fabricator Estimator](https://fabestimator-1f9d483dffc5.herokuapp.com)

Visitors can launch a demo environment populated with sample catalogues and projects representing a variety of custom fabrication jobs. Each demo user receives an isolated environment in which they can explore the application's features, create and modify estimates, and evaluate historical project performance.

## Key Features

### Reusable Catalogues

- Create and maintain catalogues of materials and production processes.
- Define default unit costs, hourly rates, and pricing multipliers.
- Search and filter catalogue items.
- Reuse catalogue items across multiple project estimates.

### Flexible Project Estimates

- Build project estimates using materials and production processes from existing catalogues.
- Snapshot catalogue values at the estimate-item level, preserving historical data integrity independently of subsequent catalogue updates.
- Override default costs and pricing for individual projects.
- Create one-off estimate items specific to a project.
- Automatically calculate estimated costs, recommended charges, and projected profitability.

### Project Lifecycle and Actual Cost Tracking

- Manage projects through estimation, production, and completion.
- Record actual material costs, production hours, and realized revenue.
- Automatically recalculate project totals and financial performance as actuals are recorded.
- Compare estimated and actual project costs to evaluate estimating accuracy.

### Project-Level Performance Analysis

- Evaluate overall, material, and production labor cost variances.
- Visualize the magnitude and direction of deviations from estimated costs.
- Identify the components of a project that contributed to estimating inaccuracies.
- Compare estimated and realized costs, charges, and profits.

### Aggregate Performance Dashboard

Analyze historical performance across completed projects to identify recurring estimating patterns and opportunities for improvement.

- **Estimating accuracy:** Measure the percentage of completed projects estimated within a defined accuracy threshold.
- **Estimating distribution:** Evaluate the distribution of underestimated, accurately estimated, and overestimated projects across overall costs, materials, and labor.
- **Production analysis:** Compare aggregate estimated and actual production hours.
- **Material cost analysis:** Compare aggregate estimated and actual material expenditures.
- **Financial performance:** Review total revenue, realized costs, realized profits, and profit margins.

Estimating accuracy and profitability are treated as distinct measures of performance. A profitable project is not necessarily an accurately estimated project, and both overestimation and underestimation provide valuable information for improving future estimates.

## Architecture and Design

The application follows a server-rendered Django architecture with lightweight client-side interactivity provided by Alpine.js.

The architecture emphasizes separation of concerns, reusable components, consistent business logic, and maintainability.

### Data Modeling

- Reusable data models represent materials, production processes, projects, and project estimate items.
- Project estimate items maintain independent cost and pricing values, allowing project-specific overrides without modifying catalogue defaults.
- Optional catalogue relationships support both reusable catalogue items and project-specific estimate items.
- User-specific data isolation allows multiple users to maintain independent catalogues and project histories.

### Service Layer

Business logic is organized into reusable services to separate application workflows from request handling and presentation logic.

The service layer is responsible for coordinating operations such as:

- Creating and updating project estimates.
- Managing relationships between catalogue items and project estimate items.
- Recording actual production costs.
- Managing project lifecycle transitions.
- Maintaining consistent project totals and derived financial values.

This approach promotes consistent behavior across application workflows and allows business logic to be tested independently of the user interface.

### Calculations and Aggregation

Calculation and aggregation logic is centralized to maintain consistency across individual estimate items, project summaries, and historical performance reporting.

The application supports multiple levels of analysis:

- Individual material and production process calculations.
- Project-level cost, pricing, and profitability calculations.
- Project-level estimated versus actual performance.
- Aggregate estimating accuracy and financial performance across completed projects.

### Frontend Architecture

The frontend uses Django templates and forms, Bootstrap, and Alpine.js.

Alpine.js provides targeted client-side interactivity for dynamic forms, catalogue filtering, calculation previews, and data visualizations without requiring a separate single-page application.

The application maintains Django as the primary authority for business logic, validation, and data persistence while using client-side functionality to improve the user experience.

Responsive layouts support desktop, tablet, and mobile use.

### Testing and Reliability

Automated tests cover core model logic and service-layer workflows, with an emphasis on calculation accuracy, business rules, and consistent application behavior.

Validation and exception handling are incorporated into application workflows to maintain data integrity and provide meaningful feedback when operations cannot be completed.

## Technology Stack

### Backend

- Python
- Django & Django ORM 

### Frontend

- Django Templates
- Django Forms
- Alpine.js
- Bootstrap
- Bootstrap Icons
- [Bootswatch](https://bootswatch.com/)

### Deployment

- Heroku
- PostgreSQL (production database)
- WhiteNoise
- GitHub-integrated deployment pipeline

### Testing

- Django's built-in testing framework
- Python unittest

## Local Development

Clone the repository:

```bash
git clone <repository-url>
cd estimator
```

Create and activate a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Configure the appropriate Django settings and database connection for your local environment.

Apply database migrations:

```bash
python manage.py migrate
```

Start the development server:

```bash
python manage.py runserver
```

The application will be available at:

http://127.0.0.1:8000/

## Running Tests

Run the automated test suite:

```bash
python manage.py test
```

## Project Background

This application brings together my professional experience in software engineering, engineering management, and custom fabrication.

As a fabrication business owner, I experienced firsthand the challenges of developing consistent estimating methodologies for custom projects involving different materials, production processes, labor requirements, and pricing structures.

Fabricator Estimator was developed as a practical solution to those challenges and as a demonstration of my approach to software engineering: understanding the problem domain, modeling business requirements, developing maintainable application architecture, and delivering software that supports meaningful operational decisions.
