"""Utility for loading instruction files for LLM agents."""
import os
from jinja2 import Template

def load_file(filename: str, default: str = "") -> str:
    """
    Load instruction text from a file and render with Jinja2 template variables.

    Args:
        filename: Path to the file to read
        default: Fallback string if file cannot be loaded

    Returns:
        File contents (with template variables rendered) or the default string
    """
    try:
        with open(filename, "r", encoding="utf-8") as f:
            content = f.read()

        # Render Jinja2 template with environment variables
        template = Template(content)
        rendered = template.render(
            project_id=os.getenv("GCP_PROJECT_ID", "your-project-id"),
            dataset=os.getenv("BQ_DATASET_ID", "fraud_detection"),
            table=os.getenv("BQ_CONSOLIDATED_TABLE", "fraud_transactions_all")
        )

        return rendered
    except FileNotFoundError:
        print(f"File not found: {filename}")
    except Exception as e:
        print(f"Failed to load {filename}: {e}")

    return default