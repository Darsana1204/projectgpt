
from flask import Flask, render_template, request
from openai import OpenAI
from dotenv import load_dotenv
import os
import json

from data.components import components

print("RUNNING THIS APP.PY")
print(__file__)

app = Flask(__name__)
load_dotenv()

client = OpenAI(
    api_key=os.getenv("OPENROUTER_API_KEY"),
    base_url="https://openrouter.ai/api/v1"
)

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/components")
def components_page():
    return render_template(
        "components.html",
        components=components
    )



@app.route("/project/<name>")
def project(name):
    return render_template("project.html", name=name)


@app.route("/component/<name>")
def component(name):
    return render_template("component.html", name=name)


@app.route("/about")
def about():
    return render_template("about.html")

@app.route("/generate", methods=["POST"])
def generate():

    selected = request.form.getlist("components")

    prompt = f"""
You are an expert Electronics Engineer and Arduino Developer.

The user currently owns ONLY these components:
{", ".join(selected)}

Recommend ONE best project and FOUR alternatives.

Return ONLY valid JSON in this format:

{{
    "recommended_project": {{
        "project_name":"",
        "aim":"",
        "difficulty":"",
        "estimated_time":"",
        "compatibility":"",
        "components_used":[],
        "additional_components_required":[],
        "connections":[],
        "arduino_code":"",
        "working":"",
        "applications":[],
        "notes":""
    }},
    "alternative_projects":[
        {{
            "project_name":"",
            "difficulty":"",
            "estimated_time":"",
            "compatibility":"",
            "reason":""
        }},
        {{
            "project_name":"",
            "difficulty":"",
            "estimated_time":"",
            "compatibility":"",
            "reason":""
        }},
        {{
            "project_name":"",
            "difficulty":"",
            "estimated_time":"",
            "compatibility":"",
            "reason":""
        }},
        {{
            "project_name":"",
            "difficulty":"",
            "estimated_time":"",
            "compatibility":"",
            "reason":""
        }}
    ]
}}
"""

    response = client.chat.completions.create(
        model="nvidia/nemotron-3-super-120b-a12b:free",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    text = response.choices[0].message.content
    text = text.replace("```json", "").replace("```", "").strip()

    start = text.find("{")
    end = text.rfind("}") + 1
    text = text[start:end]

    data = json.loads(text)
    print("\n========== PARSED JSON ==========")
    print(json.dumps(data, indent=4))
    print("=================================\n")

    return render_template(
        "generated_project.html",
        recommended=data["recommended_project"],
        alternatives=data["alternative_projects"],
        selected_components=",".join(selected)
    )


@app.route("/project-details", methods=["POST"])
def project_details():

    project_name = request.form.get("project_name")
    selected_components = request.form.get("selected_components")

    prompt = f"""
You are an Electronics Engineer.

Generate COMPLETE details for this project.

Project Name:
{project_name}

Available Components:
{selected_components}

Return ONLY valid JSON.

{{
    "project_name":"",
    "aim":"",
    "difficulty":"",
    "estimated_time":"",
    "compatibility":"",
    "components_used":[],
    "additional_components_required":[],
    "connections":[],
    "arduino_code":"",
    "working":"",
    "applications":[],
    "notes":""
}}
"""

    response = client.chat.completions.create(
        model="nvidia/nemotron-3-super-120b-a12b:free",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    text = response.choices[0].message.content
    text = text.replace("```json", "").replace("```", "").strip()

    start = text.find("{")
    end = text.rfind("}") + 1
    text = text[start:end]

    project = json.loads(text)

    return render_template(
        "project_details.html",
        project=project
    )

if __name__ == "__main__":
    app.run(debug=True)