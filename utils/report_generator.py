from jinja2 import Environment, FileSystemLoader
import os

def generate_html_report(ranked_candidates: list, jd_json: dict) -> str:
    """Generates an HTML report from a Jinja2 template."""
    # Absolute path to templates directory
    template_dir = os.path.join(os.path.dirname(__file__), "..", "templates")
    env = Environment(loader=FileSystemLoader(template_dir))
    template = env.get_template("report_template.html")
    
    # Render the template with data
    html_content = template.render(
        candidates=ranked_candidates,
        jd=jd_json
    )
    
    # Save to outputs
    output_dir = os.path.join(os.path.dirname(__file__), "..", "outputs")
    os.makedirs(output_dir, exist_ok=True)
    output_file = os.path.join(output_dir, "shortlist_report.html")
    
    with open(output_file, "w", encoding="utf-8") as f:
        f.write(html_content)
        
    return html_content
