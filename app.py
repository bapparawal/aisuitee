from flask import Flask, request, jsonify, send_from_directory, render_template, redirect, url_for
from docx2pdf import convert
import os

app = Flask(__name__, template_folder='.', static_folder='static')
UPLOAD_FOLDER = 'uploads'
CONVERTED_FOLDER = 'converted'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(CONVERTED_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['CONVERTED_FOLDER'] = CONVERTED_FOLDER

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/doc-to-pdf')
def doc_to_pdf_page():
    return render_template('templates/doc-to-pdf.html')

@app.route('/convert/doc-to-pdf', methods=['POST'])
def doc_to_pdf():
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
    if file and file.filename.endswith(('.doc', '.docx')):
        filename = file.filename
        upload_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(upload_path)

        try:
            # Convert the file
            output_filename = os.path.splitext(filename)[0] + '.pdf'
            output_path = os.path.join(app.config['CONVERTED_FOLDER'], output_filename)
            convert(upload_path, output_path)
            return jsonify({'message': 'File converted successfully', 'download_url': f'/download/{output_filename}'}), 200
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    else:
        return jsonify({'error': 'Invalid file type. Please upload a .doc or .docx file.'}), 400

@app.route('/download/<filename>')
def download_file(filename):
    return send_from_directory(app.config['CONVERTED_FOLDER'], filename, as_attachment=True)


if __name__ == '__main__':
    app.run(debug=True)
