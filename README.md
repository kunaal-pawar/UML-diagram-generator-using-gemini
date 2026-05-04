# UML Diagram Generator (NLP Powered)

A modern, robust web application that converts natural language requirements into professional UML diagrams. It uses an advanced, hybrid NLP-powered engine (powered by spaCy) to extract structured entities, relationships, actors, and flows to generate high-quality diagrams using PlantUML.

## Features

- **10 Major UML Diagrams Generated:**
  1. Class Diagram
  2. Use Case Diagram
  3. Sequence Diagram
  4. Activity Diagram
  5. State Diagram
  6. Component Diagram
  7. Deployment Diagram
  8. Object Diagram
  9. Package Diagram
  10. Communication Diagram

- **Hybrid NLP Engine:**
  - Uses `spaCy` (`en_core_web_sm`) for POS tagging, dependency parsing, and Subject-Verb-Object (SVO) extraction.
  - Robust regex fallback for precise pattern matching.
  - Generates a fully structured Intermediate Representation (IR).

- **Validation Layer & Confidence Scoring:**
  - Entities and relationships are automatically deduplicated (handling singular/plural forms).
  - Validation ensures no orphan relationships or empty classes.
  - Confidence scores are calculated for extracted classes, providing insight into the quality of the extraction.

- **PlantUML Integration:**
  - Replaced hardcoded SVG generation with standard PlantUML text syntax.
  - Client-side rendering leverages PlantUML servers, supporting beautiful syntax highlighting, layout manipulation, and direct SVG/PNG generation.
  - Allows viewing and copying the generated PlantUML source code for external usage.

## Architecture

```text
UmL/
├── backend/
│   ├── app.py                    # Flask application entry point
│   ├── controllers/              # API Route handlers 
│   ├── services/                 # Business logic & Pipeline Orchestration
│   ├── parsers/                  # Extraction Logic (NLP Engine, Class, Actor, Flow, Relationship)
│   ├── validators/               # Pre-generation cleanup and deduplication
│   ├── generators/               # PlantUML Syntax generators for all diagrams
│   ├── models/                   # Dataclasses defining the UML Intermediate Representation
│   └── utils/                    # Text preprocessing and PlantUML encoders
├── frontend/
│   ├── index.html                # Main UI
│   ├── style.css                 # Advanced CSS styling
│   └── script.js                 # API interactions, UI states, and PlantUML rendering
├── requirements.txt              # Project dependencies
└── README.md                     # This file
```

## Installation & Setup

### Prerequisites
- Python 3.8 or higher
- Node.js (optional, if you plan to extend frontend asset bundling in the future)

### Step 1: Install Dependencies

Navigate to the project root and install the required Python packages:

```bash
cd /path/to/UmL
pip install -r requirements.txt
```

### Step 2: Download the spaCy Language Model

The NLP engine requires the small English core web model from spaCy to parse sentences effectively:

```bash
python -m spacy download en_core_web_sm
```

### Step 3: Run the Application

Navigate to the backend directory and start the Flask server.
*Note: We recommend running it on an alternative port (e.g., 5001) if port 5000 is occupied by MacOS services (like Airplay Receiver).*

```bash
cd backend
PORT=5001 python app.py
```

### Step 4: Access the Application

Open your browser and navigate to:
```
http://localhost:5001
```

## Usage

1. **Enter Requirements:** Type or paste your software requirements in the text area OR upload a `.txt` file. You can also click "Load Example" to test the system.
2. **Generate:** Click the **Generate UML Diagrams** button. The NLP pipeline will analyze the text, extract the necessary context, and render visual flowcharts.
3. **Explore Diagrams:** Use the top tabs to switch between the 10 different diagram types.
4. **Source vs Diagram View:** Click the `Source` button on the diagram toolbar to inspect the generated PlantUML code. You can easily copy it to your clipboard.
5. **Download:** You can download the `.puml` source files for any individual diagram or all diagrams using the download buttons.

## Extensibility

This system is built using a clean interface-driven architecture:
1. **Extend Models (`models/uml_models.py`):** Add new UML elements.
2. **Upgrade NLP (`parsers/`):** Introduce new parsing strategies inside the respective parser files (e.g., refining `flow_parser.py` for complex decision trees).
3. **Override Visuals (`generators/`):** Update `base_generator.py` to change global diagram styling schemas (`skinparam`s).

## Technology Stack

- **Backend:** Python (Flask), spaCy (NLP)
- **Frontend:** HTML5, CSS3, JavaScript (ES6+)
- **Diagrams:** PlantUML (Server-side encoding, Client-side fetching)

## License
MIT License
