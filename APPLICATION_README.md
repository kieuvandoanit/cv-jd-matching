# CV-JD Skills Matcher - Application Layer

Phần application đã được implement hoàn chỉnh với FastAPI backend và HTML frontend.

## Tính năng chính

- Upload CV và JD (PDF)
- Extract text từ PDF
- NER để extract skills
- Matching CV-JD với scoring
- UI hiện đại, responsive
- API đầy đủ với Swagger docs

## Quick Start

```bash
cd application
pip install -r requirements.txt
python run.py
```

Truy cập: http://localhost:8000

## Documentation

- [Quick Start Guide](QUICKSTART.md) - Hướng dẫn nhanh
- [README](README.md) - Documentation đầy đủ
- [Implementation Complete](IMPLEMENTATION_COMPLETE.md) - Chi tiết implement

## API Endpoints

- `POST /api/upload/cv` - Upload CV
- `POST /api/upload/jd` - Upload JD
- `POST /api/match` - Match CV với JD
- `GET /api/health` - Health check
- `GET /api/docs` - API documentation

## Testing

```bash
pytest
```

## Status

✅ Backend: Complete
✅ Frontend: Complete
✅ Tests: Complete
✅ Documentation: Complete

Sẵn sàng sử dụng!

