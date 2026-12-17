from pathlib import Path

import pandas as pd
from jinja2 import Environment

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport"
      content="width=device-width, initial-scale=1">
<title>{{ title }}</title>
<style>
body {
    font-family: Arial, sans-serif;
    color: #1e293b;
    background: #f8fafc;
    margin: 0;
    line-height: 1.6;
}
main {
    max-width: 1200px;
    margin: auto;
    padding: 32px;
}
header {
    border-bottom: 3px solid #0f766e;
    padding-bottom: 20px;
}
section {
    background: white;
    padding: 24px;
    margin-top: 24px;
    border: 1px solid #e2e8f0;
    border-radius: 8px;
}
h1, h2, h3 {
    color: #134e4a;
}
.table-container {
    overflow-x: auto;
}
table {
    border-collapse: collapse;
    width: 100%;
    font-size: 13px;
}
th, td {
    padding: 8px 12px;
    border-bottom: 1px solid #e2e8f0;
    text-align: left;
}
th {
    background: #f1f5f9;
}
img {
    max-width: 100%;
    height: auto;
}
figure {
    margin: 24px 0;
}
figcaption {
    color: #64748b;
    font-size: 13px;
}
footer {
    color: #64748b;
    font-size: 12px;
    margin-top: 30px;
}
@media print {
    body { background: white; }
    section { break-inside: avoid; }
}
</style>
</head>
<body>
<main>
<header>
    <h1>{{ title }}</h1>
    <p>MedRegEval Research Evaluation Report</p>
    <p>Generated: {{ generated_at }}</p>
</header>

<section>
    <h2>Evaluation overview</h2>
    <p>Observed cases: {{ n_cases }}</p>
    <p>Methods: {{ methods }}</p>
    <p>Anatomical labels: {{ labels }}</p>
    <p>Baseline: {{ baseline }}</p>
</section>

{% for heading, table in tables %}
<section>
    <h2>{{ heading }}</h2>
    <div class="table-container">
        {{ table | safe }}
    </div>
</section>
{% endfor %}

<section>
    <h2>Quantitative and qualitative figures</h2>
    {% for figure in figures %}
    <figure>
        <img src="{{ figure.path }}"
             alt="{{ figure.title }}">
        <figcaption>{{ figure.title }}</figcaption>
    </figure>
    {% endfor %}
</section>

<section>
    <h2>Statistical methodology and limitations</h2>
    <p>
        Comparisons use common valid cases separately
        for each anatomical label and metric.
    </p>
    <p>
        Confidence intervals use percentile bootstrap
        resampling of case-level observations.
    </p>
    <p>
        Pairwise comparisons use two-sided Wilcoxon
        signed-rank tests with Holm correction.
    </p>
    <p>
        Statistical significance does not establish
        clinical importance or causal superiority.
    </p>
    <p>
        Missing and undefined observations are excluded
        from matched analysis and reported separately.
    </p>
    <p>
        Case-level inference assumes independent
        evaluation units. Repeated observations from
        the same patient require additional analysis.
    </p>
</section>

<footer>
    Generated using MedRegEval.
    Research use only. Not a clinical diagnostic tool.
</footer>
</main>
</body>
</html>
"""


def format_table(data: pd.DataFrame) -> str:
    """Convert a dataframe into an escaped HTML table."""

    if data.empty:
        return "<p>No available results.</p>"

    return data.to_html(
        index=False,
        escape=True,
        border=0,
        na_rep="Undefined",
        float_format=lambda value: f"{value:.5g}",
    )


def generate_research_report(
    output_directory: str | Path,
    title: str,
    metadata: dict,
    tables: dict[str, pd.DataFrame],
    figures: list[Path],
) -> tuple[Path, Path]:
    """Generate HTML and Markdown research reports."""

    output = Path(output_directory)

    output.mkdir(
        parents=True,
        exist_ok=True,
    )

    figure_entries = [
        {
            "path": path.relative_to(output).as_posix(),
            "title": path.stem.replace("_", " "),
        }
        for path in figures
        if path.suffix.lower() == ".png"
    ]

    environment = Environment(autoescape=True)

    template = environment.from_string(HTML_TEMPLATE)

    html = template.render(
        title=title,
        generated_at=metadata["generated_at"],
        n_cases=metadata["n_cases"],
        methods=", ".join(metadata["methods"]),
        labels=", ".join(metadata["labels"]),
        baseline=metadata["baseline"],
        tables=[(heading, format_table(table)) for heading, table in tables.items()],
        figures=figure_entries,
    )

    html_path = output / "research_report.html"

    html_path.write_text(
        html,
        encoding="utf-8",
    )

    markdown = [
        f"# {title}",
        "",
        "Generated using MedRegEval.",
        "",
        f"Observed cases: {metadata['n_cases']}",
        f"Baseline: {metadata['baseline']}",
        "",
    ]

    for heading, table in tables.items():
        markdown.extend(
            [
                f"## {heading}",
                "",
                (
                    table.to_markdown(
                        index=False,
                        floatfmt=".5g",
                    )
                    if not table.empty
                    else "No available results."
                ),
                "",
            ]
        )

    markdown.extend(
        [
            "## Figures",
            "",
        ]
    )

    for figure in figure_entries:
        markdown.append(f"![{figure['title']}]({figure['path']})")

    markdown.extend(
        [
            "",
            "## Limitations",
            "",
            "Comparisons use matched valid cases.",
            "Statistical tests are exploratory.",
            "Research use only.",
        ]
    )

    markdown_path = output / "research_report.md"

    markdown_path.write_text(
        "\n".join(markdown),
        encoding="utf-8",
    )

    return html_path, markdown_path
