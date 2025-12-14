# CV-JD Skills Matcher Application

A professional web application for matching CV skills with Job Description requirements using AI-powered NER (Named Entity Recognition).

## 🎯 Features

- **PDF Upload**: Upload CV and JD as PDF files
- **AI-Powered Extraction**: Uses BERT-BiLSTM-CRF model to extract skills
- **Intelligent Matching**: Calculate similarity between CV and JD
- **Detailed Analysis**: View matched, missing, and extra skills
- **Visual Results**: Beautiful UI with charts and progress indicators
- **Export Results**: Download results as JSON
- **RESTful API**: Full API with Swagger documentation

## 🏗️ Architecture

```
application/
├── backend/                 # FastAPI backend
│   ├── api/                # API endpoints
│   ├── services/           # Business logic
│   ├── utils/              # Utilities
│   └── schemas/            # Pydantic models
├── frontend/               # HTML/CSS/JS frontend
├── tests/                  # Unit tests
└── uploads/                # Temporary file storage
```

## 🚀 Quick Start

### Prerequisites

- Python 3.9+
- Trained NER model (from training module)

### Installation

1. **Install dependencies**:
```bash
cd application
pip install -r requirements.txt
```

2. **Setup environment**:
```bash
cp .env.example .env
# Edit .env with your settings
```

3. **Ensure trained model exists**:
```bash
# Model should be at: ../training/outputs/checkpoints/ner/best_model.pt
ls ../training/outputs/checkpoints/ner/best_model.pt
```

### Run Application

#### Option 1: Using run script (Recommended)
```bash
python run.py
```

#### Option 2: Using uvicorn directly
```bash
uvicorn backend.api.main:app --host 0.0.0.0 --port 8000 --reload
```

### Access Application

- **Web UI**: http://localhost:8000
- **API Docs**: http://localhost:8000/api/docs
- **ReDoc**: http://localhost:8000/api/redoc
- **Health Check**: http://localhost:8000/api/health

## 📖 Usage

### Web Interface

1. Open http://localhost:8000
2. Upload CV (PDF format)
3. Upload Job Description (PDF format)
4. Click "Match CV & JD"
5. View detailed results

### API Usage

#### Upload Files

```bash
# Upload CV
curl -X POST "http://localhost:8000/api/upload/cv" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@cv.pdf"

# Upload JD
curl -X POST "http://localhost:8000/api/upload/jd" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@jd.pdf"
```

#### Match CV and JD

```bash
curl -X POST "http://localhost:8000/api/match" \
  -H "Content-Type: multipart/form-data" \
  -F "cv_file=@cv.pdf" \
  -F "jd_file=@jd.pdf"
```

#### Response Format

```json
{
  "match_score": 75.5,
  "cv_skills": [
    {"text": "Python", "category": "hard_skill", "confidence": 1.0},
    {"text": "Machine Learning", "category": "hard_skill", "confidence": 1.0}
  ],
  "jd_requirements": [
    {"text": "Python", "category": "hard_skill", "confidence": 1.0},
    {"text": "Java", "category": "hard_skill", "confidence": 1.0}
  ],
  "matched_skills": [
    {"text": "Python", "category": "hard_skill", "confidence": 1.0}
  ],
  "missing_skills": [
    {"text": "Java", "category": "hard_skill", "confidence": 1.0}
  ],
  "extra_skills": [
    {"text": "Machine Learning", "category": "hard_skill", "confidence": 1.0}
  ],
  "recommendations": [
    "✓ Good match. Consider highlighting relevant skills.",
    "📚 Consider learning: Java"
  ]
}
```

## 🔌 API Endpoints

### Upload Endpoints

- `POST /api/upload/cv` - Upload CV file
- `POST /api/upload/jd` - Upload JD file
- `POST /api/upload/both` - Upload both files
- `DELETE /api/upload/{file_id}` - Delete uploaded file

### Matching Endpoints

- `POST /api/match` - Match CV with JD
- `POST /api/match/quick` - Quick match using file IDs or text

### Utility Endpoints

- `GET /api/health` - Health check
- `GET /` - Main page
- `GET /results` - Results page

## 🧪 Testing

### Run Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=backend

# Run specific test file
pytest tests/test_matching_service.py
```

### Test API with curl

```bash
# Health check
curl http://localhost:8000/api/health

# Upload and match
curl -X POST "http://localhost:8000/api/match" \
  -F "cv_file=@path/to/cv.pdf" \
  -F "jd_file=@path/to/jd.pdf"
```

## 📁 Project Structure

```
application/
├── backend/
│   ├── api/
│   │   ├── main.py                 # FastAPI app
│   │   └── routers/
│   │       ├── upload.py          # File upload endpoints
│   │       └── matching.py        # Matching endpoints
│   ├── services/
│   │   ├── pdf_service.py        # PDF text extraction
│   │   ├── ner_service.py        # NER model inference
│   │   └── matching_service.py   # CV-JD matching logic
│   ├── utils/
│   │   ├── text_processing.py    # Text utilities
│   │   └── validators.py         # Input validation
│   ├── schemas/
│   │   └── responses.py          # Pydantic models
│   ├── config.py                 # Configuration
│   └── models/                   # Trained ML models
├── frontend/
│   ├── index.html               # Upload page
│   ├── results.html             # Results page
│   └── static/
│       ├── css/style.css        # Styles
│       └── js/main.js           # JavaScript
├── tests/                        # Unit tests
├── uploads/                      # Temp file storage
├── requirements.txt             # Dependencies
├── .env.example                 # Environment template
└── run.py                       # Run script
```

## ⚙️ Configuration

Edit `.env` file:

```env
# Application
APP_NAME="CV-JD Skills Matcher"
DEBUG=True
HOST=0.0.0.0
PORT=8000

# Model
MODEL_PATH="../training/outputs/checkpoints/ner/best_model.pt"
DEVICE=mps  # or cuda, cpu

# File Upload
MAX_FILE_SIZE=10485760  # 10MB
ALLOWED_EXTENSIONS=pdf

# Logging
LOG_LEVEL=INFO
```

## 🔧 Troubleshooting

### Model Not Found

```bash
# Ensure model exists
ls ../training/outputs/checkpoints/ner/best_model.pt

# If not, train the model first
cd ../training
python scripts/train_ner.py --config configs/ner_config.yaml
```

### PDF Extraction Fails

- Ensure PDF is not scanned (requires OCR)
- Check PDF is not password protected
- Try with different PDF

### Import Errors

```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

### Port Already in Use

```bash
# Change port in .env
PORT=8001

# Or kill process using port 8000
lsof -ti:8000 | xargs kill -9
```

## 🚢 Deployment

### Docker (Coming Soon)

```bash
docker build -t cv-jd-matcher .
docker run -p 8000:8000 cv-jd-matcher
```

### Production Settings

For production, update `.env`:

```env
DEBUG=False
LOG_LEVEL=WARNING
CORS_ORIGINS=["https://yourdomain.com"]
```

## 📊 Performance

- **PDF Extraction**: ~1-2 seconds per file
- **NER Inference**: ~2-5 seconds depending on text length
- **Matching**: <1 second
- **Total**: ~5-10 seconds end-to-end

## 🔒 Security

- File size limits enforced
- File type validation (PDF only)
- Filename sanitization
- Path traversal prevention
- CORS configuration
- Input validation

## 🤝 Contributing

1. Fork the repository
2. Create feature branch
3. Make changes
4. Add tests
5. Submit pull request

## 📝 License

MIT License

## 🙏 Acknowledgments

- BERT model from HuggingFace
- FastAPI framework
- TailwindCSS for styling

## 📞 Support

For issues or questions:
- Check API docs: http://localhost:8000/api/docs
- Review logs in `app.log`
- Check GitHub issues

---

**Version**: 1.0.0  
**Last Updated**: December 14, 2024

