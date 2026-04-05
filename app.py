from flask import Flask, render_template, request, jsonify
import json
import os
import re
import requests
from groq import Groq

app = Flask(__name__)

LANGUAGES_FILE = os.path.join(app.static_folder, 'data', 'languages.json')


def load_languages():
    with open(LANGUAGES_FILE, 'r', encoding='utf-8') as file:
        return json.load(file)


def parse_model_json(content):
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        match = re.search(r'\{[\s\S]*\}', content)
        if not match:
            raise
        return json.loads(match.group(0))


def detect_source_language(text):
    api_key = os.getenv('GROQ_API_KEY')
    if not api_key:
        return 'auto'

    client = Groq(api_key=api_key)
    completion = client.chat.completions.create(
        model='llama-3.3-70b-versatile',
        messages=[
            {
                'role': 'system',
                'content': (
                    'Detect the language of the given text. Return ONLY valid JSON with this exact schema: '
                    '{"detected_source": "<iso_639_1>"}. Use a lowercase two-letter ISO 639-1 code when possible.'
                )
            },
            {
                'role': 'user',
                'content': text
            }
        ],
        temperature=0.0
    )

    content = completion.choices[0].message.content or ''
    payload = parse_model_json(content)
    return (payload.get('detected_source') or 'auto').lower().strip() or 'auto'

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/translate-with-ai')
def translate_with_ai():
    return render_template('translate-ai.html')


@app.route('/api/languages', methods=['GET'])
def get_languages():
    try:
        languages = load_languages()
        return jsonify({'success': True, 'languages': languages})
    except (OSError, json.JSONDecodeError):
        return jsonify({'success': False, 'error': 'Unable to load languages'}), 500

@app.route('/translate', methods=['POST'])
def translate():
    data = request.get_json() or {}
    text = data.get('text', '').strip()
    source_lang = (data.get('source') or 'en').strip().lower()
    target_lang = data.get('target', 'en')
    
    if not text:
        return jsonify({'error': 'No text provided'}), 400

    if source_lang in ('', 'auto'):
        try:
            source_lang = detect_source_language(text)
        except Exception as e:
            return jsonify({'error': f'Language detection failed: {str(e)}'}), 500
    
    try:
        langpair = f"{source_lang}|{target_lang}"
        
        response = requests.get(
            "https://api.mymemory.translated.net/get",
            params={
                "q": text,
                "langpair": langpair
            },
            timeout=5
        )
        
        response.raise_for_status()
        result = response.json()
        
        translated_text = result.get('responseData', {}).get('translatedText', '')
        
        return jsonify({
            'success': True,
            'translatedText': translated_text,
            'source': source_lang,
            'target': target_lang
        })
    
    except requests.exceptions.RequestException as e:
        return jsonify({'error': f'Translation API error: {str(e)}'}), 500


@app.route('/translate-groq', methods=['POST'])
def translate_groq():
    data = request.get_json() or {}
    text = data.get('text', '').strip()
    source_lang = (data.get('source') or '').strip().lower()
    target_lang = (data.get('target') or 'en').strip().lower()

    if not text:
        return jsonify({'error': 'No text provided'}), 400

    if not target_lang:
        return jsonify({'error': 'Target language is required'}), 400

    api_key = os.getenv('GROQ_API_KEY')
    if not api_key:
        return jsonify({'error': 'Missing GROQ_API_KEY environment variable'}), 500

    detected_source = source_lang
    if source_lang in ('', 'auto'):
        detected_source = 'auto'

    system_prompt = (
        'You are a translation engine. Return ONLY valid JSON with this exact schema: '
        '{"detected_source": "<iso_639_1>", "translated_text": "<translation>"}. '
        'Use lowercase two-letter ISO 639-1 for detected_source when possible. '
        'Do not add markdown, comments, or extra keys.'
    )

    user_prompt = (
        f'Text to translate: {text}\n'
        f'Source language hint: {detected_source}\n'
        f'Target language (ISO 639-1): {target_lang}\n'
        'If source language hint is auto, detect the source language first. '
        'Then translate naturally while preserving meaning and tone.'
    )

    try:
        client = Groq(api_key=api_key)
        completion = client.chat.completions.create(
            model='llama-3.3-70b-versatile',
            messages=[
                {'role': 'system', 'content': system_prompt},
                {'role': 'user', 'content': user_prompt}
            ],
            temperature=0.1
        )

        content = completion.choices[0].message.content or ''
        payload = parse_model_json(content)

        translated_text = (payload.get('translated_text') or '').strip()
        final_source = (payload.get('detected_source') or source_lang or 'auto').lower().strip()

        if not translated_text:
            return jsonify({'error': 'Groq returned an empty translation'}), 502

        return jsonify({
            'success': True,
            'translatedText': translated_text,
            'source': final_source,
            'target': target_lang
        })

    except json.JSONDecodeError:
        return jsonify({'error': 'Invalid response format from Groq'}), 502
    except Exception as e:
        return jsonify({'error': f'Groq translation error: {str(e)}'}), 500

if __name__ == '__main__':
    app.run(debug=True)
