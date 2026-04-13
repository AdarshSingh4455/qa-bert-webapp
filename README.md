# BERT Question Answering Web Application

A modern, production-ready Question Answering system powered by BERT and RoBERTa models using Flask and Transformers.

## Features

- **Advanced QA Model**: Uses pre-trained RoBERTa-base (SQuAD 2.0 optimized) for accurate answer extraction
- **Modern UI**: Beautiful, responsive web interface built with Bootstrap 5
- **Real-time Processing**: GPU-accelerated inference for fast responses
- **Batch Processing**: Handle multiple questions in a single request
- **RESTful API**: Easy integration with external applications
- **Production Ready**: Error handling, logging, and performance optimization
- **Privacy First**: All processing happens locally, no external data sharing

## Installation

### Prerequisites
- Python 3.8 or higher
- pip package manager
- CUDA toolkit (optional, for GPU acceleration)

### Setup

1. **Clone or navigate to project directory**
```bash
cd qa-bert-webapp
```

2. **Create virtual environment**
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Run the application**
```bash
python app.py
```

The application will be available at `http://localhost:5000`

## Usage

### Web Interface

1. Navigate to `http://localhost:5000`
2. Paste your reference text in the "Context" field
3. Enter your question in the "Question" field
4. Click "Get Answer"
5. View the answer with confidence score and alternatives

### API Endpoints

#### Single Question
```bash
curl -X POST http://localhost:5000/api/ask \
  -H "Content-Type: application/json" \
  -d '{
    "context": "Your reference text here...",
    "question": "Your question here?"
  }'
```

#### Batch Processing
```bash
curl -X POST http://localhost:5000/api/batch \
  -H "Content-Type: application/json" \
  -d '{
    "context": "Your reference text here...",
    "questions": [
      "First question?",
      "Second question?",
      "Third question?"
    ]
  }'
```

#### Health Check
```bash
curl http://localhost:5000/api/health
```

### Response Format

```json
{
  "success": true,
  "answer": "The main answer extracted from context",
  "confidence": 0.9234,
  "alternatives": [
    {
      "answer": "Alternative answer 1",
      "confidence": 0.8123
    },
    {
      "answer": "Alternative answer 2",
      "confidence": 0.7456
    }
  ],
  "context_snippet": "Reference text snippet..."
}
```

## Project Structure

```
qa-bert-webapp/
├── app.py                    # Main Flask application
├── config.py                 # Configuration settings
├── requirements.txt          # Python dependencies
│
├── model/
│   ├── bert_qa.py           # BERT model handler
│   ├── inference.py         # QA pipeline
│   └── __init__.py
│
├── routes/
│   ├── api.py               # API endpoints
│   └── __init__.py
│
├── static/
│   ├── css/
│   │   └── style.css        # Custom styles
│   └── js/
│       └── script.js        # Frontend logic
│
├── templates/
│   └── index.html           # Main UI template
│
├── utils/
│   ├── preprocessing.py     # Text utilities
│   └── __init__.py
│
├── data/
│   └── context.txt          # Sample data
│
└── logs/
    └── app.log              # Application logs
```

## Configuration

Edit `config.py` to customize:

- **Model**: Use different models (DistilBERT, ALBERT, etc.)
- **Sequence Length**: Adjust `MAX_SEQ_LENGTH` (default: 384)
- **Logging**: Configure log level and file location
- **Security**: Set proper SECRET_KEY for production

## Supported Models

- `deepset/roberta-base-squad2` (Default - Recommended)
- `distilbert-base-uncased-distilled-squad`
- `google/albert-base-v2`
- `bert-base-uncased`

## Performance Tips

- **GPU Acceleration**: Install CUDA for faster inference
- **Model Optimization**: Use DistilBERT for lighter deployments
- **Batch Processing**: Use `/api/batch` for multiple questions
- **Caching**: Reuse model instances across requests

## Troubleshooting

### Model Download Issues
If the model fails to download during first run, manually download it:
```python
from transformers import AutoTokenizer, AutoModelForQuestionAnswering
AutoTokenizer.from_pretrained("deepset/roberta-base-squad2")
AutoModelForQuestionAnswering.from_pretrained("deepset/roberta-base-squad2")
```

### CUDA Memory Issues
If you encounter GPU memory errors:
1. Reduce batch size
2. Lower `MAX_SEQ_LENGTH` in config.py
3. Use CPU option in config.py

### Slow Response Times
- Check if GPU is being utilized
- Reduce model size (use DistilBERT)
- Enable hardware acceleration
- Check available system memory

## Deployment

### Docker
```bash
docker build -t bert-qa-app .
docker run -p 5000:5000 bert-qa-app
```

### Production with Gunicorn
```bash
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### Environment Variables
```bash
FLASK_ENV=production
FLASK_DEBUG=0
SECRET_KEY=your-secure-key-here
```

## API Rate Limiting

For production, consider implementing:
- Request rate limiting
- Authentication
- CORS policies
- Request validation

## License

MIT License - Feel free to use for personal or commercial projects

## Support

For issues, feature requests, or contributions, please create an issue in the repository.

## Citation

If you use this project, please cite:
- RoBERTa: https://arxiv.org/abs/1907.11692
- SQuAD: https://arxiv.org/abs/1606.05017
- BERT: https://arxiv.org/abs/1810.04805

---

**Happy Question Answering!** 🧠✨
