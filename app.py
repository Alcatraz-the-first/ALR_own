import os
import subprocess
from flask import Flask, request, render_template_string

app = Flask(__name__)

# This is the "minimum CSS" webpage, embedded as a string.
HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Elliptic Curve Order Finder</title>
    <style>
        body { font-family: sans-serif; margin: 2em; background: #f4f4f4; }
        h2 { color: #333; }
        form { background: #fff; padding: 20px; border-radius: 8px; box-shadow: 0 2px 5px rgba(0,0,0,0.1); }
        div { margin-bottom: 15px; }
        label { display: block; margin-bottom: 5px; font-weight: bold; }
        input[type="text"], input[type="number"] { width: 95%; padding: 8px; border: 1px solid #ccc; border-radius: 4px; }
        input[type="submit"] { background: #007bff; color: white; padding: 10px 15px; border: none; border-radius: 4px; cursor: pointer; }
        pre { background: #333; color: #eee; padding: 15px; border-radius: 4px; white-space: pre-wrap; word-wrap: break-word; }
    </style>
    <script>
        function updateForm() {
            var choice = document.getElementById('Choice_of_Coeff').value;
            var coeffInputs = document.getElementById('coeff_inputs');
            if (choice == '0') {
                coeffInputs.style.display = 'block';
            } else {
                coeffInputs.style.display = 'none';
            }
        }
    </script>
</head>
<body onload="updateForm()">
    <h2>Elliptic Curve Order Finder</h2>
    # <p>Run <code>find_Curve_Order.py</code> in your browser.</p>
    
    <form action="/run" method="post">
        <div>
            <label for="Base_Field">Base Field (p):</label>
            <input type="text" id="Base_Field" name="Base_Field" required>
        </div>
        <div>
            <label for="Degree">Degree (n):</label>
            <input type="number" id="Degree" name="Degree" value="1" required>
        </div>
        <div>
            <label for="Choice_of_Coeff">Choice of Coeff:</label>
            <select id="Choice_of_Coeff" name="Choice_of_Coeff" onchange="updateForm()">
                <option value="0">0: From Command Line</option>
                <option value="1">1: Random</option>
            </select>
        </div>
        
        <div id="coeff_inputs">
            <p><strong>Enter Coefficients (required if Choice is 0):</strong></p>
            <div>
                <label for="Coeff_a1">Coeff_a1:</label>
                <input type="text" id="Coeff_a1" name="Coeff_a1" value="0">
            </div>
            <div>
                <label for="Coeff_a2">Coeff_a2:</label>
                <input type="text" id="Coeff_a2" name="Coeff_a2" value="0">
            </div>
            <div>
                <label for="Coeff_a3">Coeff_a3:</label>
                <input type="text" id="Coeff_a3" name="Coeff_a3" value="0">
            </div>
            <div>
                <label for="Coeff_a4">Coeff_a4:</label>
                <input type="text" id="Coeff_a4" name="Coeff_a4" value="0">
            </div>
            <div>
                <label for="Coeff_a6">Coeff_a6:</label>
                <input type="text" id="Coeff_a6" name="Coeff_a6" value="0">
            </div>
        </div>
        
        <input type="submit" value="Calculate Curve Order">
    </form>
    
    {% if output %}
    <h3>Output:</h3>
    <pre>{{ output }}</pre>
    {% endif %}
    {% if error %}
    <h3>Error:</h3>
    <pre>{{ error }}</pre>
    {% endif %}
    
</body>
</html>
"""

# Route for the main page (GET request)
@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

# Route to handle the form submission (POST request)
@app.route('/run', methods=['POST'])
def run_script():
    try:
        # Get all the form data
        base_field = request.form['Base_Field']
        degree = request.form['Degree']
        choice = request.form['Choice_of_Coeff']

        # Build the command to run
        cmd = ['sage', 'find_Curve_Order.py', base_field, degree, choice]

        # Add coefficients only if choice is 0
        if choice == '0':
            cmd.extend([
                request.form['Coeff_a1'],
                request.form['Coeff_a2'],
                request.form['Coeff_a3'],
                request.form['Coeff_a4'],
                request.form['Coeff_a6'],
            ])

        # Run the command
        # !! See the "Major Caveat" section below about this timeout !!
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=120  # 120 second timeout
        )

        # Return the HTML template, now with the output
        return render_template_string(
            HTML_TEMPLATE,
            output=result.stdout,
            error=result.stderr
        )

    except subprocess.TimeoutExpired:
        return render_template_string(
            HTML_TEMPLATE,
            error="Calculation timed out after 120 seconds. This service is not for long-running jobs."
        )
    except Exception as e:
        return render_template_string(HTML_TEMPLATE, error=str(e))

# This makes the app runnable
if __name__ == '__main__':
    # Get port from environment variable, default to 8080
    port = int(os.environ.get('PORT', 8080))
    # Run the app, accessible from outside the container
    app.run(host='0.0.0.0', port=port)